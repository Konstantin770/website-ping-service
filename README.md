# Website Ping Service

A web service for monitoring website availability.

## Run

docker compose up --build

Open http://localhost:8002

## Tests

docker compose exec -T web python -m pytest -q

## Architecture

- FastAPI: Web application and API
- PostgreSQL: Website storage
- Redis: Monitoring statuses
- Worker: Background website checks

Only the worker may send HTTP requests to monitored websites.
