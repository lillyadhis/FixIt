from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Provider as ProviderModel, User as UserModel
from app.schemas import(
    Provider,
    ProviderResponse,
    ProviderActionResponse,
    UserCreate,
    UserResponse,
    UserLogin,
    TokenResponse
)
from app.security import hash_password, verify_password, create_access_token, get_current_user


app = FastAPI()


@app.post("/users/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(UserModel).filter(
      UserModel.email == user.email
).first()

    if existing_user:
      raise HTTPException(
        status_code=409,
        detail="Email is already registered"
    )

    new_user = UserModel(
        name=user.name,
        email=user.email,
        password_hash=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.post("/users/login", response_model=TokenResponse)
def login_user(user: UserLogin, db: Session = Depends(get_db)):

    existing_user = db.query(UserModel).filter(
        UserModel.email == user.email
    ).first()

    if not existing_user or not verify_password(
        user.password, existing_user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    access_token = create_access_token(existing_user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/users/me", response_model=UserResponse)
def read_users_me(current_user: UserModel = Depends(get_current_user)):
    return current_user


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
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    new_provider = ProviderModel(
      user_id=current_user.id,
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
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.id == provider_id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider not found"
        )
    if provider.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to update this provider profile"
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
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.id == provider_id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider not found"
        )
    if provider.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this provider profile"
        )

    db.delete(provider)
    db.commit()

    return {
        "message": "Provider deleted successfully!",
        "provider": provider
    }

