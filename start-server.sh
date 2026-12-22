#!/bin/sh
set -eu
cd "$(dirname "$0")"

compose() {
    docker compose -p skyspy -f docker-compose.yml -f docker-compose.pi-host.yml "$@"
}

wait_for_health() {
    containers="$*"
    for attempt in $(seq 1 120); do
        statuses=$(docker inspect --format '{{.State.Health.Status}}' "$@")
        if ! printf '%s\n' "$statuses" | grep -qvx healthy; then
            if [ "$1" = skyspy-postgres ] && ! docker exec skyspy-postgres sh -ec \
                'pg_isready -q -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'; then
                sleep 5
                continue
            fi
            return 0
        fi
        sleep 5
    done
    printf 'Timed out waiting for %s\n' "$containers" >&2
    compose ps
    return 1
}

compose config --quiet
compose up -d --no-build postgres redis
wait_for_health skyspy-postgres skyspy-redis

compose up -d --no-build --no-deps api celery-worker celery-worker-realtime
wait_for_health skyspy-api skyspy-celery-worker skyspy-celery-worker-realtime
compose ps
