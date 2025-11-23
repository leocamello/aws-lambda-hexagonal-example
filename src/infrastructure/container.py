import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.infrastructure.adapters.persistence.orm import Base, DocumentModel
from src.infrastructure.adapters.persistence.postgres_repo import PostgresDocumentRepository
from src.infrastructure.adapters.ai.bedrock_adapter import BedrockAIAdapter
from src.infrastructure.adapters.ai.mock_adapter import MockAIAdapter
from src.infrastructure.adapters.sqs.sqs_event_bus import SQSEventBus
from src.application.use_cases.submit_document import SubmitDocumentUseCase
from src.application.use_cases.process_document import ProcessDocumentUseCase
from src.application.use_cases.get_document import GetDocumentUseCase

class Container:
    def __init__(self):
        # Database Setup
        db_url = os.environ.get("DATABASE_URL")
        db_secret_arn = os.environ.get("DB_SECRET_ARN")

        if db_secret_arn:
            try:
                import boto3
                import json
                
                client = boto3.client('secretsmanager')
                response = client.get_secret_value(SecretId=db_secret_arn)
                secret = json.loads(response['SecretString'])
                
                username = secret['username']
                password = secret['password']
                
                # db_url from env is "postgresql://host:port/dbname"
                # We need to insert user:pass
                # Expected format: postgresql://user:pass@host:port/dbname?sslmode=require
                
                if db_url and db_url.startswith("postgresql://"):
                    rest = db_url[len("postgresql://"):]
                    db_url = f"postgresql://{username}:{password}@{rest}"
                    
                    if "?" not in db_url:
                        db_url += "?sslmode=require"
                    else:
                        db_url += "&sslmode=require"
            except Exception as e:
                print(f"Failed to fetch DB secret: {e}")

        if not db_url:
             # Fallback or error, but for now let's assume it's provided or handle gracefully
             # For local testing without docker, this might fail.
             pass
        
        self.engine = create_engine(db_url) if db_url else None
        
        # Create tables if they don't exist with retry logic
        if self.engine:
            import time
            from sqlalchemy.exc import OperationalError
            
            max_retries = 5
            for i in range(max_retries):
                try:
                    Base.metadata.create_all(self.engine)
                    break
                except OperationalError as e:
                    if i == max_retries - 1:
                        raise e
                    print(f"Database not ready, retrying in 2 seconds... ({i+1}/{max_retries})")
                    time.sleep(2)

        self.SessionLocal = sessionmaker(bind=self.engine) if self.engine else None

        # Infrastructure Adapters
        # We need a session for the repo. 
        # Note: In a real Flask app, we usually scope the session to the request.
        # The guide's container initializes the repo with a session immediately:
        # self.doc_repo = PostgresDocumentRepository(self.SessionLocal())
        # This means one session for the lifetime of the container? That's not ideal for a long-running app,
        # but for Lambda (short-lived) it might be okay, or maybe the guide simplifies it.
        # However, SQLAlchemy sessions are not thread-safe. 
        # Let's follow the guide for now, but be aware.
        # Actually, looking at the guide: "self.doc_repo = PostgresDocumentRepository(self.SessionLocal())"
        # This creates ONE session instance.
        
        self.doc_repo = PostgresDocumentRepository(self.SessionLocal()) if self.SessionLocal else None

        if os.environ.get("USE_MOCK_AI") == "true":
            self.ai_service = MockAIAdapter()
        else:
            self.ai_service = BedrockAIAdapter()

        self.event_bus = SQSEventBus(queue_url=os.environ.get("SQS_QUEUE_URL"))

        # Use Cases
        self.submit_document_use_case = SubmitDocumentUseCase(self.doc_repo, self.event_bus)
        self.process_document_use_case = ProcessDocumentUseCase(self.doc_repo, self.ai_service)
        self.get_document_use_case = GetDocumentUseCase(self.doc_repo)

container = Container()
