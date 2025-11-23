# Use standard Python base image (Not AWS Lambda base, to keep it generic/portable)
FROM python:3.11-slim

# Install system dependencies for Postgres
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

# Install Lambda Web Adapter
# We use the specific version tag for stability [9]
COPY --from=public.ecr.aws/awsguru/aws-lambda-adapter:0.9.0 /lambda-adapter /opt/extensions/lambda-adapter

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ src/

# Environment variables
ENV PORT=8080
ENV FLASK_APP=src.infrastructure.adapters.api.app
ENV AWS_LWA_PASS_THROUGH_PATH=/events 
# ^ This tells the adapter to send non-HTTP events (SQS) to this route [9]
ENV AWS_LWA_READINESS_CHECK_PATH=/health

# Command to run Flask
# Note: We bind to 0.0.0.0 so the Adapter (running as sidecar) can reach it
CMD ["python", "-m", "flask", "run", "--host=0.0.0.0", "--port=8080"]
