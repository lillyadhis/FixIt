from pydantic import BaseModel, Field, ConfigDict

class UserCreate(BaseModel):
    name: str = Field(min_length=2)
    email: str
    password: str = Field(min_length=8)

class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class Provider(BaseModel):
    name: str = Field(min_length=2)
    phone: str
    service: str


class ProviderResponse(BaseModel):
    id: int
    name: str
    service: str


class ProviderActionResponse(BaseModel):
    message: str
    provider: ProviderResponse

class ServiceRequestCreate(BaseModel):
    provider_id: int
    description: str = Field(min_length=10)

class ServiceRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_id: int
    description: str
    status: str
    reason: str | None

class ServiceRequestCancel(BaseModel):
    reason: str = Field(min_length=5)

class ServiceRequestReject(BaseModel):
    reason: str = Field(min_length=5)
