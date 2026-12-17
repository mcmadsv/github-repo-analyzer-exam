
# GitHub Repository Analyzer

A Python application for analyzing and comparing public GitHub repositories.

## Features

- Analyze and compare repositories
- View stars, forks, open issues and pull requests
- View days since last push
- Visualize programming language distribution
- Input validation and error handling

## Technologies

Python, Flask, Streamlit, httpx, uv and Docker Compose.

## Getting started

Start Docker Desktop and run:

```bash
docker compose up --build
```

Frontend: http://localhost:8501

Backend: http://localhost:5000

## API

Example of a GET request:

```
http://localhost:5000/repositories/pallets/flask
```

The swagger.json file can be imported into Postman.

## Limitations

Only public repositories are supported. Requests are limited by the GitHub API rate limit. The latest push date does not necessarily reflect repository quality.

## Stop the application

```bash
docker compose down
```

## Ruff

```bash
uv run ruff check .
uv run ruff format --check .
```
