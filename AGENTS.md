# Project instructions

## Modules

- app/sites: Website storage and API
- app/normalization: URL normalization
- app/monitoring: Worker and Redis statuses
- app/web: Web interface
- app/core: Configuration and connections

## Rules

- Use feature branches and pull requests.
- Keep changes small and focused.
- Add tests for new functionality.
- Never commit secrets.
- Never send requests to monitored websites from API handlers.
- Read monitoring statuses only from Redis.

## Tests

docker compose exec -T web python -m pytest -q
