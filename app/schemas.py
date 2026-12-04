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
    phone: str
    service: str


class ProviderActionResponse(BaseModel):
    message: str
    provider: ProviderResponse