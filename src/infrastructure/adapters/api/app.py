from flask import Flask, request, jsonify
from src.infrastructure.container import container
import json

import logging

app = Flask(__name__)
logger = logging.getLogger()
logger.setLevel(logging.INFO)

@app.route('/documents', methods=['POST'])
def create_document():
    data = request.json
    # Basic input validation belongs in the adapter
    if not data or 'content' not in data:
        return jsonify({"error": "Content required"}), 400

    user_id = request.headers.get('X-User-ID', 'anonymous')

    try:
        # Invoke Use Case
        document = container.submit_document_use_case.execute(data['content'], user_id)

        return jsonify({
            "id": document.id,
            "status": document.status,
            "message": "Document submitted for processing"
        }), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@app.route('/documents/<doc_id>', methods=['GET'])
def get_document(doc_id):
    try:
        document = container.get_document_use_case.execute(doc_id)
        if not document:
            return jsonify({"error": "Document not found"}), 404
        
        return jsonify({
            "id": document.id,
            "content": document.content,
            "summary": document.summary,
            "status": document.status,
            "created_at": document.created_at
        }), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200

@app.route('/events', methods=['POST'])
def handle_sqs_event():
    # The Web Adapter forwards the SQS event body as JSON
    sqs_event = request.json
    logger.info(f"Received event: {json.dumps(sqs_event)}")

    # Batch processing loop
    for record in sqs_event.get('Records', []):
        try:
            body = json.loads(record['body'])
            event_type = body.get('event_type')

            if event_type == 'DOCUMENT_CREATED':
                doc_id = body['payload']['document_id']
                logger.info(f"Processing document: {doc_id}")
                # Invoke Processing Use Case
                container.process_document_use_case.execute(doc_id)
                logger.info(f"Successfully processed document: {doc_id}")
        except Exception as e:
            logger.error(f"Failed to process record: {e}", exc_info=True)
            # In a real scenario, we might return 500 to trigger SQS retry
            # or rely on Dead Letter Queues (DLQ) configured in CDK.

    return jsonify({"status": "processed"}), 200
