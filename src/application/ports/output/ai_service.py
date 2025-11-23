from abc import ABC, abstractmethod

class AIServicePort(ABC):
    @abstractmethod
    def generate_summary(self, text: str) -> str:
        """Generate a summary using Generative AI"""
        pass
