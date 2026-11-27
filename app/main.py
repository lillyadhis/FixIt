from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

providers = []
next_provider_id = 1

class Provider(BaseModel):
    name: str = Field(min_length=2)
    phone: str
    service: str

class ProviderResponse(BaseModel):
    id: int
    name: str
    phone: str
    service: str


@app.get("/")
def home():
    return {"message": "Welcome to FixIt!"}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "FixIt"
    }

@app.post("/providers")
def create_provider(provider: Provider):
    global next_provider_id

    provider_id = next_provider_id

    stored_provider = ProviderResponse(
    id=provider_id,
    name=provider.name,
    phone=provider.phone,
    service=provider.service
)

    providers.append(stored_provider)

    next_provider_id += 1

    return {
        "message": "Provider registered successfully!",
        "provider": stored_provider
    }

@app.get("/providers")
def get_providers():
    return providers

@app.get("/providers/{provider_id}")
def get_provider(provider_id: int):
    for provider in providers:
        if provider.id == provider_id:
            return provider

    raise HTTPException(
    status_code=404,
    detail="Provider not found"
)

@app.put("/providers/{provider_id}")
def update_provider(provider_id: int, updated_provider: Provider):
    for index, provider in enumerate(providers):
        if provider.id == provider_id:
            updated_provider_with_id = ProviderResponse(
                id=provider_id,
                name=updated_provider.name,
                phone=updated_provider.phone,
                service=updated_provider.service
            )

            providers[index] = updated_provider_with_id

            return {
                "message": "Provider updated successfully!",
                "provider": updated_provider_with_id
            }

    raise HTTPException(
        status_code=404,
        detail="Provider not found"
    )

@app.delete("/providers/{provider_id}")
def delete_provider(provider_id: int):
    for index, provider in enumerate(providers):
        if provider.id == provider_id:
            deleted_provider = providers.pop(index)

            return {
                "message": "Provider deleted successfully!",
                "provider": deleted_provider
            }

    raise HTTPException(
        status_code=404,
        detail="Provider not found"
    )