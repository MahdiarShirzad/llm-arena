from fastapi import APIRouter

from app.llm.catalog import CATALOG
from app.llm.providers import PROVIDERS
from app.schemas import ModelOut

router = APIRouter(prefix='/api', tags=['Models'])

@router.get('/models', response_model=list[ModelOut])
def list_models():
    return [
        ModelOut(
            id=m.id,
            provider=m.provider,
            provider_label=PROVIDERS[m.provider].label,
            name=m.name,
            price_per_1m_input=m.price_in,
            price_per_1m_output=m.price_out,
            context_window=m.context_window
        )
        for m in CATALOG
        if PROVIDERS[m.provider].enabled
    ]