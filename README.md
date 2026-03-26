# Supply Chain Optimization Platform

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

Supply Chain Optimization Platform is a full stack application for monitoring inventory, forecasting demand, and generating replenishment recommendations across multiple warehouses. It combines operational dashboards with optimization services to help supply chain teams reduce stockouts, improve reorder decisions, and coordinate inventory movement more effectively.

## Table of Contents

- [Overview](#overview)
- [Feature Highlights](#feature-highlights)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Repository Structure](#repository-structure)
- [Available Application Areas](#available-application-areas)
- [Screenshots](#screenshots)
- [Getting Started](#getting-started)
- [Local Development](#local-development)
- [Testing](#testing)
- [Configuration](#configuration)
- [API Documentation](#api-documentation)
- [Development Notes](#development-notes)
- [Roadmap Suggestions](#roadmap-suggestions)
- [License](#license)

## Overview

This repository includes:

- A FastAPI backend for authentication, inventory operations, forecasting, optimization, and dashboard APIs
- A React + TypeScript frontend for operational workflows and KPI visibility
- Docker Compose infrastructure for local development with PostgreSQL, Redis, InfluxDB, Celery, and Nginx

The codebase is organized as a multi-service system intended for local development, experimentation, and future production hardening.

## Feature Highlights

- JWT-based authentication and protected frontend routes
- Product, warehouse, inventory, and order management APIs
- Dashboard endpoints for operational visibility
- Demand forecasting with moving average and exponential smoothing logic
- Inventory optimization with Economic Order Quantity, reorder point, safety stock, reorder recommendations, and transfer suggestions
- Background processing support through Celery and Redis
- Time-series and metrics integration via InfluxDB

## Technology Stack

### Backend

- Python 3.11+
- FastAPI
- SQLAlchemy 2.x
- Pydantic v2
- PostgreSQL
- Redis
- Celery
- InfluxDB
- NumPy, Pandas, SciPy, PuLP, Prophet, Torch

### Frontend

- React 18
- TypeScript
- Vite
- React Router
- TanStack Query
- Tailwind CSS
- Recharts
- Axios

### Infrastructure

- Docker
- Docker Compose
- Nginx

## Architecture

The backend follows a layered structure that separates HTTP concerns from business logic and persistence models:

```text
Routers -> Services -> Models / Database
        -> Schemas
        -> Core infrastructure
```

Primary backend modules:

- `backend/app/api/routers`: route definitions and request handling
- `backend/app/services`: business logic for forecasting, inventory, products, and optimization
- `backend/app/models`: SQLAlchemy models
- `backend/app/schemas`: request and response contracts
- `backend/app/core`: configuration, middleware, security, logging, and exception handling

Primary frontend modules:

- `frontend/src/pages`: application screens
- `frontend/src/components`: reusable UI building blocks
- `frontend/src/api`: API client and endpoint wrappers
- `frontend/src/hooks`: shared frontend behavior such as authentication state

## Repository Structure

```text
supply-chain-optimization/
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- db/
|   |   |-- models/
|   |   |-- schemas/
|   |   `-- services/
|   |-- tests/
|   |-- Dockerfile
|   |-- pyproject.toml
|   `-- requirements.txt
|-- frontend/
|   |-- src/
|   |   |-- api/
|   |   |-- components/
|   |   |-- hooks/
|   |   |-- pages/
|   |   |-- test/
|   |   `-- types/
|   |-- Dockerfile
|   `-- package.json
|-- nginx/
|-- docker-compose.yml
|-- openapi.json
|-- pyproject.toml
|-- requirements.txt
`-- SPEC.md
```

## Available Application Areas

The current frontend and backend structure indicates support for the following functional areas:

- Authentication
- Dashboard
- Products
- Inventory
- Orders
- Forecasting
- Optimization
- Health monitoring

## Screenshots

### Frontend

#### Signup Experience

Authentication entry point for onboarding and user access flows.

![Signup Experience](assets/Signup.png)

#### Dashboard Overview

Operational dashboard for monitoring KPIs, inventory activity, and optimization related workflows.

![Dashboard Overview](assets/Dashboard.png)

### Backend

#### API Documentation

Interactive API surface for backend routes, request models, and service exploration.

![Backend API Documentation](assets/endpoints.png)

## Getting Started

### Prerequisites

- Python 3.11 or later
- Node.js 18 or later
- Docker Desktop or Docker Engine with Compose support

## Local Development

### Run with Docker Compose

1. Create a backend environment file:

```bash
cd backend
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

2. Start the full stack:

```bash
docker compose up --build
```

3. Access the services:

- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend API: [http://localhost:8000](http://localhost:8000)
- API documentation: [http://localhost:8000/docs](http://localhost:8000/docs)
- Nginx: [http://localhost](http://localhost)
- InfluxDB: [http://localhost:8086](http://localhost:8086)

### Run the Backend Locally

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

On Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Run the Frontend Locally

```bash
cd frontend
npm install
npm run dev
```

## Testing

### Backend

```bash
cd backend
pytest
```

### Frontend

```bash
cd frontend
npm run test:run
```

## Configuration

Application behavior is primarily controlled through environment variables in `backend/.env`.

Common settings include:

- `DATABASE_URL`
- `REDIS_URL`
- `CELERY_BROKER_URL`
- `CELERY_RESULT_BACKEND`
- `INFLUXDB_URL`
- `INFLUXDB_TOKEN`
- `INFLUXDB_ORG`
- `INFLUXDB_BUCKET`
- `RATE_LIMIT_PER_MINUTE`
- `SECRET_KEY` and token settings for authentication

The sample configuration in the repository is intended for development only. Replace all default credentials, tokens, and secrets before using this project in any shared or production environment.

## API Documentation

Once the backend is running, interactive API documentation is available at:

- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

An OpenAPI snapshot is also included in [`openapi.json`](D:/PythonLearning_2026/supply-chain-optimization/openapi.json).

## Development Notes

- The repository includes both backend and frontend test suites.
- Docker Compose defines local services for PostgreSQL, Redis, InfluxDB, the backend API, a Celery worker, the frontend app, and Nginx.
- Git ignore rules have been added to exclude local virtual environments, `node_modules`, caches, logs, and environment files from version control.

## Roadmap Suggestions

The current implementation provides a solid functional base. Logical next improvements include:

- database migrations and seed workflow documentation
- production deployment instructions
- CI/CD automation
- role-based authorization hardening
- deeper forecasting and optimization model documentation
- architecture diagrams and API examples

## License

No license file is currently included in this repository. Add a `LICENSE` file if you intend to distribute or open-source the project.
