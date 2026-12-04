# PULSE – Local Service Reliability Platform

PULSE is a small local HTTP service for demonstrating basic service reliability practices: health and status endpoints, structured request logs, automated tests, and a container with health monitoring and a restart policy. It uses no external services or cloud infrastructure.

## Architecture

- **FastAPI** serves `GET /healthz` and `GET /api/v1/status`.
- **Process uptime** is measured from startup with `time.monotonic()`; it resets when the process restarts.
- **JSON request logs** are written to stdout and include timestamp, severity, method, path, status code, and request duration.
- **Docker Compose** builds and runs one container, publishes port 8000, checks `/healthz` with Python's built-in `urllib`, and uses `unless-stopped` for exited containers.

## Prerequisites

- Docker Engine with the Docker Compose plugin
- Python 3.12 and pip (for running tests on the host)

## Start the service

From the project directory, run:

```sh
docker compose up --build -d
```

This builds the image and starts PULSE in the background. Compose reports container health with:

```sh
docker compose ps
```

## Verify health and status

The health endpoint should return HTTP 200 and `{"status":"healthy"}`:

```sh
python -c "from urllib.request import urlopen; response = urlopen('http://localhost:8000/healthz'); print(response.status, response.read().decode())"
```

Inspect service name, version, status, and uptime:

```sh
python -c "from urllib.request import urlopen; print(urlopen('http://localhost:8000/api/v1/status').read().decode())"
```

## Run tests

Create a virtual environment with Python 3.12:

```sh
python3.12 -m venv .venv   # macOS/Linux
```

On Windows PowerShell, use this command instead:

```powershell
py -3.12 -m venv .venv
```

Activate it (PowerShell: `.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`), install the pinned development dependencies, and run pytest:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Inspect logs

Follow the JSON logs from the container:

```sh
docker compose logs -f pulse
```

Each request log includes a UTC timestamp, severity, method, path, HTTP status code, and duration in milliseconds.

## Shut down

Stop and remove the container and Compose network:

```sh
docker compose down
```

The `unless-stopped` policy restarts the container after an exit unless it was explicitly stopped. Docker marks a running container unhealthy when health checks fail, but the restart policy does not restart a container solely because it is unhealthy. See [the runbook](docs/runbook.md) for troubleshooting.

## How I used Codex

I used OpenAI Codex as a coding assistant to help plan the project structure and
implement the initial FastAPI application, Docker configuration, automated tests,
and operational documentation.

I reviewed the generated files, installed the dependencies, ran the test suite,
built and started the Docker container, and manually verified both HTTP endpoints.
I also reviewed the Docker health-check and restart-policy behavior to understand
the difference between an unhealthy container and a process that exits.

## What I would improve with more time

I would add container-level integration tests and monitoring with actionable
alerts, so service failures and recovery behavior can be detected and verified
automatically.

## Own-work declaration

I confirm that this submission represents my own work. I used OpenAI
Codex as a coding assistant during planning and implementation. I reviewed
the generated code and documentation, ran the tests, built and verified
the container, and take responsibility for understanding and explaining
the submitted implementation.
