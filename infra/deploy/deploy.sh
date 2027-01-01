#!/bin/sh
# Runs on the server. Usage: deploy.sh <api_digest> <web_digest>
# 1. Record the current digests. 2. Run migrations (expand-only). 3. Switch images.
# 4. Check health. 5. On failure, switch back to the recorded digests.
set -eu
cd /opt/masar/infra/compose
API_NEW=$1
WEB_NEW=$2
ENV_FILE=.env
prev_api=$(grep '^API_DIGEST=' "$ENV_FILE" | cut -d= -f2)
prev_web=$(grep '^WEB_DIGEST=' "$ENV_FILE" | cut -d= -f2)
compose() { docker compose -f compose.yaml -f compose.prod.yaml "$@"; }

set_digests() {
  sed -i "s|^API_DIGEST=.*|API_DIGEST=$1|; s|^WEB_DIGEST=.*|WEB_DIGEST=$2|" "$ENV_FILE"
}

echo "Deploying api=$API_NEW web=$WEB_NEW (previous api=$prev_api web=$prev_web)"
set_digests "$API_NEW" "$WEB_NEW"
compose pull api web worker
# Migrations must be backward compatible (expand, then contract in a later release),
# so the previous version keeps working if we roll back below.
compose run --rm migrate
compose up -d --no-deps api worker web

healthy=0
for i in $(seq 1 30); do
  if curl -fsS "https://$(grep '^SITE_DOMAIN=' "$ENV_FILE" | cut -d= -f2)/ar" >/dev/null \
     && compose exec -T api python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/readyz',timeout=2)"; then
    healthy=1; break
  fi
  sleep 5
done

if [ "$healthy" -ne 1 ]; then
  echo "Health check failed. Rolling back." >&2
  set_digests "$prev_api" "$prev_web"
  compose up -d --no-deps api worker web
  exit 1
fi
echo "Deploy healthy."
