# AWS Lambda Hexagonal Architecture Example

This project implements a Flask application using Hexagonal Architecture (Ports and Adapters), deployed on AWS Lambda via container images, and orchestrated using AWS CDK.

## Project Structure

- `src/domain`: Core business logic (Entities, Exceptions).
- `src/application`: Use Cases and Ports.
- `src/infrastructure`: Adapters (API, Persistence, AI, SQS) and DI Container.
- `cdk`: AWS CDK Infrastructure code.
- `localstack_init`: Initialization scripts for LocalStack.

## Prerequisites

- Docker & Docker Compose (Daemon must be running)
- Python 3.11+
- Node.js & NPM (for AWS CDK CLI)
- AWS CLI (configured)
- AWS Account with Bedrock Model Access (Claude v2, Titan Text Express) enabled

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

4.  **Verify Summary Generation**:
    Check the document status and retrieve the generated summary:
    ```bash
    curl http://localhost:8080/documents/<YOUR_DOC_ID>
    ```
    You should see a response with `"status": "PROCESSED"` and a populated `"summary"` field.

## Important Setup Notes (Read Before Deploying)

1.  **Bedrock Model Access**: You must manually enable `Anthropic Claude` and `Amazon Titan` models in the AWS Console (Amazon Bedrock > Model access) before deploying.
2.  **Region Constraints**: The code defaults to `us-east-1`. If you deploy to another region, you must update:
    - `cdk/app_stack.py` (IAM policies)
    - `src/infrastructure/adapters/ai/bedrock_adapter.py` (Client region)
3.  **Database Secrets**: The CDK stack automatically creates a secret in AWS Secrets Manager. The application fetches this at runtime, so no manual password configuration is needed.

## Deployment to AWS

1.  **Install CDK CLI**:
    ```bash
    npm install -g aws-cdk
    ```

2.  **Install Python Dependencies**:
    It is recommended to use a virtual environment:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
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
