
# AutoTracker

![Version](https://img.shields.io/badge/version-1.0.1-blue)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-green)
![Database](https://img.shields.io/badge/Database-SQLite-lightgrey)

AutoTracker is a Python-based application for tracking vehicle maintenance, fuel consumption, mileage, and operating expenses.

## Current version

1.0.1 - Final Release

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
- API rate limiting.
- HTTP request logging.
- Automatic log rotation.
- Request processing time measurement.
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

The application provides 21 main API endpoints.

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

## Rate limiting

Protected endpoints are limited to 60 requests per minute per API key by default.

The limit is configurable using RATE_LIMIT_PER_MINUTE.

When the limit is exceeded, the API returns HTTP 429 Too Many Requests with a Retry-After response header.

Rate limit counters are stored in memory and reset when the server restarts. The current implementation uses a single Uvicorn worker.

## Request logging

HTTP requests are logged to:

    logs/access.log

The application access log includes:

- Request date and time.
- Client IP address.
- HTTP method.
- Request path.
- Response status code.
- Processing duration in milliseconds.

Log files are rotated automatically.

Authentication headers and request bodies are not recorded by the application logging middleware.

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

## Web interface

The application provides a responsive Ukrainian-language dashboard.

Open http://127.0.0.1:8000/dashboard

Features:

- Vehicle, fuel and maintenance record management.
- Expense, fuel consumption and mileage statistics.
- Maintenance reminders.
- NBU currency conversion.
- API key authentication.

The API key is stored only in the active page memory.

## Automated testing

Run the automated test suite:

    python -m pytest tests/ -v

The project includes 39 automated tests covering:

- API authentication.
- Vehicle, fuel and maintenance CRUD operations.
- Statistics and maintenance reminders.
- Currency conversion and external API failures.
- API rate limiting.
- Web interface and system endpoints.

Tests use an isolated in-memory SQLite database.

## Ubuntu Server deployment

The application is deployed on a DigitalOcean Droplet
running Ubuntu 24.04 LTS.

Deployment configuration:

- Python 3.12 virtual environment.
- Dedicated unprivileged autotracker user.
- Uvicorn with a single worker.
- Systemd service with automatic startup.
- SQLite database.
- 1 GB swap space.

The Systemd configuration is available in:

    deployment/autotracker.service

Check service status:

    systemctl status autotracker

The backend listens on 127.0.0.1:8000.
Public HTTPS access is provided by Nginx.

## Production deployment

AutoTracker is deployed on DigitalOcean Ubuntu Server.

### Public addresses

- Dashboard: https://roman-tutskyi.politechlinux.webuniverseua.com/autotracker/
- Swagger: https://roman-tutskyi.politechlinux.webuniverseua.com/autotracker/docs
- Health: https://roman-tutskyi.politechlinux.webuniverseua.com/autotracker/health
- Version: https://roman-tutskyi.politechlinux.webuniverseua.com/autotracker/version

### Infrastructure

- Ubuntu 24.04 LTS.
- Nginx reverse proxy.
- HTTPS with Let's Encrypt certificate.
- Uvicorn with a single worker.
- Systemd automatic startup.
- Dedicated unprivileged system user.
- SQLite database.
- 1 GB swap space.

The application is hosted under the /autotracker/ path
without replacing existing websites and API services.

Deployment configuration files:

- deployment/autotracker.service
- deployment/nginx.conf

## Final project results

- 21 main REST API endpoints.
- 39 successful automated tests.
- Responsive Ukrainian-language web interface.
- API key authentication.
- API rate limiting and request logging.
- External NBU API integration.
- Automatic Git version retrieval.
- Public HTTPS deployment.

## Changelog

See CHANGELOG.md for the version history.

## Author

Roman Tutskyi

Group: KISK-11

## Project status

Completed - version 1.0.1.

## Dedicated API subdomain

- API: https://api.roman-tutskyi.politechlinux.webuniverseua.com/autotracker/
- Swagger: https://api.roman-tutskyi.politechlinux.webuniverseua.com/autotracker/docs
- Health: https://api.roman-tutskyi.politechlinux.webuniverseua.com/autotracker/health
- Version: https://api.roman-tutskyi.politechlinux.webuniverseua.com/autotracker/version

The existing web interface and laboratory services remain available.

Request logs include timestamps, client IP addresses, API key
fingerprints, HTTP methods, endpoints, status codes and processing times.
Raw API keys are never written to the access log.

API reverse proxy configuration:
deployment/nginx-api.conf

