#!/usr/bin/env bash
set -euo pipefail
# Does not reset or remove persistent volumes.
docker compose config --quiet
docker compose up -d --build
for attempt in {1..30}; do
  container_id=$(docker compose ps -q formaforge)
  health=$(docker inspect --format '{{.State.Health.Status}}' "$container_id")
  if [[ "$health" == healthy ]]; then
    docker compose exec -T formaforge /app/backend/.venv/bin/python -c "import json,urllib.request; assert json.load(urllib.request.urlopen('http://127.0.0.1:7865/api/health'))['status']=='ok'"
    exit 0
  fi
  sleep 2
done
printf '%s\n' 'Container did not become healthy.' >&2
exit 1
