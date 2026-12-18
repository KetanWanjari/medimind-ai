# MediMind AI - System Architecture

## Overview
MediMind AI is a comprehensive AI-powered healthcare management platform built with a modern microservices-ready architecture. The system follows a clean separation of concerns with distinct layers for presentation, business logic, data access, and AI/ML services.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   Patient   │  │   Doctor    │  │   Nurse     │  │   Admin     │        │
│  │   Portal    │  │   Portal    │  │   Portal    │  │   Portal    │        │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘        │
└─────────┼────────────────┼────────────────┼────────────────┼────────────────┘
          │                │                │                │
          └────────────────┴────────────────┴────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           API GATEWAY (Nginx)                                │
│                    Rate Limiting │ SSL Termination │ Routing               │
└─────────────────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          BACKEND API (FastAPI)                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                      AUTHENTICATION LAYER                            │    │
│  │  JWT Access Tokens (15min) │ Refresh Tokens (7 days) │ Argon2id    │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                     AUTHORIZATION LAYER                              │    │
│  │  Role-Based (Patient/Doctor/Nurse/Admin) │ Object-Level Access      │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌─────────────────┐   │
│  │  Patient API │  │  Doctor API  │  │  Nurse API   │ │   Admin API     │   │
│  └──────────────┘ └──────────────┘ └──────────────┘ └─────────────────┘   │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌─────────────────┐   │
│  │Appointment API│ │Medical Rec API│ │ Vitals API   │ │  AI/ML API      │   │
│  └──────────────┘ └──────────────┘ └──────────────┘ └─────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          DATA LAYER (PostgreSQL)                             │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────────────┐   │
│  │  Users &    │ │  Clinical   │ │  Documents  │ │  AI/ML              │   │
│  │  Roles      │ │  Data       │ │  & Files    │ │  Models & Logs      │   │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Frontend
- **Framework**: React 18+ with TypeScript
- **Build Tool**: Vite 5+
- **Styling**: Tailwind CSS 3.4+
- **State Management**: TanStack Query (React Query) for server state, Zustand for client state
- **Routing**: React Router 6+
- **Forms**: React Hook Form + Zod validation
- **Charts**: Recharts 2.12+
- **UI Components**: Headless UI + Custom components
- **Testing**: Vitest + React Testing Library, Playwright for E2E

### Backend
- **Framework**: FastAPI 0.109+ with Python 3.11+
- **ORM**: SQLAlchemy 2.0+ with async support
- **Migrations**: Alembic 1.13+
- **Validation**: Pydantic 2.5+
- **Authentication**: python-jose (JWT), passlib (Argon2id)
- **Database**: PostgreSQL 15+ with asyncpg
- **AI/ML**: scikit-learn, pandas, numpy, PyTorch
- **Testing**: pytest 7.4+ with pytest-asyncio

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Reverse Proxy**: Nginx (Alpine)
- **Database**: PostgreSQL 15 (Alpine)
- **Volume Management**: Docker named volumes
- **Health Checks**: Native Docker health checks

## Database Schema Design

### Core Entities

#### Users & Authentication
- **users**: Core user accounts with email, username, hashed password, profile info
- **roles**: System roles (patient, doctor, nurse, admin) with JSON permissions
- **refresh_tokens**: JWT refresh token rotation with revocation tracking
- **password_reset_tokens**: Secure password reset with expiry
- **email_verification_tokens**: Email verification workflow
- **audit_logs**: Comprehensive audit trail for compliance

#### Patient Domain
- **patient_profiles**: Extended patient info (medical, insurance, emergency contacts)
- **allergies**: Patient allergies with severity and verification
- **medications**: Current and historical medications
- **vital_signs**: Time-series vital signs with nurse attribution

#### Clinical Domain
- **doctor_profiles**: Doctor credentials, specializations, availability
- **nurse_profiles**: Nurse credentials, assignments, certifications
- **nurse_patient_assignments**: Many-to-many nurse-patient relationships
- **appointments**: Scheduling with conflict prevention (unique constraints)
- **medical_records**: Clinical encounters with SOAP structure
- **diagnoses**: ICD-10 coded diagnoses with status tracking
- **prescriptions**: Medication orders with refill tracking
- **clinical_notes**: Structured clinical documentation
- **nursing_assessments**: Structured nursing assessments (SOAP)
- **medication_administrations**: Administration records with verification

