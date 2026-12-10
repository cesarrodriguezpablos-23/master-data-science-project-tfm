"""Tests for centralized SmartRecruit workspace resolution."""

import pytest

from src import paths


def test_default_workspace(monkeypatch):

    monkeypatch.delenv(paths.WORKSPACE_ENV, raising=False)

    assert paths.resolve_workspace() == paths.PACKAGE_ROOT


def test_bundled_assets():

    assert (paths.resolve_assets() / "styles.css").is_file()


def test_external_workspace(monkeypatch, tmp_path):

    monkeypatch.setenv(
        paths.WORKSPACE_ENV,
        str(tmp_path),
    )

    assert paths.resolve_workspace() == tmp_path.resolve()


def test_missing_workspace(monkeypatch, tmp_path):

    monkeypatch.setenv(
        paths.WORKSPACE_ENV,
        str(tmp_path / "missing"),
    )

    with pytest.raises(FileNotFoundError):
        paths.resolve_workspace()


def test_relative_workspace(monkeypatch):

    monkeypatch.setenv(
        paths.WORKSPACE_ENV,
        "relative/path",
    )

    with pytest.raises(ValueError, match="absolute"):
        paths.resolve_workspace()


@pytest.mark.parametrize("value", ["", " ", "   "])
def test_empty_workspace(monkeypatch, value):

    monkeypatch.setenv(paths.WORKSPACE_ENV, value)

    with pytest.raises(ValueError, match="empty"):
        paths.resolve_workspace()


@pytest.mark.parametrize(
    "folder",
    ["site-packages", "dist-packages"],
)
def test_package_directory_rejected(
    monkeypatch,
    tmp_path,
    folder,
):

    workspace = tmp_path / folder / "workspace"
    workspace.mkdir(parents=True)

    monkeypatch.setenv(
        paths.WORKSPACE_ENV,
        str(workspace),
    )

    with pytest.raises(ValueError, match="site-packages"):
        paths.resolve_workspace()


def test_installed_package_requires_workspace(
    monkeypatch,
    tmp_path,
):

    monkeypatch.delenv(paths.WORKSPACE_ENV, raising=False)

    package_root = tmp_path / "site-packages"

    for folder in ["src", "app", "reports"]:
        (package_root / folder).mkdir(parents=True)

    monkeypatch.setattr(
        paths,
        "PACKAGE_ROOT",
        package_root,
    )

    with pytest.raises(RuntimeError, match="SMARTRECRUIT_HOME"):
        paths.resolve_workspace()


def test_missing_project_structure(monkeypatch, tmp_path):

    monkeypatch.delenv(paths.WORKSPACE_ENV, raising=False)

    monkeypatch.setattr(
        paths,
        "PACKAGE_ROOT",
        tmp_path,
    )

    with pytest.raises(RuntimeError, match="SMARTRECRUIT_HOME"):
        paths.resolve_workspace()
