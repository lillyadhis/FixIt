from pydantic import BaseModel, Field


class Provider(BaseModel):
    name: str = Field(min_length=2)
    phone: str
    service: str


class ProviderResponse(BaseModel):
    id: int
    name: str
    phone: str
    service: str


class ProviderActionResponse(BaseModel):
    message: str
    provider: ProviderResponse