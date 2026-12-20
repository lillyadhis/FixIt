from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    Provider as ProviderModel,
    User as UserModel,
    ServiceRequest as ServiceRequestModel,
    Review as ReviewModel
)
from app.schemas import(
    Provider,
    ProviderResponse,
    ProviderActionResponse,
    UserCreate,
    UserResponse,
    UserLogin,
    TokenResponse,
    ServiceRequestCreate,
    ServiceRequestResponse,
    ServiceRequestCancel,
    ServiceRequestReject,
    ReviewCreate,
    ReviewWithProviderResponse,
    ProviderContactResponse
)
from app.security import hash_password, verify_password, create_access_token, get_current_user
from sqlalchemy import func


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
    providers = db.query(ProviderModel).all()

    results = []

    for provider in providers:
        average_rating = db.query(
            func.avg(ReviewModel.rating)
        ).join(
            ServiceRequestModel,
            ReviewModel.service_request_id == ServiceRequestModel.id
        ).filter(
            ServiceRequestModel.provider_id == provider.id
        ).scalar()

        total_reviews = db.query(ReviewModel).join(
            ServiceRequestModel,
            ReviewModel.service_request_id == ServiceRequestModel.id
        ).filter(
            ServiceRequestModel.provider_id == provider.id
        ).count()

        results.append({
            "id": provider.id,
            "name": provider.name,
            "service": provider.service,
            "average_rating": round(float(average_rating), 2)
                if average_rating is not None else 0.0,
            "total_reviews": total_reviews
        })

    return results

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

    average_rating = db.query(
        func.avg(ReviewModel.rating)
    ).join(
        ServiceRequestModel,
        ReviewModel.service_request_id == ServiceRequestModel.id
    ).filter(
        ServiceRequestModel.provider_id == provider_id
    ).scalar()

    total_reviews = db.query(ReviewModel).join(
        ServiceRequestModel,
        ReviewModel.service_request_id == ServiceRequestModel.id
    ).filter(
        ServiceRequestModel.provider_id == provider_id
    ).count()

    return {
        "id": provider.id,
        "name": provider.name,
        "service": provider.service,
        "average_rating": round(float(average_rating), 2)
            if average_rating is not None else 0.0,
        "total_reviews": total_reviews
    }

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

@app.post("/service-requests", response_model=ServiceRequestResponse)
def create_service_request(
    request: ServiceRequestCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.id == request.provider_id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider not found"
        )

    if provider.user_id == current_user.id:
        raise HTTPException(
        status_code=400,
        detail="You cannot request services from your own provider profile."
        )

    new_request = ServiceRequestModel(
        customer_id=current_user.id,
        provider_id=request.provider_id,
        description=request.description,
        status="pending"
    )

    db.add(new_request)
    db.commit()
    db.refresh(new_request)

    return new_request

@app.get("/service-requests", response_model=list[ServiceRequestResponse])
def get_my_service_requests(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    requests = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.customer_id == current_user.id
    ).all()

    return requests

@app.get(
    "/service-requests/{request_id}/provider-contact",
    response_model=ProviderContactResponse
)
def get_provider_contact(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    service_request = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.id == request_id
    ).first()

    if service_request is None:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )

    if service_request.customer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to view this provider's contact"
        )

    if service_request.status not in ["accepted", "in_progress", "completed"]:
        raise HTTPException(
            status_code=403,
            detail="Provider contact is available only after acceptance"
        )

    provider = db.query(ProviderModel).filter(
        ProviderModel.id == service_request.provider_id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider not found"
        )

    return ProviderContactResponse(
        name=provider.name,
        phone=provider.phone
    )

@app.get("/provider/service-requests", response_model=list[ServiceRequestResponse])
def get_provider_service_requests(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.user_id == current_user.id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider profile not found"
        )
    requests = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.provider_id == provider.id
    ).all()

    return requests

@app.patch(
    "/provider/service-requests/{request_id}/accept",
    response_model=ServiceRequestResponse
)
def accept_service_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.user_id == current_user.id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider profile not found"
        )

    service_request = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.id == request_id
    ).first()

    if service_request is None:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )

    if service_request.provider_id != provider.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to manage this request"
        )

    if service_request.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending requests can be accepted"
        )

    service_request.status = "accepted"

    db.commit()
    db.refresh(service_request)

    return service_request

