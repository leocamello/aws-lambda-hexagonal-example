from src.application.ports.output.document_repository import DocumentRepositoryPort
from src.domain.entities.document import Document
import uuid
from typing import Optional

class GetDocumentUseCase:
    def __init__(self, repo: DocumentRepositoryPort):
        self.repo = repo

    def execute(self, doc_id: str) -> Optional[Document]:
        try:
            uuid_obj = uuid.UUID(doc_id)
        except ValueError:
            raise ValueError("Invalid UUID format")
            
        return self.repo.get_by_id(uuid_obj)
