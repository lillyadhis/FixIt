from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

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
    average_rating: float = 0.0
    total_reviews: int = 0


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

class ReviewCreate(BaseModel):
    service_request_id: int
    rating: int = Field(ge=1, le=5)
    comment: str | None = None

class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_request_id: int
    rating: int
    comment: str | None
    created_at: datetime

class ReviewWithProviderResponse(ReviewResponse):
    provider_id: int

class ProviderContactResponse(BaseModel):
    name: str
    phone: str
