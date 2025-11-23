from src.application.ports.output.document_repository import DocumentRepositoryPort
from src.application.ports.output.event_bus import EventBusPort
from src.domain.entities.document import Document
import uuid

class SubmitDocumentUseCase:
    def __init__(self, repo: DocumentRepositoryPort, event_bus: EventBusPort):
        self.repo = repo
        self.event_bus = event_bus

    def execute(self, content: str, user_id: str) -> Document:
        # 1. Create Domain Entity
        doc = Document.create_new(content, user_id)

        # 2. Persist state
        self.repo.save(doc)

        # 3. Notify system (Trigger Async Worker)
        self.event_bus.publish_document_created(doc)

        return doc
