
# Changelog

All notable changes to AutoTracker will be documented in this file.

The project follows Semantic Versioning.

## [0.2.0] - 2026-12-12

### Added

- Vehicle management with full CRUD operations.
- Fuel tracking with refueling history.
- Vehicle maintenance and repair management.
- Automatic vehicle mileage updates.
- Fuel and maintenance expense statistics.
- Average fuel consumption calculations.
- Recorded mileage statistics.
- Maintenance reminders based on date and mileage.
- Upcoming, due soon and overdue reminder statuses.
- National Bank of Ukraine currency exchange API integration.
- Currency conversion from UAH to USD and EUR.
- API key authentication using the X-API-Key header.
- Automatic Git commit hash retrieval.
- Application version endpoint.
- Database connectivity health check.
- Automatic Swagger and OpenAPI documentation.

### Security

- Secure API key configuration using environment variables.
- Constant-time API key comparison.
- HTTP 401 responses for invalid or missing API keys.
- Exclusion of sensitive files from version control.

### Technical improvements

- SQLAlchemy database integration.
- SQLite relational database.
- Pydantic request and response validation.
- Modular API router architecture.
- Asynchronous external API requests.
- External service error handling.

## [0.1.0] - Initial development

### Added

- Git repository initialization.
- Python virtual environment configuration.
- Project dependencies.
- Initial FastAPI application.
- Centralized application settings.
- SQLite database connection.
- Initial database models.
- Project documentation and Git ignore rules.
