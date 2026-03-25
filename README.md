# Customer Data Pipeline

A data pipeline with 3 Docker services that fetches customer data from a Flask mock API, ingests it through a FastAPI pipeline, and stores it in PostgreSQL.

## Architecture

```
Flask (JSON) → FastAPI (Ingest) → PostgreSQL → API Response
```

| Service          | Port | Description                          |
|------------------|------|--------------------------------------|
| mock-server      | 5000 | Flask API serving mock customer data |
| pipeline-service | 8000 | FastAPI data ingestion pipeline      |
| postgres         | 5432 | PostgreSQL data storage              |

## Prerequisites

- Docker Desktop (running)
- Python 3.10+
- Git

## Quick Start

```bash
# Start all services
docker-compose up -d --build

# Verify services are running
docker-compose ps
```

## API Endpoints

### Flask Mock Server (port 5000)

| Endpoint               | Method | Description                        |
|------------------------|--------|------------------------------------|
| `/api/customers`       | GET    | Paginated customer list            |
| `/api/customers/{id}`  | GET    | Single customer by ID              |
| `/api/health`          | GET    | Health check                       |

### FastAPI Pipeline Service (port 8000)

| Endpoint               | Method | Description                        |
|------------------------|--------|------------------------------------|
| `/api/ingest`          | POST   | Ingest data from Flask into DB     |
| `/api/customers`       | GET    | Paginated customers from DB        |
| `/api/customers/{id}`  | GET    | Single customer from DB            |
| `/api/health`          | GET    | Health check                       |

## Testing

```bash
# 1. Test Flask health
curl http://localhost:5000/api/health

# 2. Get paginated customers from Flask
curl "http://localhost:5000/api/customers?page=1&limit=5"

# 3. Get single customer from Flask
curl http://localhost:5000/api/customers/CUST001

# 4. Trigger data ingestion
curl -X POST http://localhost:8000/api/ingest

# 5. Get customers from PostgreSQL via FastAPI
curl "http://localhost:8000/api/customers?page=1&limit=5"

# 6. Get single customer from PostgreSQL
curl http://localhost:8000/api/customers/CUST001
```

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── database.py
    ├── Dockerfile
    └── requirements.txt
```

## Stopping Services

```bash
docker-compose down
# To also remove volumes:
docker-compose down -v
```
