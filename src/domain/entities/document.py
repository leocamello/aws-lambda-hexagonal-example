from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import uuid

@dataclass
class Document:
    id: uuid.UUID
    content: str
    summary: Optional[str]
    created_at: datetime
    status: str # 'PENDING', 'PROCESSING', 'COMPLETED', 'FAILED'
    user_id: str

    @staticmethod
    def create_new(content: str, user_id: str) -> 'Document':
        if len(content) < 10:
            raise ValueError("Content too short for summarization")

        return Document(
            id=uuid.uuid4(),
            content=content,
            summary=None,
            created_at=datetime.utcnow(),
            status='PENDING',
            user_id=user_id
        )

    def complete_summary(self, summary_text: str):
        if not summary_text:
            raise ValueError("Summary cannot be empty")
        self.summary = summary_text
        self.status = 'COMPLETED'

    def fail_processing(self):
        self.status = 'FAILED'