#### Documents & AI
- **uploaded_documents**: Secure file storage with metadata and AI processing
- **notifications**: Multi-channel notifications with priorities
- **ai_assessments**: AI model invocations with results and clinical review
- **model_versions**: ML model registry with metrics and approval tracking

### Key Database Features
- **UUID Primary Keys**: All entities use UUIDs for distributed systems compatibility
- **Soft Deletes**: All entities support soft delete with `is_deleted` and `deleted_at`
- **Timestamps**: Automatic `created_at` and `updated_at` on all entities
- **Indexes**: Strategic indexes on foreign keys, status fields, and common query patterns
- **Constraints**: Check constraints for vital signs ranges, unique constraints for business rules
- **Enum Types**: PostgreSQL enums for type-safe categorical data

## API Design

### RESTful Conventions
- **Base Path**: `/api/v1/`
- **Resource Naming**: Plural nouns (`/patients`, `/appointments`)
- **HTTP Methods**: GET, POST, PATCH, DELETE
- **Status Codes**: Standard HTTP status codes
- **Error Format**: Consistent error envelope with code, message, type, details

### Authentication
- **Access Tokens**: Short-lived (15 min) JWT Bearer tokens
- **Refresh Tokens**: Long-lived (7 days) with rotation and revocation
- **Token Claims**: sub, user_id, roles, exp, iat, iss, aud, jti, type
- **Security**: Argon2id password hashing, secure JWT signing

### Authorization
- **Role-Based**: Middleware dependencies for role requirements
- **Object-Level**: Resource ownership checks in service layer
- **Permissions**: JSON-based permission system in roles table

### Request/Response
- **Pagination**: Cursor-based with page/page_size, returns total_pages, has_next/prev
- **Filtering**: Query parameters for common filters
- **Sorting**: sort_by and sort_order parameters
- **Validation**: Pydantic models for all request/response bodies

## AI/ML Architecture

### Health Risk Assessment
- **Model**: RandomForestClassifier (200 estimators, max_depth=10)
- **Features**: 17 clinical features (demographics, vitals, lifestyle, family history)
- **Output**: Risk score (0-1), category (low/medium/high), confidence, feature contributions
- **Training**: Synthetic data generation (10k samples) with clinical risk factor weighting
- **Safety**: Disclaimers, clinical review required, not for diagnosis

### Health Insights Generation
- **Trend Analysis**: Linear regression on vital signs time series
- **Anomaly Detection**: Normal range checking + rolling z-score (2.5 sigma)
- **Correlation Analysis**: Pearson correlation between paired measurements
- **Insight Types**: Trends, anomalies, correlations, milestones, reminders

### Document Processing
- **PDF Extraction**: pdfplumber for text and table extraction
- **Image OCR**: pytesseract for scanned documents
- **DICOM Parsing**: pydicom for medical imaging metadata
- **Structure Extraction**: Regex-based section parsing (SOAP, diagnoses, medications, labs)
- **Summarization**: Rule-based clinical summary with critical value detection

### Healthcare Chat Assistant
- **Intent Classification**: Keyword-based intent detection (9 categories)
- **Risk Assessment**: Emergency/high/medium/low risk classification
- **Knowledge Base**: Curated health topics with info, when-to-seek-care, self-care
- **Resources**: Links to CDC, NIH, Mayo Clinic, emergency services
- **Safety**: Never diagnoses, prescribes, or replaces professional care

## Security Measures

### Authentication Security
- **Password Hashing**: Argon2id (time_cost=3, memory_cost=64MB, parallelism=4)
- **JWT Security**: HS256 with 32-byte secret, issuer/audience validation
- **Token Rotation**: Refresh tokens rotated on each use, old tokens revoked
- **Account Lockout**: 5 failed attempts → 15 min lockout

### Authorization Security
- **Role Enforcement**: Middleware checks on every protected endpoint
- **Object Ownership**: Service-layer validation of resource access
- **Admin Separation**: Admin operations require explicit admin role

