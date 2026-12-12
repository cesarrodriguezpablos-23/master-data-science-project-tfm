"""Console entry points for SmartRecruit AI."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from src.paths import (
    PACKAGE_ROOT,
    WORKSPACE_ENV,
    resolve_workspace,
)


def _workspace():
    """Resolve the workspace or terminate with a clear error."""

    try:
        return resolve_workspace()
    except (ValueError, RuntimeError, OSError) as error:
        print(f"SmartRecruit: {error}", file=sys.stderr)
        raise SystemExit(2) from error


def _environment(workspace):
    """Prepare the environment for a child process."""

    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(PACKAGE_ROOT)
    environment["PYTHONSAFEPATH"] = "1"
    environment[WORKSPACE_ENV] = str(workspace)

    return environment


def _run_module(module, description):
    """Execute a SmartRecruit module in its workspace."""

    arguments = sys.argv[1:]

    if "-h" in arguments or "--help" in arguments:

        parser = argparse.ArgumentParser(
            prog=sys.argv[0],
            description=description,
            epilog=(
                "Configure SMARTRECRUIT_HOME with an absolute "
                "workspace path before executing this command. "
                "Use --module-help to display module-specific options."
            ),
        )

        parser.print_help()

        return 0

    workspace = _workspace()

    if arguments == ["--module-help"]:
        arguments = ["--help"]

    return subprocess.call(
        [sys.executable, "-P", "-m", module, *arguments],
        cwd=workspace,
        env=_environment(workspace),
    )


def dashboard():
    """Launch the Streamlit dashboard."""

    parser = argparse.ArgumentParser(
        description="Launch the SmartRecruit AI academic dashboard."
    )

    parser.add_argument(
        "--port",
        type=int,
        default=8510,
        help="Streamlit server port (default: 8510).",
    )

    parser.add_argument(
        "--address",
        default="127.0.0.1",
        help="Server address (default: 127.0.0.1).",
    )

    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run without opening a browser.",
    )

    parser.add_argument(
        "--public",
        action="store_true",
        help="Launch the standalone public research dashboard.",
    )

    arguments = parser.parse_args()

    if not 1 <= arguments.port <= 65535:
        parser.error("Port must be between 1 and 65535.")

    if arguments.public:
        workspace = (
            Path.home() / ".smartrecruit" / "public"
        ).resolve()

        if any(
            part.lower() in {"site-packages", "dist-packages"}
            for part in workspace.parts
        ):
            parser.error("Invalid public workspace.")

        try:
            workspace.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            parser.error(f"Cannot create public workspace: {error}")

        dashboard_path = (
            PACKAGE_ROOT / "app" / "public_dashboard.py"
        )
    else:
        workspace = _workspace()
        dashboard_path = PACKAGE_ROOT / "app" / "dashboard.py"

    if not dashboard_path.is_file():
        parser.error("Bundled dashboard not found.")

    try:
        return subprocess.call(
            [
                sys.executable,
                "-P",
                "-m",
                "streamlit",
                "run",
                str(dashboard_path),
                f"--server.port={arguments.port}",
                f"--server.address={arguments.address}",
                f"--server.headless={str(arguments.headless).lower()}",
            ],
            cwd=workspace,
            env=_environment(workspace),
        )
    except KeyboardInterrupt:
        return 130



def monitor():
    """Run operational monitoring."""

    return _run_module(
        "src.monitoring.pipeline",
        "Run SmartRecruit operational monitoring.",
    )


def pipeline():
    """Run the governed MLOps pipeline."""

    return _run_module(
        "src.orchestration.pipeline",
        "Run the governed SmartRecruit MLOps pipeline.",
    )


def drift():
    """Run historical data drift analysis."""

    return _run_module(
        "src.monitoring.historical_drift",
        "Run SmartRecruit historical drift analysis.",
    )


def registry():
    """Run academic model registration."""

    return _run_module(
        "src.model_registry",
        "Manage academic model registration. No production promotion.",
    )
