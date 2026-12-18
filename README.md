<div align="center">

# 🩺 MediMind AI

**An AI-powered healthcare management platform for patients, doctors, nurses and administrators.**

Manage patient records, appointments, vitals, clinical notes and medical documents in one place, with explainable AI health-risk insights built in.

![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3-06B6D4?logo=tailwindcss&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [API](#-api)
- [Testing](#-testing)
- [Security](#-security)
- [Documentation](#-documentation)
- [Disclaimer](#%EF%B8%8F-disclaimer)
- [License](#-license)

## 🌟 Overview

MediMind AI is a full-stack digital healthcare platform with four role-based portals. Patients track their own health data and appointments, clinicians manage care, administrators oversee the system, and an AI/ML layer turns the data into risk assessments, trends and document summaries.

## ✨ Features

| Portal | What it offers |
|---|---|
| 👤 **Patient** | Profile, medical history & allergies, medications, appointment booking, document uploads, vital-sign tracking, AI health insights, notifications |
| 👨‍⚕️ **Doctor** | Patient directory with search/filter, patient details, clinical notes & diagnoses, clinical records, appointment management |
| 👩‍⚕️ **Nurse** | Assigned-patient monitoring, vital-signs entry, nursing assessments, medication administration records |
| 🛡️ **Admin** | User & staff management, audit logs, appointment overview, system settings & statistics |

### 🤖 AI / ML

- **Health risk assessment** with explainable output (`backend/app/ml/health_risk.py`)
- **Health insights & trend analysis** from historical vitals (`insights.py`)
- **Medical document processing**: PDF/image text extraction and summarisation via pdfplumber + Tesseract OCR (`document_processor.py`)
- **Healthcare chat assistant** for educational guidance (`chat_assistant.py`)

### 🔐 Authentication

- Registration with email verification, login, password reset
- JWT access tokens (15 min) with rotating refresh tokens (7 days)
- Role-based access control: Patient, Doctor, Nurse, Administrator

## 🛠 Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query, Zustand, React Hook Form + Zod, Recharts, Axios |
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy 2 (async), Alembic, Pydantic 2, python-jose, passlib (Argon2id) |
| **Database** | PostgreSQL 15 (asyncpg) |
| **AI / ML** | scikit-learn, pandas, NumPy, PyTorch, pdfplumber, pytesseract |
| **Infrastructure** | Docker, Docker Compose, Nginx |
| **Testing** | Pytest, Vitest, React Testing Library, Playwright |

## 🏗 Architecture

```
  Patient / Doctor / Nurse / Admin portals  (React + Vite)
                      │
                      ▼
          Nginx  (reverse proxy, rate limiting, SSL)
                      │
                      ▼
     FastAPI backend  ── Auth (JWT) ── RBAC ── AI/ML services
                      │
                      ▼
               PostgreSQL 15
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for the full design.

## 📁 Project Structure

```
medimind-ai/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── api/v1/          # Routers: auth, users, patients, doctors, nurses, appointments, ai, admin
│   │   ├── core/            # Config, database, security
│   │   ├── middleware/      # Auth middleware
│   │   ├── ml/              # AI/ML modules
│   │   ├── models/          # SQLAlchemy models
│   │   └── schemas/         # Pydantic schemas
│   ├── alembic/             # Database migrations
│   └── tests/               # Pytest suite
├── frontend/                # React + TypeScript application
│   └── src/
│       ├── components/      # Layout, auth guards, UI components
│       ├── context/         # Auth context
│       ├── pages/           # public / patient / doctor / nurse / admin pages
│       └── services/        # API client
├── database/seeds/          # Seed data (roles)
├── infrastructure/nginx/    # Nginx configuration
├── docker-compose.yml       # Service orchestration
└── .env.example             # Environment template
```

## 🚀 Getting Started

### Prerequisites

- Docker & Docker Compose **or**
- Node.js 18+, Python 3.11+ and PostgreSQL 15+ for local development

### Option 1: Docker (recommended)

```bash
git clone https://github.com/KetanWanjari/medimind-ai.git
cd medimind-ai
cp .env.example .env        # then set APP_SECRET_KEY and JWT_SECRET_KEY
docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Interactive API docs (Swagger) | http://localhost:8000/docs |

### Option 2: Local development

**Backend**

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp ../.env.example .env         # point DATABASE_URL at your local PostgreSQL
alembic upgrade head
uvicorn app.main:app --reload
```

**Frontend**

```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

More detail, including Windows-specific steps, is in [RUN_INSTRUCTIONS.md](RUN_INSTRUCTIONS.md).

## 🔌 API

All endpoints are versioned under `/api/v1`:

| Prefix | Purpose |
|---|---|
| `/auth` | Register, login, refresh, email verification, password reset |
| `/users` | User accounts |
| `/patients` | Patient profiles, records, vitals, documents |
| `/doctors` | Doctor operations and clinical notes |
| `/nurses` | Nursing assessments, vitals, medication administration |
| `/appointments` | Scheduling and management |
| `/ai` | Risk assessment, insights, document processing, chat |
| `/admin` | Administration, audit logs, settings |

Full, interactive documentation is generated by FastAPI at `/docs` (Swagger UI) and `/redoc`.

## 🧪 Testing

```bash
# Backend
cd backend && pytest

# Frontend unit tests
cd frontend && npm test

# End-to-end
cd frontend && npx playwright test
```

Results from the latest run are in [TEST_REPORT.md](TEST_REPORT.md).

## 🔒 Security

- Argon2id password hashing
- Short-lived JWT access tokens with rotating refresh tokens
- Role-based and object-level authorization
- Pydantic input validation and ORM-parameterised queries
- Configurable CORS and rate limiting
- File-upload validation (MIME type, size, content)
- Audit logging of administrative actions

> Never commit your `.env` file. Use `.env.example` as the template and generate strong, unique secrets for production.

## 📚 Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md): system architecture
- [RUN_INSTRUCTIONS.md](RUN_INSTRUCTIONS.md): detailed setup guide
- [TASKS.md](TASKS.md): implementation task tracking
- [TEST_REPORT.md](TEST_REPORT.md): test results

## ⚠️ Disclaimer

MediMind AI is a software project for learning and demonstration. Its AI outputs are **not medical advice** and must not be used for diagnosis or treatment decisions. Always consult a qualified healthcare professional.

## 📄 License

Released under the [MIT License](LICENSE).
