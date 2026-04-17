"""Tests for docker-compose.yml validation."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml


@pytest.fixture
def compose_data():
    """Load and parse docker-compose.yml."""
    compose_path = Path(__file__).parent.parent / "docker-compose.yml"
    assert compose_path.exists(), "docker-compose.yml not found"
    with open(compose_path) as f:
        return yaml.safe_load(f)


class TestComposeFile:
    """Validate the docker-compose.yml structure."""

    def test_has_services(self, compose_data):
        assert "services" in compose_data
        assert len(compose_data["services"]) >= 6

    def test_has_required_services(self, compose_data):
        services = compose_data["services"]
        required = ["postgres", "minio", "nifi", "superset", "dagster-webserver", "dagster-daemon"]
        for svc in required:
            assert svc in services, f"Missing service: {svc}"

    def test_postgres_has_healthcheck(self, compose_data):
        pg = compose_data["services"]["postgres"]
        assert "healthcheck" in pg

    def test_minio_has_healthcheck(self, compose_data):
        minio = compose_data["services"]["minio"]
        assert "healthcheck" in minio

    def test_postgres_port_exposed(self, compose_data):
        pg = compose_data["services"]["postgres"]
        ports = pg.get("ports", [])
        assert any("5432" in str(p) for p in ports)

    def test_minio_ports_exposed(self, compose_data):
        minio = compose_data["services"]["minio"]
        ports = [str(p) for p in minio.get("ports", [])]
        assert any("9000" in p for p in ports)
        assert any("9001" in p for p in ports)

    def test_has_volumes(self, compose_data):
        assert "volumes" in compose_data
        volumes = compose_data["volumes"]
        assert "postgres_data" in volumes
        assert "minio_data" in volumes

    def test_dagster_depends_on_postgres(self, compose_data):
        dagster = compose_data["services"]["dagster-webserver"]
        deps = dagster.get("depends_on", {})
        assert "postgres" in deps

    def test_superset_depends_on_postgres(self, compose_data):
        superset = compose_data["services"]["superset"]
        deps = superset.get("depends_on", {})
        assert "postgres" in deps

    def test_all_services_have_restart_policy(self, compose_data):
        for name, svc in compose_data["services"].items():
            assert "restart" in svc, f"Service {name} missing restart policy"
