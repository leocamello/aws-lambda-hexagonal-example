from sqlalchemy.orm import Session
from src.application.ports.output.document_repository import DocumentRepositoryPort
from src.domain.entities.document import Document
from src.infrastructure.adapters.persistence.orm import DocumentModel
import uuid
from typing import Optional

class PostgresDocumentRepository(DocumentRepositoryPort):
    def __init__(self, session: Session):
        self.session = session

    def save(self, document: Document) -> None:
        # Upsert logic or simple add
        existing = self.session.query(DocumentModel).filter_by(id=document.id).first()
        if existing:
            existing.summary = document.summary
            existing.status = document.status
        else:
            model = DocumentModel(
                id=document.id,
                content=document.content,
                summary=document.summary,
                status=document.status,
                created_at=document.created_at,
                user_id=document.user_id
            )
            self.session.add(model)
        self.session.commit()

    def get_by_id(self, doc_id: uuid.UUID) -> Optional[Document]:
        model = self.session.query(DocumentModel).filter_by(id=doc_id).first()
        if not model:
            return None
        return Document(
            id=model.id,
            content=model.content,
            summary=model.summary,
            created_at=model.created_at,
            status=model.status,
            user_id=model.user_id
        )
