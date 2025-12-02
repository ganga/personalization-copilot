from typing import Dict, Optional
from llama_cpp import Llama
from .base import LLMClient


class QwenClient(LLMClient):
    def __init__(self, model_path: str, n_ctx: int = 4096, n_threads: int = 6):
        """
        Wrapper around llama-cpp for Qwen GGUF models.
        """
        self.llm = Llama(
            model_path=model_path,
            n_ctx=n_ctx,
            n_threads=n_threads,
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

