import json
import boto3
from botocore.exceptions import ClientError
from src.application.ports.output.ai_service import AIServicePort

class BedrockAIAdapter(AIServicePort):
    def __init__(self, model_id: str = "amazon.titan-text-express-v1", region: str = "us-east-1"):
        self.client = boto3.client('bedrock-runtime', region_name=region)
        self.model_id = model_id

    def generate_summary(self, text: str) -> str:
        if "claude" in self.model_id:
            prompt = f"\n\nHuman: Please summarize the following text:\n{text}\n\nAssistant:"
            body = json.dumps({
                "prompt": prompt,
                "max_tokens_to_sample": 300,
                "temperature": 0.7,
                "stop_sequences": ["\n\nHuman:"]
            })
        elif "titan" in self.model_id:
            body = json.dumps({
                "inputText": f"Instruction: Summarize the following text concisely.\n\nText: {text}\n\nSummary:",
                "textGenerationConfig": {
                    "maxTokenCount": 300,
                    "temperature": 0.5,
                    "stopSequences": ["User:"]
                }
            })
        else:
            raise ValueError(f"Unsupported model: {self.model_id}")

        try:
            # Utilizing bedrock:InvokeModel permission
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=body,
                accept='application/json',
                contentType='application/json'
            )
            response_body = json.loads(response['body'].read())
            
            if "claude" in self.model_id:
                return response_body.get('completion')
            elif "titan" in self.model_id:
                return response_body.get('results')[0].get('outputText')
                
        except ClientError as e:
            # Handle throttling or access denied
            raise RuntimeError(f"Bedrock invocation failed: {e.response['Error']['Message']}")