@app.patch(
    "/provider/service-requests/{request_id}/reject",
    response_model=ServiceRequestResponse
)
def reject_service_request(
    request_id: int,
    rejection: ServiceRequestReject,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.user_id == current_user.id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider profile not found"
        )

    service_request = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.id == request_id
    ).first()

    if service_request is None:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )

    if service_request.provider_id != provider.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to manage this request"
        )

    if service_request.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending requests can be rejected"
        )

    service_request.status = "rejected"
    service_request.reason = rejection.reason

    db.commit()
    db.refresh(service_request)

    return service_request

@app.patch(
    "/provider/service-requests/{request_id}/start",
    response_model=ServiceRequestResponse
)
def start_service_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.user_id == current_user.id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider profile not found"
        )
    service_request = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.id == request_id
    ).first()

    if service_request is None:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )
    if service_request.provider_id != provider.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to manage this request"
        )
    if service_request.status != "accepted":
        raise HTTPException(
            status_code=400,
            detail="Only accepted requests can be moved to in progress"
        )
    service_request.status = "in_progress"

    db.commit()
    db.refresh(service_request)

    return service_request

@app.patch(
    "/provider/service-requests/{request_id}/complete",
    response_model=ServiceRequestResponse
)
def complete_service_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.user_id == current_user.id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider profile not found"
        )
    service_request = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.id == request_id
    ).first()

    if service_request is None:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )
    if service_request.provider_id != provider.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to manage this request"
        )
    if service_request.status != "in_progress":
        raise HTTPException(
            status_code=400,
            detail="Only in-progress requests can be marked as completed"
        )
    service_request.status = "completed"

    db.commit()
    db.refresh(service_request)

    return service_request

@app.patch("/provider/service-requests/{request_id}/cancel", response_model=ServiceRequestResponse)
def provider_cancel_service_request(
    request_id: int,
    cancellation: ServiceRequestCancel,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    provider = db.query(ProviderModel).filter(
        ProviderModel.user_id == current_user.id
    ).first()

    if provider is None:
        raise HTTPException(
            status_code=404,
            detail="Provider profile not found"
        )

    service_request = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.id == request_id
    ).first()

    if service_request is None:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )

    if service_request.provider_id != provider.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to cancel this service request"
        )

    if service_request.status != "accepted":
        raise HTTPException(
            status_code=400,
            detail="Only accepted service requests can be cancelled"
        )

    service_request.status = "cancelled"
    service_request.reason = cancellation.reason

    db.commit()
    db.refresh(service_request)

    return service_request

@app.patch("/service-requests/{request_id}/cancel", response_model=ServiceRequestResponse)
def cancel_service_request(
    request_id: int,
    cancellation: ServiceRequestCancel,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    service_request = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.id == request_id
    ).first()

    if service_request is None:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )

    if service_request.customer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to cancel this service request"
        )

    if service_request.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending service requests can be cancelled"
        )

    service_request.status = "cancelled"
    service_request.reason = cancellation.reason

    db.commit()
    db.refresh(service_request)

    return service_request

@app.post(
    "/service-requests/{request_id}/review",
    response_model=ReviewWithProviderResponse
)
def create_review(
    request_id: int,
    review: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    service_request = db.query(ServiceRequestModel).filter(
        ServiceRequestModel.id == request_id
    ).first()

    if service_request is None:
        raise HTTPException(
            status_code=404,
            detail="Service request not found"
        )

    if service_request.customer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to review this service request"
        )

    if service_request.status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Only completed service requests can be reviewed"
        )

    existing_review = db.query(ReviewModel).filter(
        ReviewModel.service_request_id == request_id
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=409,
            detail="This service request has already been reviewed"
        )

    new_review = ReviewModel(
        service_request_id=request_id,
        rating=review.rating,
        comment=review.comment
    )

    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    return {
        "id": new_review.id,
        "service_request_id": new_review.service_request_id,
        "rating": new_review.rating,
        "comment": new_review.comment,
        "created_at": new_review.created_at,
        "provider_id": service_request.provider_id
    }

@app.get(
    "/providers/{provider_id}/reviews",
    response_model=list[ReviewWithProviderResponse]
)
def get_provider_reviews(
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

    reviews = db.query(ReviewModel).join(
        ServiceRequestModel,
        ReviewModel.service_request_id == ServiceRequestModel.id
    ).filter(
        ServiceRequestModel.provider_id == provider_id
    ).all()

    return [
        {
            "id": review.id,
            "service_request_id": review.service_request_id,
            "rating": review.rating,
            "comment": review.comment,
            "created_at": review.created_at,
            "provider_id": provider_id
        }
        for review in reviews
    ]
