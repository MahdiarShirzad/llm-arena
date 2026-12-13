from dataclasses import dataclass

@dataclass(frozen=True)
class CatalogModel():
    id:str
    provider:str
    provider_model:str
    name:str
    context_window:int
    price_in:float =0.0
    price_out:float =0.0
 

CATALOG = [
    CatalogModel("llama3.2-3b", "ollama", "llama3.2:3b", "llama3.2 3B", 128_000),
    CatalogModel("qwen2.5-1.5b", "ollama", "qwen2.5:1.5b", "qwen2.5 1.5B", 32_000),
    CatalogModel("llama-3.1-8b-instant", "groq", "llama-3.1-8b-instant", "llama-3.1-8b-instant", 128_000),
    CatalogModel("gemini-2.5-flash-lite", "gemini", "gemini-2.5-flash-lite", "gemini-2.5-flash-lite", 1_000_000),
]