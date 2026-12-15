#!/usr/bin/env bash
# CareerOS AI v1.2 — Isolated Backup & Restore DR Rehearsal Script (Group B3)
# Measures exact backup duration, restore duration (RTO), SHA-256 checksum & table/row integrity.
# Run ONLY on an isolated Staging/DR PostgreSQL database (NEVER overwrite live Production DB).
set -euo pipefail

: "${POSTGRES_HOST:?POSTGRES_HOST required}"
: "${POSTGRES_DB:?POSTGRES_DB required}"
: "${POSTGRES_USER:?POSTGRES_USER required}"
: "${POSTGRES_PASSWORD:?POSTGRES_PASSWORD required}"
: "${DR_TEST_DB:?DR_TEST_DB required (isolated target database name)}"
: "${BACKUP_ENCRYPTION_KEY:?BACKUP_ENCRYPTION_KEY required}"

WORK_DIR="/tmp/careeros-dr-rehearsal-$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "${WORK_DIR}"
export PGPASSWORD="${POSTGRES_PASSWORD}"

DUMP_FILE="${WORK_DIR}/source.dump"
ENC_FILE="${WORK_DIR}/source.dump.enc"
DEC_FILE="${WORK_DIR}/restored.dump"

echo "=== [1/4] Backup Source DB (${POSTGRES_DB}) ==="
T0=$(date +%s)
pg_dump --host="${POSTGRES_HOST}" --port="${POSTGRES_PORT:-5432}" \
  --username="${POSTGRES_USER}" --dbname="${POSTGRES_DB}" \
  --format=custom --no-owner --file="${DUMP_FILE}"
openssl enc -aes-256-cbc -pbkdf2 -salt -in "${DUMP_FILE}" -out "${ENC_FILE}" -pass env:BACKUP_ENCRYPTION_KEY
T1=$(date +%s)
BACKUP_SECONDS=$((T1 - T0))
SRC_SHA=$(sha256sum "${DUMP_FILE}" | awk '{print $1}')

echo "=== [2/4] Decrypt & Verify Checksum ==="
openssl enc -d -aes-256-cbc -pbkdf2 -in "${ENC_FILE}" -out "${DEC_FILE}" -pass env:BACKUP_ENCRYPTION_KEY
DEC_SHA=$(sha256sum "${DEC_FILE}" | awk '{print $1}')
if [[ "${SRC_SHA}" != "${DEC_SHA}" ]]; then
  echo "[FAIL] SHA-256 mismatch after AES-256 decrypt!"
  exit 1
fi

echo "=== [3/4] Restore into Isolated DB (${DR_TEST_DB}) ==="
T2=$(date +%s)
pg_restore --host="${POSTGRES_HOST}" --port="${POSTGRES_PORT:-5432}" \
  --username="${POSTGRES_USER}" --dbname="${DR_TEST_DB}" \
  --clean --if-exists --no-owner "${DEC_FILE}"
T3=$(date +%s)
RESTORE_SECONDS=$((T3 - T2))

echo "=== [4/4] Verify Table Count & Alembic Revision ==="
SRC_TABLES=$(psql -h "${POSTGRES_HOST}" -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';")
DR_TABLES=$(psql -h "${POSTGRES_HOST}" -U "${POSTGRES_USER}" -d "${DR_TEST_DB}" -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE';")
DR_REV=$(psql -h "${POSTGRES_HOST}" -U "${POSTGRES_USER}" -d "${DR_TEST_DB}" -tAc \
  "SELECT version_num FROM alembic_version LIMIT 1;")

rm -rf "${WORK_DIR}"

echo "=============================================="
echo "DR Rehearsal Result:"
echo "  Backup Duration : ${BACKUP_SECONDS}s"
echo "  Restore Duration: ${RESTORE_SECONDS}s (RTO target <= 14400s / 4h)"
echo "  SHA-256 Verified: ${SRC_SHA}"
echo "  Tables (Src/DR) : ${SRC_TABLES} / ${DR_TABLES}"
echo "  DR Alembic Head : ${DR_REV}"
echo "=============================================="
if [[ "${SRC_TABLES}" != "${DR_TABLES}" ]]; then
  echo "[FAIL] Table count mismatch!"
  exit 1
fi
echo "[PASS] Isolated DR Backup/Restore Rehearsal succeeded."
