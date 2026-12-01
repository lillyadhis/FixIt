from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Provider as ProviderModel

app = FastAPI()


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
def create_provider(
    provider: Provider,
    db: Session = Depends(get_db)
    ):
    new_provider = ProviderModel(
    name=provider.name,
    phone=provider.phone,
    service=provider.service
)
    db.add(new_provider)
    db.commit()
    db.refresh(new_provider)

    return {
    "message": "Provider registered successfully!",
    "provider": new_provider
}

@app.get("/providers")
def get_providers(db: Session = Depends(get_db)):
    return db.query(ProviderModel).all()

@app.get("/providers/{provider_id}")
def get_provider(
    provider_id: int,
    db: Session = Depends(get_db)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.id == provider_id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider not found"
        )

    return provider

@app.put("/providers/{provider_id}")
def update_provider(
    provider_id: int,
    updated_provider: Provider,
    db: Session = Depends(get_db)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.id == provider_id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider not found"
        )

    provider.name = updated_provider.name
    provider.phone = updated_provider.phone
    provider.service = updated_provider.service

    db.commit()
    db.refresh(provider)

    return {
        "message": "Provider updated successfully!",
        "provider": provider
    }

@app.delete("/providers/{provider_id}")
def delete_provider(
    provider_id: int,
    db: Session = Depends(get_db)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.id == provider_id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider not found"
        )

    db.delete(provider)
    db.commit()

    return {
        "message": "Provider deleted successfully!",
        "provider": provider
    }