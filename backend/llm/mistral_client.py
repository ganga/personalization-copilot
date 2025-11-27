from typing import Dict, Optional
from llama_cpp import Llama
from .base import LLMClient


class MistralClient(LLMClient):
    def __init__(self, model_path: str):
        self.llm = Llama(
            model_path=model_path,
            n_ctx=4096,
            n_threads=6,
        )

    def generate(self, prompt: str, options: Optional[Dict] = None) -> str:
        opts = {
            "max_tokens": 300,
            "temperature": 0.6,
            "stop": ["</s>", "<|end|>"],
        }
        if options:
            opts.update(options)

        result = self.llm(prompt, **opts)
        return result["choices"][0]["text"].strip()

