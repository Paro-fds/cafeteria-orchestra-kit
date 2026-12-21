#!/usr/bin/env bash
set -Eeuo pipefail

: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${POSTGRES_DB:?POSTGRES_DB is required}"
: "${POSTGRES_TEST_DB:?POSTGRES_TEST_DB is required}"

if [[ ! "${POSTGRES_TEST_DB}" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; then
  echo "POSTGRES_TEST_DB must be a valid PostgreSQL database name" >&2
  exit 1
fi

if [[ "${POSTGRES_TEST_DB}" == "${POSTGRES_DB}" ]]; then
  echo "POSTGRES_TEST_DB must differ from POSTGRES_DB" >&2
  exit 1
fi

createdb \
  --username="${POSTGRES_USER}" \
  --maintenance-db="${POSTGRES_DB}" \
  --owner="${POSTGRES_USER}" \
  "${POSTGRES_TEST_DB}"
