from abc import ABC, abstractmethod
from src.domain.entities.document import Document

class EventBusPort(ABC):
    @abstractmethod
    def publish_document_created(self, document: Document) -> None:
        """Publish an event indicating a new document needs processing"""
        pass
