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
: "${RESTORE_CONFIRM:?Set RESTORE_CONFIRM=YES to allow destructive restore}"
: "${DATABASE_BACKUP:=${1:-}}"

if [[ "${RESTORE_CONFIRM}" != "YES" ]]; then
  echo "Restore refused. Set RESTORE_CONFIRM=YES explicitly." >&2
  exit 1
fi
if [[ -z "${DATABASE_BACKUP}" || ! -f "${DATABASE_BACKUP}" ]]; then
  echo "DATABASE_BACKUP must point to an existing .dump file." >&2
  exit 1
fi
if [[ -n "${FILESTORE_BACKUP:-}" && ! -f "${FILESTORE_BACKUP}" ]]; then
  echo "FILESTORE_BACKUP does not exist: ${FILESTORE_BACKUP}" >&2
  exit 1
fi

cd "${ROOT_DIR}"
docker compose stop odoo
cleanup() {
  docker compose start odoo >/dev/null
}
trap cleanup EXIT

docker compose exec -T db dropdb \
  --username="${POSTGRES_USER}" \
  --if-exists \
  "${ODOO_DB_NAME}"
docker compose exec -T db createdb \
  --username="${POSTGRES_USER}" \
  --owner="${POSTGRES_USER}" \
  "${ODOO_DB_NAME}"
docker compose exec -T db pg_restore \
  --username="${POSTGRES_USER}" \
  --dbname="${ODOO_DB_NAME}" \
  --no-owner \
  --clean \
  --if-exists <"${DATABASE_BACKUP}"

if [[ -n "${FILESTORE_BACKUP:-}" ]]; then
  docker compose run --rm --no-deps -T odoo sh -c \
    "rm -rf '/var/lib/odoo/filestore/${ODOO_DB_NAME}' && tar -C /var/lib/odoo/filestore -xzf -" \
    <"${FILESTORE_BACKUP}"
fi

echo "Restore completed for database ${ODOO_DB_NAME}."

