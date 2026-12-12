
# AutoTracker

![Version](https://img.shields.io/badge/version-0.2.0-blue)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-green)
![Database](https://img.shields.io/badge/Database-SQLite-lightgrey)

AutoTracker is a Python-based application for tracking vehicle maintenance, fuel consumption, mileage, and operating expenses.

## Current version

0.2.0 - Core API Release

## Implemented features

- Vehicle management.
- Fuel tracking and refueling history.
- Maintenance and repair records.
- Automatic mileage updates.
- Fuel consumption calculations.
- Expense and mileage statistics.
- Maintenance reminders.
- NBU currency exchange API integration.
- Currency conversion.
- API key authentication.
- Automatic Git version retrieval.
- Database health monitoring.
- Swagger and OpenAPI documentation.

## Technology stack

- Python
- FastAPI
- Uvicorn
- SQLAlchemy
- SQLite
- Pydantic
- HTTPX
- Git and GitHub

## API overview

The application currently provides 21 main API endpoints.

| Category | Endpoints |
|---|---:|
| Vehicles | 5 |
| Fuel records | 5 |
| Maintenance records | 5 |
| Statistics | 3 |
| Reminders | 1 |
| Currency | 2 |

## System endpoints

- GET /
- GET /version
- GET /health
- GET /auth/check
- GET /docs
- GET /openapi.json

## Authentication

Protected endpoints require a valid API key in the X-API-Key HTTP header.

API keys are stored in a local environment configuration file and are not included in the repository.

## Local installation

Create a virtual environment:

    python -m venv .venv

Activate the virtual environment on Windows:

    .venv\Scripts\Activate.ps1

Install project dependencies:

    python -m pip install -r requirements.txt

Copy .env.example to .env and replace the placeholder API key with a secure random key.

Start the application:

    python -m uvicorn app.main:app --reload

## API documentation

Swagger UI:

http://127.0.0.1:8000/docs

OpenAPI schema:

http://127.0.0.1:8000/openapi.json

## Roadmap

- Request rate limiting.
- Request logging.
- Web-based user interface.
- Automated testing.
- Ubuntu Server deployment.
- Nginx reverse proxy.
- HTTPS configuration.

## Changelog

See CHANGELOG.md for the version history.

## Author

Roman Tutskyi

Group: KISK-11

## Project status

Under active development.
