from src.application.ports.output.document_repository import DocumentRepositoryPort
from src.application.ports.output.ai_service import AIServicePort
import uuid

class ProcessDocumentUseCase:
    def __init__(self, repo: DocumentRepositoryPort, ai_service: AIServicePort):
        self.repo = repo
        self.ai_service = ai_service

    def execute(self, doc_id: str) -> None:
        # 1. Retrieve document
        doc = self.repo.get_by_id(uuid.UUID(doc_id))
        if not doc:
            raise ValueError(f"Document {doc_id} not found")

        try:
            # 2. Generate summary
            summary = self.ai_service.generate_summary(doc.content)
            
            # 3. Update document
            doc.complete_summary(summary)
            
            # 4. Save
            self.repo.save(doc)
        except Exception as e:
            doc.fail_processing()
            self.repo.save(doc)
            raise e
