from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Provider as ProviderModel
from app.schemas import Provider, ProviderResponse, ProviderActionResponse

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Welcome to FixIt!"}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "FixIt"
    }

@app.post("/providers", response_model=ProviderActionResponse)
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

@app.get("/providers", response_model=list[ProviderResponse])
def get_providers(db: Session = Depends(get_db)):
    return db.query(ProviderModel).all()

@app.get("/providers/{provider_id}", response_model=ProviderResponse)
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

@app.put("/providers/{provider_id}", response_model=ProviderActionResponse)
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

@app.delete("/providers/{provider_id}", response_model=ProviderActionResponse)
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

