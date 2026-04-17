"""CLI interface for Data Lake in a Box."""

from __future__ import annotations

import subprocess
import webbrowser
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from data_lake.config import SERVICES, get_compose_file

app = typer.Typer(
    name="datalake",
    help="Data Lake in a Box — manage your complete data lakehouse.",
    rich_markup_mode="rich",
    no_args_is_help=True,
)
console = Console()


def _run_compose(args: list[str], compose_file: Path | None = None) -> subprocess.CompletedProcess:
    """Run a docker compose command."""
    cf = compose_file or get_compose_file()
    cmd = ["docker", "compose", "-f", str(cf)] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=300)


@app.command()
def up(
    detach: bool = typer.Option(True, "--detach/--foreground", "-d", help="Run in background"),
    compose_file: Optional[Path] = typer.Option(None, "--file", "-f", help="Compose file path"),
) -> None:
    """Start all data lake services."""
    console.print("[bold green]Starting data lake services...[/]")

    args = ["up"]
    if detach:
        args.append("-d")

    result = _run_compose(args, compose_file)

    if result.returncode == 0:
        console.print(
            Panel(
                "[bold green]All services starting![/]\n\n"
                "[cyan]MinIO Console:[/]    http://localhost:9001\n"
                "[cyan]NiFi:[/]             https://localhost:8443/nifi\n"
                "[cyan]Superset:[/]         http://localhost:8088\n"
                "[cyan]Dagster:[/]          http://localhost:3000\n"
                "[cyan]PostgreSQL:[/]       localhost:5432",
                title="[bold]Data Lake in a Box[/]",
                border_style="green",
            )
        )
    else:
        console.print(f"[bold red]Failed to start:[/]\n{result.stderr}")
        raise typer.Exit(code=1)


@app.command()
def down(
    volumes: bool = typer.Option(False, "--volumes", "-v", help="Remove volumes too"),
    compose_file: Optional[Path] = typer.Option(None, "--file", "-f"),
) -> None:
    """Stop all data lake services."""
    console.print("[bold yellow]Stopping data lake services...[/]")

    args = ["down"]
    if volumes:
        args.append("-v")

    result = _run_compose(args, compose_file)

    if result.returncode == 0:
        console.print("[bold green]All services stopped.[/]")
    else:
        console.print(f"[bold red]Error:[/]\n{result.stderr}")


@app.command()
def status(
    compose_file: Optional[Path] = typer.Option(None, "--file", "-f"),
) -> None:
    """Show status of all data lake services with health checks."""
    from data_lake.health import check_all_services

    table = Table(title="Data Lake Service Status", border_style="cyan")
    table.add_column("Service", style="bold")
    table.add_column("Status", justify="center")
    table.add_column("Port", justify="right")
    table.add_column("Details")
    table.add_column("Response", justify="right")

    health_results = check_all_services()

    for result in health_results:
        config = SERVICES.get(result.service_name)
        port = str(config.port) if config and config.port > 0 else "—"

        if result.status == "healthy":
            status_icon = "[bold green]HEALTHY[/]"
        elif result.status == "unhealthy":
            status_icon = "[bold red]DOWN[/]"
        else:
            status_icon = "[yellow]UNKNOWN[/]"

        response = f"{result.response_ms:.0f}ms" if result.response_ms > 0 else "—"

        table.add_row(result.display_name, status_icon, port, result.details, response)

    console.print(table)


@app.command()
def logs(
    service: str = typer.Argument(..., help="Service name (postgres, minio, nifi, superset, dagster)"),
    follow: bool = typer.Option(False, "--follow", "-f", help="Follow log output"),
    tail: int = typer.Option(50, "--tail", "-n", help="Number of lines to show"),
    compose_file: Optional[Path] = typer.Option(None, "--file"),
) -> None:
    """View logs for a specific service."""
    config = SERVICES.get(service)
    if not config:
        console.print(f"[bold red]Unknown service:[/] {service}")
        console.print(f"[dim]Available: {', '.join(SERVICES.keys())}[/]")
        raise typer.Exit(code=1)

    args = ["logs", "--tail", str(tail)]
    if follow:
        args.append("-f")
    args.append(config.container_name.replace("datalake-", ""))

    cf = compose_file or get_compose_file()
    cmd = ["docker", "compose", "-f", str(cf)] + args

    if follow:
        subprocess.run(cmd, timeout=None)
    else:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        console.print(result.stdout or result.stderr or "[dim]No logs available[/]")


@app.command()
def reset(
    compose_file: Optional[Path] = typer.Option(None, "--file", "-f"),
    confirm: bool = typer.Option(False, "--yes", "-y", help="Skip confirmation"),
) -> None:
    """Stop services and wipe all data volumes."""
    if not confirm:
        typer.confirm("This will DELETE all data. Continue?", abort=True)

    console.print("[bold red]Resetting data lake...[/]")
    result = _run_compose(["down", "-v"], compose_file)

    if result.returncode == 0:
        console.print("[bold green]Data lake reset complete. Run `datalake up` to start fresh.[/]")
    else:
        console.print(f"[bold red]Error:[/]\n{result.stderr}")


@app.command(name="open")
def open_ui(
    service: str = typer.Argument(..., help="Service to open in browser"),
) -> None:
    """Open a service's web UI in the browser."""
    config = SERVICES.get(service)
    if not config or not config.ui_url:
        console.print(f"[bold red]No web UI for:[/] {service}")
        console.print(f"[dim]Services with UIs: {', '.join(k for k, v in SERVICES.items() if v.ui_url)}[/]")
        raise typer.Exit(code=1)

    console.print(f"[bold green]Opening {config.name}:[/] {config.ui_url}")
    webbrowser.open(config.ui_url)


if __name__ == "__main__":
    app()
