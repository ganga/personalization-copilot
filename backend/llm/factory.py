import os
from .base import LLMClient
from .qwen_client import QwenClient
from .llama_client import LlamaClient
from .mistral_client import MistralClient


def create_llm_client() -> LLMClient:
    provider = os.getenv("LLM_PROVIDER", "qwen").lower()
    model_path = os.getenv("LLM_MODEL_PATH", "").strip()

    if not model_path:
        if provider == "qwen":
            model_path = "models/qwen2.5-7b.gguf"
        elif provider == "llama":
            model_path = "models/llama3.1-8b.gguf"
        elif provider == "mistral":
            model_path = "models/mistral-7b.gguf"

    if provider == "qwen":
        return QwenClient(model_path)
    elif provider == "llama":
        return LlamaClient(model_path)
    elif provider == "mistral":
        return MistralClient(model_path)
    else:
        raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")

