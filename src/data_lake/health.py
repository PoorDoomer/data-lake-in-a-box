"""Health check logic for data lake services."""

from __future__ import annotations

import socket
from dataclasses import dataclass
from typing import Literal

import httpx

from data_lake.config import SERVICES, ServiceConfig


@dataclass
class HealthStatus:
    """Health status for a single service."""

    service_name: str
    display_name: str
    status: Literal["healthy", "unhealthy", "unknown"]
    details: str = ""
    response_ms: float = 0.0


def check_http_health(url: str, timeout: float = 5.0, verify_ssl: bool = False) -> HealthStatus:
    """Check health via HTTP/HTTPS GET request."""
    try:
        response = httpx.get(url, timeout=timeout, verify=verify_ssl, follow_redirects=True)
        status = "healthy" if response.status_code < 500 else "unhealthy"
        return HealthStatus(
            service_name="",
            display_name="",
            status=status,
            details=f"HTTP {response.status_code}",
            response_ms=response.elapsed.total_seconds() * 1000,
        )
    except httpx.ConnectError:
        return HealthStatus(
            service_name="", display_name="", status="unhealthy", details="Connection refused"
        )
    except httpx.TimeoutException:
        return HealthStatus(
            service_name="", display_name="", status="unhealthy", details="Timeout"
        )
    except Exception as e:
        return HealthStatus(
            service_name="", display_name="", status="unknown", details=str(e)[:100]
        )


def check_tcp_health(host: str, port: int, timeout: float = 3.0) -> HealthStatus:
    """Check health via TCP socket connection."""
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.close()
        return HealthStatus(
            service_name="", display_name="", status="healthy", details=f"TCP:{port} open"
        )
    except (ConnectionRefusedError, OSError):
        return HealthStatus(
            service_name="", display_name="", status="unhealthy", details=f"TCP:{port} closed"
        )
    except socket.timeout:
        return HealthStatus(
            service_name="", display_name="", status="unhealthy", details=f"TCP:{port} timeout"
        )


def check_service(service_key: str) -> HealthStatus:
    """Check health of a specific data lake service."""
    config = SERVICES.get(service_key)
    if not config:
        return HealthStatus(
            service_name=service_key,
            display_name=service_key,
            status="unknown",
            details="Service not configured",
        )

    if config.health_url:
        result = check_http_health(config.health_url)
    elif config.protocol == "tcp" and config.port > 0:
        result = check_tcp_health("localhost", config.port)
    else:
        return HealthStatus(
            service_name=service_key,
            display_name=config.name,
            status="unknown",
            details="No health check available",
        )

    result.service_name = service_key
    result.display_name = config.name
    return result


def check_all_services() -> list[HealthStatus]:
    """Check health of all configured services."""
    return [check_service(key) for key in SERVICES]
