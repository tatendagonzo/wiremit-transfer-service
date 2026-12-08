# Wiremit Transfer Service

[![CI](https://github.com/tatendagonzo/wiremit-transfer-service/actions/workflows/ci.yml/badge.svg)](https://github.com/tatendagonzo/wiremit-transfer-service/actions/workflows/ci.yml)

A full-stack USD money transfer management application developed for the Wiremit Graduate Trainee Engineering Practical Assessment.

**Author:** Tatenda Alistair Gonzo

## Overview

The application allows demonstration customers to create transfers to saved recipients, calculate transfer fees, retrieve transfer histories, filter transactions by status and cancel pending transfers.

The project implements the required database schema, financial calculation, REST API, automated testing, Docker deployment and continuous integration. A responsive web dashboard is included as an additional demonstration of the backend functionality.

All customer information and transactions are synthetic. No real money is transferred.

## Quick Start

### Prerequisites

- Git
- Docker
- Docker Compose
- An available internet connection for the initial build

Python, Node.js and PostgreSQL do not need to be installed separately when using Docker Compose.

### 1. Clone the repository

```bash
git clone https://github.com/tatendagonzo/wiremit-transfer-service.git
cd wiremit-transfer-service
```

### 2. Configure the environment

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux or macOS:

```bash
cp .env.example .env
```

Edit `.env` and replace the example password with a disposable local database password.

The `.env` file is excluded from version control. Do not use production credentials.

### 3. Start the application

```bash
docker compose up --build -d --wait
```

Docker Compose builds and starts the frontend, backend and PostgreSQL database. The database schema, synthetic sample data and dedicated testing database are automatically initialised on the first startup.

### 4. Access the application

| Service | URL |
| --- | --- |
| Web dashboard | http://127.0.0.1:18080 |
| REST API | http://127.0.0.1:18000 |
| Swagger documentation | http://127.0.0.1:18000/docs |
| API health check | http://127.0.0.1:18000/health |

Check service availability:

```bash
docker compose ps
```

## Technology Stack

| Layer | Technology |
| --- | --- |
| Frontend | React, TypeScript, Tailwind CSS |
| Frontend tooling | Vite, ESLint, Lucide React |
| Web server | Nginx |
| Backend | Python 3.14, FastAPI |
| Validation | Pydantic |
| Database access | SQLAlchemy, Psycopg |
| Database | PostgreSQL 16 |
| Testing | Pytest, FastAPI TestClient |
| Deployment | Docker, Docker Compose |
| Continuous integration | GitHub Actions |

## System Architecture

```mermaid
flowchart TD
    Browser[Browser] -->|HTTP 18080| Frontend[React and Nginx]
    Frontend -->|API reverse proxy| API[FastAPI]
    Browser -->|HTTP 18000| API
    API -->|SQLAlchemy and Psycopg| DB[(PostgreSQL)]
    DB --> Volume[Persistent Docker Volume]
```

The React application communicates with FastAPI through Nginx using relative API paths. PostgreSQL is accessible through the internal Docker network and is not directly exposed to the host.

## Project Structure

```text
wiremit-transfer-service/
├── .github/
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── app/
│   │   ├── database.py
│   │   ├── fee.py
│   │   ├── main.py
│   │   └── schemas.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_api.py
│   │   └── test_fee.py
│   ├── Dockerfile
│   └── requirements.txt
├── database/
│   ├── schema.sql
│   ├── sample_data.sql
│   ├── queries.sql
│   └── init_test.sql
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── api.ts
│   │   ├── types.ts
│   │   └── index.css
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Task 1: Database

The relational database contains three main entities:

- Customers
- Recipients
- Transfers

```mermaid
erDiagram
    CUSTOMERS ||--o{ RECIPIENTS : owns
    CUSTOMERS ||--o{ TRANSFERS : creates
    RECIPIENTS ||--o{ TRANSFERS : receives
```

The database includes primary keys, foreign keys, ownership constraints, monetary constraints and indexes supporting transfer retrieval and reporting.

The sample dataset contains three customers, four recipients and ten transfers with different statuses and creation dates.

### Reporting Queries

The SQL reporting file implements:

1. Pending transfers older than one hour, including customer and recipient names.
2. Current-month transfer amounts and fees per customer, ordered by total transfer amount.
3. Customers who have never created a transfer.

Run the reporting queries from the project root using Windows PowerShell:

```powershell
Get-Content -Raw database/queries.sql | docker compose exec -T db psql -U wiremit -d wiremit -v ON_ERROR_STOP=1
```

Linux or macOS:

```bash
docker compose exec -T db psql -U wiremit -d wiremit -v ON_ERROR_STOP=1 < database/queries.sql
```

These commands assume the default demonstration database name and username.

## Task 2: Fee Calculation

The transfer fee is 3% of the amount, subject to a minimum fee of USD 2.00.

```text
fee = max(amount × 0.03, 2.00)
total = amount + fee
```

The original implementation contained the following issues:

- It used 30% instead of 3%.
- It used comparison instead of assignment when applying the minimum fee.
- It rounded the result to a whole number instead of two decimal places.

The corrected implementation uses Python's `Decimal` type and `ROUND_HALF_UP` to preserve monetary precision.

| Amount (USD) | Fee (USD) | Total (USD) |
| ---: | ---: | ---: |
| 10.00 | 2.00 | 12.00 |
| 50.00 | 2.00 | 52.00 |
| 66.67 | 2.00 | 68.67 |
| 100.00 | 3.00 | 103.00 |
| 1,000.00 | 30.00 | 1,030.00 |

The same fee calculation function is reused by the transfer creation endpoint.

## Task 3: REST API

Interactive documentation is available at `/docs`.

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Check database connectivity |
| POST | `/transfers` | Create a pending transfer |
| GET | `/transfers/{id}` | Retrieve a transfer |
| PATCH | `/transfers/{id}/cancel` | Cancel a pending transfer |
| GET | `/customers/{id}/transfers` | Retrieve customer transfer history |
| GET | `/customers` | List demonstration customers |
| GET | `/customers/{id}/recipients` | List saved recipients |

The last two endpoints support the additional web interface.

### Example Transfer Request

`POST /transfers`

```json
{
  "customerId": 1,
  "recipientId": 1,
  "amount": "100.00"
}
```

Expected HTTP status: `201 Created`.

Example response:

```json
{
  "id": 11,
  "customer_id": 1,
  "recipient_id": 1,
  "amount": "100.00",
  "fee": "3.00",
  "total": "103.00",
  "status": "PENDING",
  "created_at": "2026-12-08T12:00:00+02:00"
}
```

The actual transfer ID and timestamp are generated by PostgreSQL.

### Business Rules

- Transfer amounts must be between USD 10.00 and USD 1,000.00.
- The customer must exist.
- The recipient must belong to the selected customer.
- Fees and totals are calculated on the server.
- New transfers have PENDING status.
- Only pending transfers may be cancelled.
- Transfer history is ordered newest first.
- History supports an optional status filter, for example `/customers/1/transfers?status=PENDING`.

### HTTP Status Codes

| Status | Meaning |
| --- | --- |
| 200 | Successful retrieval or cancellation |
| 201 | Transfer created |
| 400 | Invalid request |
| 404 | Record not found |
| 409 | Transfer cancellation conflict |
| 500 | Unexpected database operation failure |
| 503 | Database unavailable during health check |

## Automated Testing

The backend includes 33 automated tests:

- 8 fee calculation unit tests.
- 25 API integration test cases.

Run all tests:

```bash
docker compose exec -T api python -m pytest -v -o cache_dir=/tmp/pytest_cache
```

Integration tests use a dedicated PostgreSQL database named `wiremit_test`.

FastAPI dependency overrides and database savepoints allow tests to exercise real database operations without permanently modifying the sample records.

The suite covers valid and invalid requests, monetary calculations, ownership checks, retrieval, cancellation, status filtering and database health.

## Task 4: Docker and Continuous Integration

Docker Compose manages three services:

- PostgreSQL database with persistent storage.
- FastAPI backend running as a non-root user.
- React production build served through Nginx.

The frontend uses a multi-stage Docker build to separate application compilation from runtime serving.

GitHub Actions automatically validates the application on every push and pull request.

The pipeline performs Docker builds, frontend linting, TypeScript compilation, service health checks, reverse proxy smoke tests and automated backend testing.

## Web Dashboard

The optional web application provides:

- Customer and recipient selection.
- Transfer creation.
- Estimated fee and total calculation.
- Customer transfer statistics.
- Transfer history and status filtering.
- Pending transfer cancellation.
- Validation, loading and error messages.
- Responsive layout.

Frontend fee calculations are estimates. The backend remains the authoritative source for financial calculations and transfer validation.

### Frontend Development

With the Docker backend running:

```bash
cd frontend
npm ci
npm run dev
```

Development URL: http://127.0.0.1:5173

Validate the frontend:

```bash
npm run lint
npm run build
```

## Engineering Decisions

### Financial Precision

Decimal arithmetic is used on the backend rather than binary floating-point arithmetic. PostgreSQL monetary constraints provide an additional layer of data integrity.

### Recipient Ownership

A composite foreign key ensures that a transfer cannot reference a recipient belonging to another customer, even if application-level validation is bypassed.

### Atomic Cancellation

Transfer cancellation uses a conditional SQL update that changes the status only when the existing status is PENDING. This prevents competing cancellation requests from both succeeding.

### Parameterised SQL

User input is supplied through bound SQL parameters rather than directly interpolated into SQL statements.

### Reproducibility

Docker Compose is shared between local deployment and CI to reduce differences between development and testing environments.

## Assumptions and Limitations

- All transfers are denominated in USD.
- Fees use half-up rounding to two decimal places.
- Transfer amounts support up to two decimal places.
- Monthly reporting uses the Africa/Harare timezone.
- Monthly reporting includes all transfer statuses and customers with zero monthly transfers.
- Monetary API response values are represented as decimal strings.
- Request validation errors return HTTP 400.
- Cancelling a nonexistent transfer returns HTTP 404.
- Sample records are generated relative to database initialisation time.
- Customer selection is for demonstration purposes and is not an authentication mechanism.
- Authentication, real payment processing, exchange rates and external financial integrations are outside the current scope.
- Automated frontend browser interaction tests have not been implemented.
- The backend test suite currently reports a non-blocking HTTPX deprecation warning.

This application is an engineering demonstration, not a production-ready financial service.

## Future Improvements

With additional development time, the following improvements would be prioritised:

1. Authentication and customer-level authorisation.
2. Idempotency keys to prevent accidental duplicate transfer creation.
3. Database migrations and structured audit logging.
4. Pagination and automated frontend browser testing.
5. Production monitoring, security hardening and dependency maintenance.

## Useful Docker Commands

View running services:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs api
docker compose logs frontend
docker compose logs db
```

Stop the application while preserving database records:

```bash
docker compose down
```

**Warning:** Adding `-v` removes the associated database volume and its contents. Only use it when intentionally resetting disposable demonstration data.

## Author

Tatenda Alistair Gonzo

Developed for the Wiremit Graduate Trainee Engineering Practical Assessment.

AI-assisted and Internet development was used for implementation guidance, debugging and documentation. The implementation was reviewed and tested throughout development.