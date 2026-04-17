"""Tests for health check logic."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import httpx
import pytest

from data_lake.health import (
    HealthStatus,
    check_http_health,
    check_service,
    check_tcp_health,
)


class TestHealthStatus:
    """Test HealthStatus dataclass."""

    def test_defaults(self):
        status = HealthStatus(service_name="test", display_name="Test", status="healthy")
        assert status.details == ""
        assert status.response_ms == 0.0


class TestCheckHttpHealth:
    """Test HTTP health checks."""

    @patch("data_lake.health.httpx.get")
    def test_healthy_response(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.elapsed.total_seconds.return_value = 0.05
        mock_get.return_value = mock_response

        result = check_http_health("http://localhost:8080/health")
        assert result.status == "healthy"
        assert result.response_ms == pytest.approx(50.0)

    @patch("data_lake.health.httpx.get")
    def test_server_error(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.elapsed.total_seconds.return_value = 0.1
        mock_get.return_value = mock_response

        result = check_http_health("http://localhost:8080/health")
        assert result.status == "unhealthy"

    @patch("data_lake.health.httpx.get")
    def test_connection_refused(self, mock_get):
        mock_get.side_effect = httpx.ConnectError("Connection refused")
        result = check_http_health("http://localhost:8080/health")
        assert result.status == "unhealthy"
        assert "Connection refused" in result.details

    @patch("data_lake.health.httpx.get")
    def test_timeout(self, mock_get):
        mock_get.side_effect = httpx.TimeoutException("Timeout")
        result = check_http_health("http://localhost:8080/health")
        assert result.status == "unhealthy"
        assert "Timeout" in result.details

    @patch("data_lake.health.httpx.get")
    def test_4xx_is_still_healthy(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.elapsed.total_seconds.return_value = 0.01
        mock_get.return_value = mock_response

        result = check_http_health("http://localhost:8080/health")
        assert result.status == "healthy"


class TestCheckTcpHealth:
    """Test TCP health checks."""

    @patch("data_lake.health.socket.create_connection")
    def test_port_open(self, mock_conn):
        mock_sock = MagicMock()
        mock_conn.return_value = mock_sock
        result = check_tcp_health("localhost", 5432)
        assert result.status == "healthy"
        mock_sock.close.assert_called_once()

    @patch("data_lake.health.socket.create_connection")
    def test_port_closed(self, mock_conn):
        mock_conn.side_effect = ConnectionRefusedError()
        result = check_tcp_health("localhost", 5432)
        assert result.status == "unhealthy"


class TestCheckService:
    """Test service-level health checks."""

    def test_unknown_service(self):
        result = check_service("nonexistent")
        assert result.status == "unknown"
        assert "not configured" in result.details

    @patch("data_lake.health.check_http_health")
    def test_service_with_http_check(self, mock_http):
        mock_http.return_value = HealthStatus(
            service_name="", display_name="", status="healthy", details="HTTP 200"
        )
        result = check_service("minio")
        assert result.service_name == "minio"
        assert result.display_name == "MinIO"

    @patch("data_lake.health.check_tcp_health")
    def test_service_with_tcp_check(self, mock_tcp):
        mock_tcp.return_value = HealthStatus(
            service_name="", display_name="", status="healthy", details="TCP:5432 open"
        )
        result = check_service("postgres")
        assert result.service_name == "postgres"
