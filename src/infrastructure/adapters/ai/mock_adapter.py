from src.application.ports.output.ai_service import AIServicePort
import time

class MockAIAdapter(AIServicePort):
    def generate_summary(self, text: str) -> str:
        # Simulate network latency
        time.sleep(0.5)
        return f" This is a simulated summary for: {text[:50]}..."
