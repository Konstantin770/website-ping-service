# Agent Instructions

## Project

Website Ping Service is a website availability
monitoring service built with Python and FastAPI.

## Module boundaries

- app/core: configuration, database connections
  and internal service health checks.
- app/normalization: pure URL normalization.
- app/sites: database models, storage and sites API.
- app/monitoring: HTTP checks, worker and Redis statuses.
- app/web: HTML, CSS, JavaScript and GUI routes.

The core module must not depend on feature modules.
Normalization must not depend on databases or HTTP clients.
The worker may read website models.
The sites API may read cached monitoring statuses.
The web module communicates with the API.

## Mandatory rules

- Only the monitoring worker may request external sites.
- Never perform external website checks in API handlers.
- Never perform external website checks in browser code.
- Read monitoring statuses exclusively from Redis.
- Every stored status must have a TTL.
- Check every unique site once per monitoring cycle.
- Normalize URLs before saving them.
- Reject non-public IP destinations.
- Do not enable automatic HTTP redirects.
- Do not disable HTTPS certificate verification.
- Never commit secrets or the .env file.
- Do not introduce unrelated features.
- Keep changes inside the relevant module.

## Code conventions

- Use Python 3.11 or newer.
- Follow PEP 8.
- Prefer small functions with clear responsibilities.
- Use understandable variable and function names.
- Use environment variables for configuration.
- Use timezone-aware UTC timestamps.
- Use logging instead of print for application logs.
- Add tests for changed functionality.
- Use Alembic for database schema changes.

## Git workflow

1. Update main.
2. Create a feature branch.
3. Implement one focused feature.
4. Run automated tests.
5. Commit and push the feature branch.
6. Create a Pull Request.
7. Merge only after successful CI.

Never push directly to main.
Never bypass required CI checks.

## Run

```bash
docker compose up -d --build --wait
```

## Tests

```bash
docker compose stop worker
docker compose exec -T web python -m pytest -v
docker compose start worker
```

Use mocks for external HTTP requests in unit tests.
Use real PostgreSQL and Redis for integration tests.
Remove temporary test data after testing.

## Logs

```bash
docker compose logs --tail=50 web
docker compose logs --tail=50 worker
```

## Definition of done

- All automated tests pass.
- CI passes.
- No secrets are committed.
- Module boundaries are respected.
- Documentation reflects current behavior.
- All changes are merged through a Pull Request.
