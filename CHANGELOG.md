
# Changelog

All notable changes to AutoTracker will be documented in this file.

The project follows Semantic Versioning.

## [1.0.1] - API Routing and Audit Improvements

### Added

- Dedicated API access through the existing api subdomain.
- SHA-256 API key fingerprints in HTTP request logs.
- Three automated request logging tests.
- API subdomain Nginx configuration.

### Improved

- Request auditability without exposing secret API keys.
- Compatibility with existing laboratory services.
- Deployment documentation.

### Testing

- All 39 automated tests passed.

## [1.0.0] - Final Release

### Added

- Production deployment through Nginx reverse proxy.
- Public HTTPS access using an existing domain.
- Support for the /autotracker/ URL prefix.
- Reverse proxy configuration in the repository.
- Swagger support behind Nginx.
- Final deployment documentation.

### Improved

- Frontend compatibility with local and production environments.
- Systemd configuration for reverse proxy deployment.
- Compatibility with existing websites and API services.

### Testing

- All 36 automated tests passed before the final release.

## [0.5.0] - Testing and Deployment

### Added

- 36 automated tests using Pytest.
- Isolated in-memory SQLite test database.
- Mocked external NBU API responses.
- Automated validation of rate limiting and API errors.
- Ubuntu Server deployment on DigitalOcean.
- Dedicated application system user.
- Systemd service configuration.
- Automatic application startup and restart on failure.
- Deployment and testing documentation.

## [0.4.0] - Web Interface Release

### Added

- Responsive dark-themed web dashboard.
- Ukrainian-language interface.
- Complete frontend integration with REST API.
- CRUD forms for vehicles, fuel and maintenance records.
- Live expense and fuel consumption statistics.
- Vehicle filtering and maintenance reminders.
- NBU currency converter.
- API authentication and error handling.

### Security

- Password-style API key input.
- API keys stored only in active page memory.
- Safe rendering of user-provided text.

## [0.3.0] - Security and Monitoring

### Added

- Per-key API rate limiting.
- Sliding-window rate limiting algorithm.
- Configurable request limit of 60 requests per minute.
- HTTP 429 Too Many Requests responses.
- Retry-After response header.
- Automatic access recovery after the rate limit window.
- HTTP request logging middleware.
- Request processing time measurement.
- X-Process-Time response header.
- Console and file-based access logging.
- Automatic log rotation.

### Security

- SHA-256 hashing of API keys for rate limit tracking.
- Thread-safe request counters.
- Exclusion of sensitive authentication credentials from application access logs.
- Exclusion of generated log files from version control.

### Technical improvements

- Centralized request monitoring.
- Logging of HTTP methods, paths, client IP addresses and status codes.
- Configurable log rotation with a 5 MB file size limit.
- Public system endpoints remain accessible after rate limit exhaustion.

## [0.2.0] - Core API Release

### Added

- Vehicle management with full CRUD operations.
- Fuel tracking and refueling history.
- Vehicle maintenance and repair management.
- Automatic vehicle mileage updates.
- Fuel and maintenance expense statistics.
- Average fuel consumption calculations.
- Recorded mileage statistics.
- Maintenance reminders based on date and mileage.
- National Bank of Ukraine currency exchange API integration.
- Currency conversion from UAH to USD and EUR.
- API key authentication.
- Automatic Git commit hash retrieval.
- Application version endpoint.
- Database connectivity health check.
- Swagger and OpenAPI documentation.

### Security

- API key configuration using environment variables.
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
