#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${ENV_FILE:-${ROOT_DIR}/.env}"

if [[ ! -f "${ENV_FILE}" ]]; then
  echo "Environment file not found: ${ENV_FILE}" >&2
  exit 1
fi

set -a
# shellcheck disable=SC1090
source "${ENV_FILE}"
set +a

: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${ODOO_DB_NAME:?ODOO_DB_NAME is required}"

BACKUP_DIR="${BACKUP_DIR:-${ROOT_DIR}/backups}"
case "${BACKUP_DIR}" in
  /*) ;;
  *) BACKUP_DIR="${ROOT_DIR}/${BACKUP_DIR#./}" ;;
esac

timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "${BACKUP_DIR}"
database_file="${BACKUP_DIR}/${ODOO_DB_NAME}_${timestamp}.dump"
filestore_file="${BACKUP_DIR}/${ODOO_DB_NAME}_${timestamp}_filestore.tar.gz"

cd "${ROOT_DIR}"
docker compose exec -T db pg_dump \
  --username="${POSTGRES_USER}" \
  --format=custom \
  --no-owner \
  --file=- \
  "${ODOO_DB_NAME}" >"${database_file}"

if docker compose exec -T odoo test -d "/var/lib/odoo/filestore/${ODOO_DB_NAME}"; then
  docker compose exec -T odoo tar \
    -C /var/lib/odoo/filestore \
    -czf - \
    "${ODOO_DB_NAME}" >"${filestore_file}"
else
  echo "Filestore not found; database backup is still valid." >&2
  filestore_file="not created"
fi

echo "Database backup: ${database_file}"
echo "Filestore backup: ${filestore_file}"

