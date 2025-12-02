from typing import Dict, Optional
from .base import LLMClient


class MockLLMClient(LLMClient):
    """
    A mock LLM provider used for development, testing, and demos.

    - Does NOT load any GGUF model
    - Does NOT require llama-cpp
    - Generates deterministic output
    - Ensures the backend always runs, even if real models can't load
    """

    def generate(self, prompt: str, options: Optional[Dict] = None) -> str:
        # Extract only the last few lines of the prompt for readability
        last_lines = [
            line.strip()
            for line in prompt.strip().split("\n")
            if line.strip()
        ]

        # Use only the last important line for the mock output
        summary_line = last_lines[-1] if last_lines else "[no prompt]"

        return f"[MOCK LLM OUTPUT] {summary_line}"

