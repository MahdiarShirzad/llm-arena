from dataclasses import dataclass
from openai import AsyncOpenAI
from app.core.config import settings


@dataclass(frozen=True)
class Provider:
    id: str
    label: str
    base_url: str
    api_key: str

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)


PROVIDERS: dict[str, Provider] = {
    # Ollama کلید نمی‌خواد، ولی SDK یک مقدار غیرخالی می‌خواد
    "ollama": Provider("ollama", "Ollama", settings.ollama_base_url, "ollama"),
    "groq": Provider("groq", "Groq", "https://api.groq.com/openai/v1", settings.groq_api_key),
    "gemini": Provider(
        "gemini",
        "Gemini",
        "https://generativelanguage.googleapis.com/v1beta/openai/",
        settings.gemini_api_key,
    ),
}


def get_client(provider_id: str) -> AsyncOpenAI:
    p = PROVIDERS[provider_id]
    return AsyncOpenAI(base_url=p.base_url, api_key=p.api_key)