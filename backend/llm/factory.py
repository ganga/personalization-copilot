import os
from .base import LLMClient
from .qwen_client import QwenClient
from .llama_client import LlamaClient
from .mistral_client import MistralClient
from .mock_client import MockLLMClient


def create_llm_client() -> LLMClient:
    provider = os.getenv("LLM_PROVIDER", "mock").lower()
    model_path = os.getenv("LLM_MODEL_PATH", "").strip()
    n_threads = int(os.getenv("LLM_THREADS", "6"))
    n_ctx = int(os.getenv("LLM_CTX", "4096"))

    if not model_path and provider != "mock":
        if provider == "qwen":
            model_path = "models/Qwen2.5-7B-Instruct-Q4_K_M.gguf"
        elif provider == "llama":
            model_path = "models/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf"
        elif provider == "mistral":
            model_path = "models/mistral-7b-instruct-v0.2.Q4_K_M.gguf"

    try:
        if provider == "qwen":
            return QwenClient(model_path=model_path, n_ctx=n_ctx, n_threads=n_threads)
        elif provider == "llama":
            return LlamaClient(model_path=model_path, n_ctx=n_ctx, n_threads=n_threads)
        elif provider == "mistral":
            return MistralClient(model_path=model_path, n_ctx=n_ctx, n_threads=n_threads)
        elif provider == "mock":
            return MockLLMClient()
        else:
            raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")
    except Exception as e:
        print(
            f"[LLM] Failed to load provider '{provider}' at '{model_path}', "
            f"falling back to MockLLMClient. Error: {e}"
        )
        return MockLLMClient()

