from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class ModelOut(CamelModel):
    id: str
    provider: str
    provider_label: str
    name: str
    price_per_1m_input: float
    price_per_1m_output: float
    context_window: int