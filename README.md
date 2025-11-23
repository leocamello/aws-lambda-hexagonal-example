# Flask Hexagonal Architecture on AWS

This project implements a Flask application using Hexagonal Architecture (Ports and Adapters), deployed on AWS Lambda via container images, and orchestrated using AWS CDK.

## Project Structure

- `src/domain`: Core business logic (Entities, Exceptions).
- `src/application`: Use Cases and Ports.
- `src/infrastructure`: Adapters (API, Persistence, AI, SQS) and DI Container.
- `cdk`: AWS CDK Infrastructure code.
- `localstack_init`: Initialization scripts for LocalStack.

## Prerequisites

- Docker & Docker Compose
- Python 3.11+
- Node.js & NPM (for AWS CDK CLI)
- AWS CLI (configured)

## Local Development

1.  **Build and Run**:
    ```bash
    docker-compose up --build
    ```

2.  **Test API**:
    Submit a document:
    ```bash
    curl -X POST http://localhost:8080/documents \
      -H "Content-Type: application/json" \
      -d '{"content": "This is a test document content that is long enough."}'
    ```

3.  **Test Worker (Simulated)**:
    The worker runs in the same container. When you submit a document, it sends a message to LocalStack SQS.
    To trigger the worker manually (since LocalStack SQS doesn't automatically trigger the local container in this setup):
    ```bash
    curl -X POST http://localhost:8080/events \
      -H "Content-Type: application/json" \
      -d '{
        "Records": [
          {
            "body": "{\"event_type\": \"DOCUMENT_CREATED\", \"payload\": {\"document_id\": \"<YOUR_DOC_ID>\"}}"
          }
        ]
      }'
    ```
    *Note: Replace `<YOUR_DOC_ID>` with the ID returned from the first request.*

## Deployment to AWS

1.  **Install CDK CLI**:
    ```bash
    npm install -g aws-cdk
    ```

2.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    pip install -r requirements-dev.txt
    ```

3.  **Bootstrap CDK** (First time only):
    ```bash
    cdk bootstrap
    ```

4.  **Deploy**:
    ```bash
    cdk deploy
    ```

5.  **Clean Up**:
    ```bash
    cdk destroy
    ```
