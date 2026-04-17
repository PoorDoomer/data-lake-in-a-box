"""Service configuration and defaults for the data lake."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ServiceConfig:
    """Configuration for a single service."""

    name: str
    container_name: str
    port: int
    health_url: str
    ui_url: str = ""
    protocol: str = "http"


SERVICES: dict[str, ServiceConfig] = {
    "postgres": ServiceConfig(
        name="PostgreSQL",
        container_name="datalake-postgres",
        port=5432,
        health_url="",
        protocol="tcp",
    ),
    "minio": ServiceConfig(
        name="MinIO",
        container_name="datalake-minio",
        port=9000,
        health_url="http://localhost:9000/minio/health/live",
        ui_url="http://localhost:9001",
    ),
    "nifi": ServiceConfig(
        name="Apache NiFi",
        container_name="datalake-nifi",
        port=8443,
        health_url="https://localhost:8443/nifi/",
        ui_url="https://localhost:8443/nifi/",
        protocol="https",
    ),
    "superset": ServiceConfig(
        name="Apache Superset",
        container_name="datalake-superset",
        port=8088,
        health_url="http://localhost:8088/health",
        ui_url="http://localhost:8088",
    ),
    "dagster": ServiceConfig(
        name="Dagster Webserver",
        container_name="datalake-dagster-webserver",
        port=3000,
        health_url="http://localhost:3000/server_info",
        ui_url="http://localhost:3000",
    ),
    "dagster-daemon": ServiceConfig(
        name="Dagster Daemon",
        container_name="datalake-dagster-daemon",
        port=0,
        health_url="",
    ),
}


def get_compose_file() -> Path:
    """Get the path to docker-compose.yml relative to the package."""
    return Path(__file__).parent.parent.parent / "docker-compose.yml"
