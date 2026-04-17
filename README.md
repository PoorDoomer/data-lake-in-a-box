# data-lake-in-a-box

> `docker-compose up` and you have a complete data lakehouse: **NiFi + MinIO + Postgres + Superset + Dagster**.

## Architecture

```
                    ┌──────────────┐
                    │  Apache NiFi │ :8443
                    │  (Ingestion) │
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │    MinIO     │ :9000/:9001
                    │ (Object Store)│
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │   Dagster    │ :3000
                    │(Orchestration)│
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │  PostgreSQL  │ :5432
                    │ (Warehouse)  │
                    └──────┬───────┘
                           │
                    ┌──────▼───────┐
                    │   Superset   │ :8088
                    │(Visualization)│
                    └──────────────┘
```

## Quick Start

```bash
# Install the management CLI
pip install -e ".[dev]"
cp .env.example .env

# Start everything
datalake up

# Check service health
datalake status

# View logs
datalake logs dagster --tail 100

# Open a service UI in the browser
datalake open superset

# Stop everything
datalake down

# Nuclear reset (deletes all data)
datalake reset --yes
```

## Services

| Service | Port | UI URL | Credentials |
|---|---|---|---|
| **PostgreSQL** | 5432 | — | datalake / datalake_secret |
| **MinIO** | 9000, 9001 | http://localhost:9001 | minioadmin / minioadmin123 |
| **Apache NiFi** | 8443 | https://localhost:8443/nifi | admin / admin123456789 |
| **Superset** | 8088 | http://localhost:8088 | admin / admin |
| **Dagster** | 3000 | http://localhost:3000 | — |

## Data Flow

1. **NiFi** ingests data from external sources into **MinIO** (S3-compatible object store)
2. **Dagster** orchestrates ETL jobs that read from MinIO and transform data
3. Transformed data lands in **PostgreSQL** (schemas: `raw` → `staging` → `curated` → `analytics`)
4. **Superset** connects to PostgreSQL for dashboards and visualization

## CLI Commands

| Command | Description |
|---|---|
| `datalake up` | Start all services |
| `datalake down` | Stop all services |
| `datalake status` | Health check all services |
| `datalake logs <service>` | View service logs |
| `datalake open <service>` | Open service UI in browser |
| `datalake reset` | Stop and wipe all data |

## Development

```bash
python -m venv venv
venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## License

MIT
