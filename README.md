# Smart Health API Platform

> A production-grade REST API for health record management with AI-powered oral cancer risk prediction.

[![CI/CD](https://github.com/yourusername/smart-health-api/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/yourusername/smart-health-api/actions)
[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green.svg)](https://fastapi.tiangolo.com) 
[![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
📝 [Read the full technical writeup](https://dev.to/priyadharshiny13/building-smart-health-api)

---

## Overview

Smart Health API is a full-stack backend platform built for healthcare applications. It combines secure health record management with a CNN-based oral cancer prediction engine — deployable with a single `docker compose up`.

### Key Features

| Feature | Details |
|---|---|
| 🔐 JWT Authentication | Role-based access: Patient / Doctor / Admin |
| 📋 Health Records | Full CRUD with MySQL + SQLAlchemy ORM |
| 🧠 CNN Prediction | Upload lip/tongue images → get cancer risk score |
| ⚙️ Async Processing | Celery + Redis for background report generation |
| 🐳 Docker Ready | Full stack with compose (API + DB + Redis + Worker) |
| 🚀 CI/CD | GitHub Actions → Docker Hub → AWS EC2 auto-deploy |
| 📖 Auto Docs | Swagger UI at `/docs`, ReDoc at `/redoc` |

---

## Architecture

```
smart-health-api/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   │           ├── auth.py           # Register, Login
│   │           ├── users.py          # Profile, Admin user list
│   │           ├── health_records.py # CRUD health records
│   │           ├── predict.py        # CNN image prediction
│   │           └── reports.py        # Async report generation
│   ├── core/
│   │   ├── config.py                 # Pydantic settings
│   │   ├── security.py               # JWT + bcrypt
│   │   └── celery_app.py             # Celery setup
│   ├── db/
│   │   ├── base.py                   # SQLAlchemy base + model imports
│   │   └── session.py                # DB engine + session
│   ├── models/                       # SQLAlchemy ORM models
│   ├── schemas/                      # Pydantic request/response schemas
│   ├── services/                     # Business logic layer
│   └── ml/
│       ├── model_loader.py           # TensorFlow model loader
│       ├── preprocessor.py           # Image preprocessing pipeline
│       └── weights/                  # Place your .h5 model here
├── tests/                            # Pytest test suite
├── scripts/
│   ├── init_db.py                    # Create all DB tables
│   └── seed_data.py                  # Seed demo users + records
├── alembic/                          # DB migrations
├── .github/workflows/ci-cd.yml       # GitHub Actions pipeline
├── Dockerfile                        # Multi-stage production build
└── docker-compose.yml                # Full stack setup
```

---

## Tech Stack

- **Runtime**: Python 3.11
- **Framework**: FastAPI + Uvicorn
- **Database**: MySQL 8.0 with SQLAlchemy ORM + Alembic migrations
- **Auth**: JWT (python-jose) + bcrypt (passlib)
- **Task Queue**: Celery + Redis
- **ML/AI**: TensorFlow / Keras CNN for oral cancer classification
- **Image Processing**: Pillow + OpenCV + NumPy
- **Containerisation**: Docker + Docker Compose
- **CI/CD**: GitHub Actions → AWS EC2
- **Testing**: Pytest + FastAPI TestClient

---

## Quick Start

### 1. Clone and configure

```bash
git clone https://github.com/yourusername/smart-health-api.git
cd smart-health-api
cp .env.example .env
# Edit .env with your values
```

### 2. Run with Docker (recommended)

```bash
docker compose up --build
```

This starts:
- **API** → http://localhost:8000
- **MySQL** → localhost:3306
- **Redis** → localhost:6379
- **Celery Worker** → background task processor

### 3. Initialise the database

```bash
docker compose exec api python scripts/init_db.py
docker compose exec api python scripts/seed_data.py
```

### 4. View API docs

Open http://localhost:8000/docs for Swagger UI.

---

## API Endpoints

### Authentication
```
POST  /api/v1/auth/register   Register a new user
POST  /api/v1/auth/login      Login → receive JWT token
```

### Users
```
GET   /api/v1/users/me        Get current user profile
PUT   /api/v1/users/me        Update profile
GET   /api/v1/users/          List all users (Admin only)
```

### Health Records
```
POST  /api/v1/health-records/          Create a new record
GET   /api/v1/health-records/          List my records
GET   /api/v1/health-records/{id}      Get single record
PUT   /api/v1/health-records/{id}      Update a record
DELETE /api/v1/health-records/{id}     Delete a record
```

### CNN Prediction
```
POST  /api/v1/predict/oral-cancer      Upload image → get risk prediction
GET   /api/v1/predict/history          View my prediction history
```

### Reports (Async)
```
POST  /api/v1/reports/generate         Trigger async report generation
GET   /api/v1/reports/status/{task_id} Poll task status
POST  /api/v1/reports/bulk-process     Batch process records
```

---

## Example: Predict Oral Cancer Risk

```bash
# 1. Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Priya","email":"priya@test.com","password":"Pass@123","role":"patient"}'

# 2. Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=priya@test.com&password=Pass@123"

# 3. Predict (replace TOKEN and image path)
curl -X POST http://localhost:8000/api/v1/predict/oral-cancer \
  -H "Authorization: Bearer TOKEN" \
  -F "file=@/path/to/image.jpg"
```

**Response:**
```json
{
  "id": 1,
  "prediction_label": "Non-Cancer",
  "confidence_score": 0.9312,
  "raw_scores": {"Non-Cancer": 0.9312, "Cancer": 0.0688},
  "model_version": "1.0.0",
  "risk_message": "✅ No significant risk detected. Continue regular check-ups..."
}
```

---

## Adding Your CNN Model

Place your trained TensorFlow model in `app/ml/weights/`:

```bash
cp your_model.h5 app/ml/weights/oral_cancer_model.h5
```

Update `MODEL_PATH` in `.env`. The model must:
- Accept input shape `(batch, 224, 224, 3)` with values in `[0, 1]`
- Output softmax probabilities for 2 classes: `[Non-Cancer, Cancer]`

> Without a model file, the API runs in **mock mode** — predictions are random, all endpoints still work normally for development.

---

## Running Tests

```bash
# Without Docker
pip install -r requirements.txt
pytest tests/ -v

# With Docker
docker compose exec api pytest tests/ -v
```

---

## Deployment on AWS EC2

1. Launch an EC2 instance (Ubuntu 22.04, t3.medium recommended)
2. Install Docker and Docker Compose
3. Clone this repo on the server
4. Add secrets to GitHub:
   - `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`
   - `DOCKER_USERNAME`, `DOCKER_PASSWORD`
5. Push to `main` — GitHub Actions handles the rest

```bash
# On EC2 manually (first time)
git clone https://github.com/yourusername/smart-health-api.git /opt/smart-health-api
cd /opt/smart-health-api
cp .env.example .env && nano .env
docker compose up -d
```

---

## Demo Credentials (after seeding)

| Role | Email | Password |
|---|---|---|
| Admin | admin@smarthealth.com | Admin@123 |
| Doctor | doctor@smarthealth.com | Doctor@123 |
| Patient | patient@smarthealth.com | Patient@123 |

---

## License

MIT © Priyadharshiny J
