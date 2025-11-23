import boto3
import json
import os
from src.application.ports.output.event_bus import EventBusPort
from src.domain.entities.document import Document

class SQSEventBus(EventBusPort):
    def __init__(self, queue_url: str):
        self.sqs = boto3.client('sqs')
        self.queue_url = queue_url

    def publish_document_created(self, document: Document) -> None:
        message = {
            "event_type": "DOCUMENT_CREATED",
            "payload": {"document_id": str(document.id)}
        }
        self.sqs.send_message(
            QueueUrl=self.queue_url,
            MessageBody=json.dumps(message)
        )
