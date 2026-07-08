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

: "${ODOO_DB_NAME:?ODOO_DB_NAME is required}"
MODULES="${MODULES:-ua_core_base,ua_documents,ua_inventory}"

if [[ ! "${MODULES}" =~ ^[a-z0-9_,]+$ ]]; then
  echo "MODULES contains unsupported characters." >&2
  exit 1
fi

cd "${ROOT_DIR}"
docker compose run --rm --no-deps odoo \
  odoo \
  --database="${ODOO_DB_NAME}" \
  --update="${MODULES}" \
  --stop-after-init \
  --no-http

echo "Updated ${MODULES} in ${ODOO_DB_NAME}."

