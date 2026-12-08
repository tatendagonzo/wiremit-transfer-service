
# Wiremit Transfer Service

[![CI](https://github.com/tatendagonzo/wiremit-transfer-service/actions/workflows/ci.yml/badge.svg)](https://github.com/tatendagonzo/wiremit-transfer-service/actions/workflows/ci.yml)

A full-stack demonstration application for creating,
viewing and managing USD money transfers.
Overview
This project explores the implementation of a simple
money transfer service, with an emphasis on accurate
financial calculations, data integrity, API validation,
automated testing and reproducible deployment.

The application will include a REST API, a PostgreSQL
database and a responsive web interface.
Technology Stack
Layer	Technology
Frontend	React, TypeScript and Vite
Backend	Python and FastAPI
Database	PostgreSQL
ORM	SQLAlchemy
Testing	Pytest
Containerisation	Docker and Docker Compose
Continuous Integration	GitHub Actions
Version Control	Git and GitHub

Project Structure
- backend/ - REST API and business logic.
- frontend/ - Web application.
- database/ - Database schema, sample data and SQL queries.
- .github/workflows/ - Automated CI workflows.
Development Status
The project is currently under development.
Security and Scope
This application is a demonstration service using
synthetic customer and transfer data. It does not
process real payments or move real money.

Sensitive configuration must be supplied through
environment variables and must not be committed
to version control.


## Database Design

The service uses PostgreSQL with three related tables:

- `customers`: stores synthetic customer information.
- `recipients`: stores saved recipients belonging to
  individual customers.
- `transfers`: stores transfer amounts, fees, totals,
  statuses and creation timestamps.

### Data Integrity

Primary keys uniquely identify records, while foreign
keys enforce relationships between tables.

A composite foreign key ensures that a transfer's
recipient belongs to the customer making the transfer.

Database constraints enforce:

- Transfer amounts between USD 10 and USD 1,000.
- A 3% transfer fee with a minimum of USD 2.
- A total equal to the amount plus the fee.
- Valid transfer statuses.

Monetary values use PostgreSQL NUMERIC rather than
floating-point data types.

### Database Scripts

- `database/schema.sql`: creates tables, constraints
  and indexes.
- `database/sample_data.sql`: inserts three fictional
  customers, four recipients and ten transfers.
- `database/queries.sql`: contains the three reporting
  queries required by the practical.

### Database Assumptions

- All transfers are denominated in USD.
- Sample data is fictional and intended for a fresh
  database.
- The monthly report includes all transfer statuses,
  including failed and cancelled transfers.
- Monthly totals represent recorded transfer values
  and calculated fees, not realised revenue.
- Customers without transfers are included with zero
  monthly totals.
- Monetary amounts are stored to two decimal places.
- Calendar-month reporting uses the Africa/Harare
  timezone.


## Transfer Fee Calculation

Wiremit charges a fee of 3% of the transfer amount,
subject to a minimum fee of USD 2.00.

The total payable is the transfer amount plus the fee.

### Formula

Fee = max(amount * 0.03, 2.00)

Total = amount + fee

### Implementation

The fee calculation is implemented as a reusable
function in `backend/app/fee.py`.

The original implementation contained three direct
logic errors:

1. It calculated 30% instead of 3%.
2. It used a comparison operator instead of assignment.
3. It rounded the fee to a whole number.

The corrected implementation also addresses monetary
precision by using Python's Decimal class rather than
floating-point arithmetic.

### Rounding Assumption

Fees are rounded to two decimal places using the
ROUND_HALF_UP rounding convention.

This is consistent with the PostgreSQL fee constraint
for positive transfer amounts.

### Fee Examples

| Amount (USD) | Fee (USD) | Total (USD) |
| ---: | ---: | ---: |
| 10.00 | 2.00 | 12.00 |
| 50.00 | 2.00 | 52.00 |
| 66.67 | 2.00 | 68.67 |
| 100.00 | 3.00 | 103.00 |
| 1000.00 | 30.00 | 1030.00 |

### Unit Tests

The fee tests cover all five examples specified in
the assessment, as well as rounding behaviour,
the minimum fee threshold and return precision.

To run the fee tests from the backend directory,
using an active Python virtual environment:
`````````````````
    python -m pip install -r requirements.txt
    python -m pytest tests/test_fee.py -v

````````
TASK 3 
## Backend Architecture

The backend uses FastAPI to expose a REST API and
SQLAlchemy to execute parameterised PostgreSQL queries.

Database configuration is supplied through environment
variables. The private .env file is excluded from Git.

Database sessions are managed through FastAPI dependency
injection and closed after each request.

### Health Check

GET /health executes a lightweight SQL query to verify
database connectivity.

- HTTP 200: API and database are available.
- HTTP 503: Database is unavailable.

Interactive API documentation is available at /docs.

The local API runs on port 8000. PostgreSQL is accessible
through local port 15432, mapped to container port 5432.
## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /health | Check database availability |
| POST | /transfers | Create a pending transfer |
| GET | /transfers/{id} | Retrieve a transfer |
| PATCH | /transfers/{id}/cancel | Cancel a pending transfer |
| GET | /customers/{id}/transfers | List and filter transfers |
| GET | /customers | List demonstration customers |
| GET | /customers/{id}/recipients | List saved recipients |

### Validation and Error Handling

The API validates transfer amounts, required fields,
customer existence and recipient ownership.

Pydantic validation errors are converted to HTTP 400
to comply with the practical requirements.

Fees and totals are calculated on the server using
the existing Decimal-based fee function.

New transfers are saved with PENDING status.

### Transfer Cancellation

Cancellation uses an atomic conditional SQL update.
Only transfers with PENDING status can be cancelled.
Repeated cancellation attempts return HTTP 409.

### API Assumptions

- Transfer amounts support a maximum of two decimal places.
- Monetary response values are represented as decimal strings.
- Cancelling a nonexistent transfer returns HTTP 404.
- Request validation failures return HTTP 400.
- Customer and recipient listing endpoints support the web UI.
- Authentication and actual payment processing are outside
  the scope of this demonstration.

  ## Automated Testing

The project includes unit tests and API integration
tests implemented using Pytest.

### Unit Tests

Unit tests verify the transfer fee calculation,
including the five required examples, rounding
behaviour and decimal precision.

### Integration Tests

API integration tests use FastAPI TestClient and
a real PostgreSQL test database.

The tests cover:

- Database health and simulated connection failure.
- Successful transfer creation.
- Minimum fee calculation.
- Invalid transfer amounts and missing fields.
- Customer existence and recipient ownership.
- Transfer retrieval and missing records.
- Transfer cancellation and cancellation conflicts.
- Transfer history ordering and status filtering.
- Customer and recipient listing.

### Test Isolation

Integration tests use a separate database named
wiremit_test.

FastAPI dependency overrides direct API requests
to the test database during testing.

Each test runs within a transaction that is rolled
back afterwards. This preserves the original sample
records and makes tests repeatable.

PostgreSQL identity sequences may advance during
rolled-back transactions, so tests do not depend
on consecutive transfer IDs.

### Running Tests

From the backend directory, using the activated
Python virtual environment, execute:

    python -m pytest -v

Integration tests require PostgreSQL and a dedicated
wiremit_test database initialised using the schema
and sample data scripts.

## Running with Docker Compose

Docker and Docker Compose are required.

Copy .env.example to .env and configure a disposable
local database password.

From the project root, start the application:

    docker compose up --build -d

### Application Addresses

- API: http://127.0.0.1:18000
- Swagger: http://127.0.0.1:18000/docs
- Health: http://127.0.0.1:18000/health

PostgreSQL automatically creates the database schema,
loads synthetic sample records and initialises a
separate integration testing database.

The API uses internal container port 8000, mapped
to host port 18000 to avoid local port conflicts.

### Running Automated Tests

    docker compose exec -T api python -m pytest -v -o cache_dir=/tmp/pytest_cache

### Viewing Logs

    docker compose logs api
    docker compose logs db

### Stopping the Application

    docker compose down

Database records persist in a named Docker volume.

The database is accessible through the internal Docker
network and is not directly exposed to the host.

The API container runs as a non-root user.

## Continuous Integration

GitHub Actions automatically runs the backend
validation workflow on every push and pull request.

The pipeline:

1. Checks out the repository.
2. Validates Docker Compose configuration.
3. Builds and starts the API and PostgreSQL.
4. Verifies API health.
5. Executes all 33 automated tests.
6. Displays service logs if a failure occurs.
7. Removes the temporary testing environment.

The pipeline uses disposable database credentials
and does not require production secrets.

Using Docker Compose in both development and CI
reduces environment inconsistencies.

## Web Application

The optional web interface uses React, TypeScript,
Vite, Tailwind CSS and Lucide icons.

It supports customer and recipient selection,
transfer creation, fee previews, transfer history,
status filtering and pending transfer cancellation.

The frontend communicates with the existing REST API.
Financial calculations and final validation remain
authoritative on the backend.

For local frontend development, start the backend
using Docker Compose, then run the following from
the frontend directory:

    npm install
    npm run dev

The development interface is available at:

http://127.0.0.1:5173

The production build can be generated using:

    npm run build

    ## Full-stack Deployment

Docker Compose starts three services:

- React frontend served by Nginx.
- FastAPI backend.
- PostgreSQL database.

Start the complete application from the project root:

    docker compose up --build -d --wait

Web dashboard: http://127.0.0.1:18080

API documentation: http://127.0.0.1:18000/docs

API health: http://127.0.0.1:18000/health

The frontend uses a multi-stage Docker build.
Node.js compiles the application, and Nginx serves
the resulting static assets.

Nginx proxies requests under /api/ to FastAPI
through the internal Docker network.

CI also validates frontend compilation, linting,
HTTP availability and reverse proxy connectivity.