# PULSE Operations Runbook

This runbook covers the local Docker Compose deployment. Run commands from the project directory.

## Container startup failure

1. Check Compose's state and reported error:

   ```sh
   docker compose ps
   docker compose up --build
   ```

2. Review the container output:

   ```sh
   docker compose logs --tail=100 pulse
   ```

3. Confirm Docker is running and port 8000 is not already occupied. If another local process owns the port, stop it or change the host-side port mapping in `compose.yaml`.
4. After correcting the cause, run `docker compose up --build -d` again.

## Unhealthy container

Inspect health state and recent logs:

```sh
docker compose ps
docker compose ps -aq pulse
docker inspect --format '{{json .State.Health}}' <container-id>
docker compose logs --tail=100 pulse
```

Replace `<container-id>` with the ID printed by the second command.

The health check calls `/healthz` inside the container using Python's standard-library `urllib`. Check that the app started, is listening on port 8000, and that the endpoint returns HTTP 200. A health failure marks the container unhealthy; the Compose restart policy does **not** restart a container solely because it is unhealthy. Resolve the issue, then recreate the service if needed with `docker compose up --build -d`.

## Application crash and automatic restart

Compose sets `restart: unless-stopped`. If the app process exits and the container stops, Docker attempts to restart it unless it was explicitly stopped. Find the container ID and check its restart count and recent logs:

```sh
docker compose ps -aq pulse
docker inspect --format 'restart count: {{.RestartCount}}' <container-id>
docker compose logs --tail=100 pulse
```

Replace `<container-id>` with the ID printed by the first command.

Look for the first error before repeated restarts. Fix the underlying configuration or application problem and recreate the service with `docker compose up --build -d`.

## Inspect logs

Follow current logs:

```sh
docker compose logs -f pulse
```

Each request is logged as one JSON line with timestamp, severity, method, path, status code, and duration in milliseconds. Exceptions include an exception field and are also sent to stderr/stdout through the application logger.

## Meaningful alert

For a deployment monitored by a local wrapper or dashboard, alert when `/healthz` fails repeatedly (for example, three consecutive failures at 15-second intervals). This detects sustained loss of service while avoiding paging on a single transient probe failure. The Compose health check provides the signal; Compose itself does not send notifications.
