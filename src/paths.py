"""Centralized workspace resolution for SmartRecruit AI."""

import os
from pathlib import Path


WORKSPACE_ENV = "SMARTRECRUIT_HOME"

PACKAGE_ROOT = Path(__file__).resolve().parents[1]


def resolve_workspace() -> Path:
    """Resolve the academic project workspace."""

    configured = os.getenv(WORKSPACE_ENV)

    if configured is not None:

        if not configured.strip():
            raise ValueError(
                "SMARTRECRUIT_HOME cannot be empty."
            )

        workspace = Path(configured).expanduser()

        if not workspace.is_absolute():
            raise ValueError(
                "SMARTRECRUIT_HOME must be an absolute path."
            )

        workspace = workspace.resolve()

        if not workspace.is_dir():
            raise FileNotFoundError(
                f"Workspace does not exist: {workspace}"
            )

        if any(
            part.lower() in {"site-packages", "dist-packages"}
            for part in workspace.parts
        ):
            raise ValueError(
                "Workspace cannot be inside site-packages."
            )

        return workspace

    if (
        (PACKAGE_ROOT / "src").is_dir()
        and (PACKAGE_ROOT / "app").is_dir()
        and (PACKAGE_ROOT / "reports").is_dir()
        and not any(
            part.lower() in {"site-packages", "dist-packages"}
            for part in PACKAGE_ROOT.parts
        )
    ):
        return PACKAGE_ROOT

    raise RuntimeError(
        "SmartRecruit workspace not found. "
        "Configure SMARTRECRUIT_HOME with an absolute path."
    )


def resolve_assets() -> Path:
    """Resolve bundled application assets."""

    return PACKAGE_ROOT / "app" / "assets"