### Data Protection
- **Encryption at Rest**: PostgreSQL transparent encryption (deployment dependent)
- **Encryption in Transit**: TLS 1.3 enforced via Nginx
- **File Upload Validation**: MIME type, size (10MB), extension validation
- **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries
- **Input Validation**: Pydantic models with strict validation

### Audit & Compliance
- **Audit Logging**: All auth events, data access, modifications logged
- **Immutable Logs**: Append-only audit trail with user, action, resource, IP, UA
- **HIPAA Considerations**: PHI access logging, role-based access, encryption

### Rate Limiting
- **API Rate Limit**: 100 requests/minute per IP (configurable)
- **Auth Endpoints**: Stricter limits (5-10 requests/5 min)
- **Implementation**: In-memory with Redis-ready interface

## Deployment Architecture

### Docker Compose Services
```
services:
  db:          PostgreSQL 15 (persistent volume)
  backend:     FastAPI + Uvicorn (hot reload in dev)
  frontend:    Nginx + Vite build (multi-stage)
  nginx:       Reverse proxy (production profile)
```

### Network Topology
- **Internal Network**: `medimind-network` (bridge)
- **External Ports**: 3000 (frontend), 8000 (backend), 5432 (DB optional)
- **Service Discovery**: Docker DNS (service names as hostnames)

### Health Checks
- **Database**: `pg_isready` every 10s
- **Backend**: `/health` endpoint every 30s
- **Frontend**: Nginx health check
- **Startup**: Dependency ordering with `depends_on` + health conditions

### Persistence
- **PostgreSQL Data**: Named volume `postgres_data`
- **Uploads**: Named volume `uploads_data`
- **Nginx Logs**: Named volume `nginx_logs`

## Scalability Considerations

### Horizontal Scaling
- **Stateless Backend**: Multiple backend replicas behind Nginx
- **Session Storage**: JWT tokens (no server-side sessions)
- **Database**: Read replicas for query distribution
- **File Storage**: S3-compatible object storage for uploads

### Caching Strategy
- **API Responses**: Redis for frequent queries (patient lists, appointments)
- **ML Models**: In-memory model caching with version awareness
- **Static Assets**: Nginx caching with long TTL

### Background Processing
- **Celery Workers**: For AI inference, document processing, notifications
- **Redis Broker**: Task queue with priority support
- **Flower Monitoring**: Task monitoring dashboard

## Monitoring & Observability

### Logging
- **Structured Logging**: JSON format with correlation IDs
- **Log Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Centralized**: Ready for ELK/Grafana Loki integration

### Metrics
- **Prometheus Metrics**: HTTP latency, error rates, DB pool, cache hits
- **Custom Metrics**: AI inference time, model accuracy, business KPIs
- **Health Endpoints**: `/health` for liveness, `/ready` for readiness

### Tracing
- **OpenTelemetry Ready**: Context propagation through async calls
- **Request IDs**: Correlation IDs for end-to-end tracing

## Development Workflow

### Local Development
```bash
# Start all services
docker compose up --build

# Or run individually
cd backend && uvicorn app.main:app --reload
cd frontend && npm run dev
```

### Database Migrations
```bash
cd backend
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Testing
```bash
# Backend
cd backend && pytest

# Frontend
cd frontend && npm test
cd frontend && npx playwright test
```

## Future Enhancements

### Planned Features
1. **Real-time Notifications**: WebSocket integration
2. **Telehealth**: Video consultation integration (WebRTC)
3. **Mobile Apps**: React Native / Flutter clients
4. **FHIR Integration**: HL7 FHIR R4 compliance
5. **Advanced AI**: Deep learning models, federated learning
6. **Multi-tenancy**: Organization-level isolation
7. **Audit Dashboard**: Compliance reporting UI
8. **Patient Portal**: Mobile-responsive PWA

### Technical Improvements
1. **Event Sourcing**: CQRS for audit trail
2. **GraphQL API**: Flexible data fetching
3. **Service Mesh**: Istio for microservices
4. **GitOps**: ArgoCD for deployments
5. **Chaos Engineering**: Resilience testing