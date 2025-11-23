from abc import ABC, abstractmethod
from src.domain.entities.document import Document
import uuid
from typing import Optional

class DocumentRepositoryPort(ABC):
    @abstractmethod
    def save(self, document: Document) -> None:
        """Persist a new or updated document"""
        pass

    @abstractmethod
    def get_by_id(self, doc_id: uuid.UUID) -> Optional[Document]:
        """Retrieve a document by ID"""
        pass
