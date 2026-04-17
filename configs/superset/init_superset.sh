#!/bin/bash
# Initialize Superset with admin user and database connection

superset db upgrade

superset fab create-admin \
  --username "${SUPERSET_ADMIN_USER:-admin}" \
  --firstname Admin \
  --lastname User \
  --email admin@datalake.local \
  --password "${SUPERSET_ADMIN_PASSWORD:-admin}" || true

superset init

echo "Superset initialized successfully."
