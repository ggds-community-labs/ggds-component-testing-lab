#!/usr/bin/env bash
set -euo pipefail
export GGDS_PREVIEW_LOCAL=1
export GGDS_PREVIEW_CODE=$(python -c 'import secrets; print(secrets.token_urlsafe(32))')
export GGDS_PREVIEW_SIGNING=$(python -c 'import secrets; print(secrets.token_urlsafe(32))')
export GGDS_REVIEWER_PASSWORD=$(python -c 'import secrets; print(secrets.token_urlsafe(32))')
export APP_RATE_SECRET=$(python -c 'import secrets; print(secrets.token_urlsafe(32))')
export PREVIEW_URL=http://127.0.0.1:8000
python -m uvicorn preview_hub.app:app --host 127.0.0.1 --port 8000 --no-access-log --no-proxy-headers &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in {1..30}; do
  if curl -fsS "$PREVIEW_URL/access/" >/dev/null 2>&1; then break; fi
  sleep 1
done
python preview_hub/check.py
(cd preview_hub/vendor/skill && node scripts/check-skill.mjs)
