# FixIt 🔧

**A service marketplace connecting customers with reliable local service providers.**

FixIt is a backend-focused software engineering project designed to make it easier for people to find and access local services such as plumbing, electrical repairs, cleaning, painting, carpentry and appliance repairs.

The platform aims to connect customers with service providers through a simple, accessible and reliable digital marketplace.

## Project Objectives

- Make it easier for customers to discover local service providers.
- Give service providers a platform to showcase their services.
- Simplify communication and service request management.
- Explore intelligent provider matching and AI-powered service discovery in future development.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API development |
| PostgreSQL | Relational database |
| SQLAlchemy | Database ORM |
| Psycopg 3 | PostgreSQL database driver |
| Pydantic | Data validation |
| Uvicorn | ASGI server |
| python-dotenv | Environment configuration |

## Current Features

The project is under active development.

Currently implemented:

- FastAPI application setup.
- PostgreSQL database connection.
- SQLAlchemy provider model.
- Provider registration.
- Retrieve all providers.
- Retrieve a provider by ID.
- Update provider information.
- Delete provider records.
- API testing through Swagger UI.
- Basic handling of missing provider records using HTTP 404 responses.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Application health check |
| POST | `/providers` | Register a provider |
| GET | `/providers` | Retrieve all providers |
| GET | `/providers/{provider_id}` | Retrieve one provider |
| PUT | `/providers/{provider_id}` | Update provider information |
| DELETE | `/providers/{provider_id}` | Delete a provider |

Interactive API documentation is available through Swagger UI at `/docs` when the application is running.

## Getting Started

### Prerequisites

- Python 3.13+
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone https://github.com/lillyadhis/FixIt.git
cd FixIt
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install fastapi uvicorn sqlalchemy "psycopg[binary]" python-dotenv
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/FixIt
```

Replace `YOUR_PASSWORD` with your local PostgreSQL password.

**Never commit your `.env` file or expose database credentials.**

### 5. Create the PostgreSQL database

Create a PostgreSQL database named `FixIt`.

The application uses SQLAlchemy to create missing tables from its database models.

### 6. Run the application

```bash
uvicorn app.main:app --reload
```

Open the following address in your browser:

```text
http://127.0.0.1:8000/docs
```

## Planned Development

The following features are planned for future implementation:

- User registration and authentication.
- Customer and provider profiles under one account.
- Service categories and provider listings.
- Customer service requests and provider responses.
- Request status tracking.
- Provider reviews and ratings.
- Provider verification.
- AI-powered service classification and provider matching.
- Improved search and recommendations.
- Automated testing and deployment.

## Project Status

**Active development — backend foundation and provider CRUD operations completed.**

FixIt is being developed incrementally, with an emphasis on backend engineering, database design, API development, security and practical software engineering principles.

---

*Built with Python, FastAPI and PostgreSQL.*
