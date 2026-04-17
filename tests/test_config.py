"""Tests for service configuration."""

from __future__ import annotations

import pytest

from data_lake.config import SERVICES, ServiceConfig, get_compose_file


class TestServiceConfig:
    """Test service configuration."""

    def test_all_services_defined(self):
        expected = {"postgres", "minio", "nifi", "superset", "dagster", "dagster-daemon"}
        assert set(SERVICES.keys()) == expected

    def test_postgres_config(self):
        pg = SERVICES["postgres"]
        assert pg.port == 5432
        assert pg.protocol == "tcp"
        assert pg.container_name == "datalake-postgres"

    def test_minio_config(self):
        minio = SERVICES["minio"]
        assert minio.port == 9000
        assert "9001" in minio.ui_url

    def test_nifi_config(self):
        nifi = SERVICES["nifi"]
        assert nifi.port == 8443
        assert nifi.protocol == "https"

    def test_superset_config(self):
        superset = SERVICES["superset"]
        assert superset.port == 8088
        assert "8088" in superset.ui_url

    def test_dagster_config(self):
        dagster = SERVICES["dagster"]
        assert dagster.port == 3000

    def test_each_service_has_name(self):
        for key, config in SERVICES.items():
            assert config.name, f"Service {key} missing display name"

    def test_each_service_has_container_name(self):
        for key, config in SERVICES.items():
            assert config.container_name, f"Service {key} missing container name"


class TestGetComposeFile:
    """Test compose file path resolution."""

    def test_returns_path(self):
        path = get_compose_file()
        assert path.name == "docker-compose.yml"
