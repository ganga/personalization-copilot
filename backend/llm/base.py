from abc import ABC, abstractmethod
from typing import Dict


class LLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: str, options: Dict | None = None) -> str:
        raise NotImplementedError

