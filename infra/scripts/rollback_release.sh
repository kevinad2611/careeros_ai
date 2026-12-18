#!/usr/bin/env bash
# CareerOS AI — Application Rollback Script (P11.2.6)
# IMPORTANT: Rolls back APPLICATION CONTAINERS ONLY (by immutable tag/digest).
# NEVER automatically downgrades PostgreSQL because destructive Alembic downgrades
# can drop tables/columns and cause irreversible data loss.
# For database recovery, execute the separate approved Database Recovery Runbook (restore_db.sh).
set -euo pipefail

TARGET_IMAGE_TAG="${1:?Usage: rollback_release.sh <previous_image_tag_or_sha>}"

if [[ "${2:-}" == "--downgrade-db" ]]; then
  echo "[BLOCKED] Automatic DB downgrade during application rollback is FORBIDDEN by Phase 11 policy."
  echo "          Use infra/scripts/restore_db.sh with an approved encrypted backup after DR review."
  exit 1
fi

export IMAGE_TAG="${TARGET_IMAGE_TAG}"

echo "[INFO] Rolling back application containers ONLY to verified image tag: ${IMAGE_TAG}"
docker compose -f infra/docker-compose.prod.yml pull backend frontend celery_worker
docker compose -f infra/docker-compose.prod.yml up -d --no-deps backend celery_worker frontend

sleep 5
curl -fsS http://127.0.0.1/api/v1/health > /dev/null
echo "${IMAGE_TAG}" > .current_image_tag
echo "[OK] Application-only rollback completed successfully to ${IMAGE_TAG}"
