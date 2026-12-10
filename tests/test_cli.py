"""Automated tests for SmartRecruit console entry points."""

import sys

import pytest

from src import cli


COMMANDS = [
    (cli.monitor, "src.monitoring.pipeline"),
    (cli.pipeline, "src.orchestration.pipeline"),
    (cli.drift, "src.monitoring.historical_drift"),
    (cli.registry, "src.model_registry"),
]


@pytest.mark.parametrize("command,module", COMMANDS)
def test_module_help(monkeypatch, capsys, command, module):

    monkeypatch.setattr(sys, "argv", ["smartrecruit", "--help"])

    def forbidden():
        pytest.fail("Help must not require a workspace")

    monkeypatch.setattr(cli, "resolve_workspace", forbidden)

    assert command() == 0
    assert "SMARTRECRUIT_HOME" in capsys.readouterr().out


@pytest.mark.parametrize("command,module", COMMANDS)
def test_module_execution(
    monkeypatch,
    tmp_path,
    command,
    module,
):

    monkeypatch.setattr(
        cli,
        "resolve_workspace",
        lambda: tmp_path,
    )

    monkeypatch.setattr(
        sys,
        "argv",
        ["smartrecruit", "--module-help"],
    )

    def fake_call(arguments, cwd, env):

        assert arguments == [
            sys.executable,
            "-P",
            "-m",
            module,
            "--help",
        ]

        assert cwd == tmp_path
        assert env[cli.WORKSPACE_ENV] == str(tmp_path)
        assert env["PYTHONPATH"] == str(cli.PACKAGE_ROOT)
        assert env["PYTHONSAFEPATH"] == "1"

        return 0

    monkeypatch.setattr(cli.subprocess, "call", fake_call)

    assert command() == 0


@pytest.mark.parametrize("exit_code", [0, 1, 2])
def test_exit_code_propagation(
    monkeypatch,
    tmp_path,
    exit_code,
):

    monkeypatch.setattr(
        cli,
        "resolve_workspace",
        lambda: tmp_path,
    )

    monkeypatch.setattr(
        sys,
        "argv",
        ["smartrecruit-pipeline", "--synthetic"],
    )

    def fake_call(arguments, cwd, env):

        assert arguments[-1] == "--synthetic"

        return exit_code

    monkeypatch.setattr(cli.subprocess, "call", fake_call)

    assert cli.pipeline() == exit_code


@pytest.mark.parametrize(
    "error_type",
    [ValueError, RuntimeError, FileNotFoundError],
)
def test_workspace_error(
    monkeypatch,
    capsys,
    error_type,
):

    def invalid_workspace():
        raise error_type("Invalid workspace")

    monkeypatch.setattr(
        cli,
        "resolve_workspace",
        invalid_workspace,
    )

    with pytest.raises(SystemExit) as error:
        cli._workspace()

    assert error.value.code == 2
    assert "Invalid workspace" in capsys.readouterr().err


def test_dashboard_help(monkeypatch, capsys):

    monkeypatch.setattr(
        sys,
        "argv",
        ["smartrecruit", "--help"],
    )

    with pytest.raises(SystemExit) as error:
        cli.dashboard()

    assert error.value.code == 0
    assert "--port" in capsys.readouterr().out


@pytest.mark.parametrize("port", ["0", "-1", "65536"])
def test_invalid_dashboard_port(monkeypatch, port):

    monkeypatch.setattr(
        sys,
        "argv",
        ["smartrecruit", "--port", port],
    )

    with pytest.raises(SystemExit) as error:
        cli.dashboard()

    assert error.value.code == 2


def test_dashboard_execution(monkeypatch, tmp_path):

    monkeypatch.setattr(
        cli,
        "resolve_workspace",
        lambda: tmp_path,
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "smartrecruit",
            "--port",
            "8520",
            "--headless",
        ],
    )

    def fake_call(arguments, cwd, env):

        assert arguments[:5] == [
            sys.executable,
            "-P",
            "-m",
            "streamlit",
            "run",
        ]

        assert arguments[5] == str(
            cli.PACKAGE_ROOT / "app" / "dashboard.py"
        )

        assert "--server.port=8520" in arguments
        assert "--server.address=127.0.0.1" in arguments
        assert "--server.headless=true" in arguments

        assert cwd == tmp_path
        assert env[cli.WORKSPACE_ENV] == str(tmp_path)
        assert env["PYTHONPATH"] == str(cli.PACKAGE_ROOT)
        assert env["PYTHONSAFEPATH"] == "1"

        return 0

    monkeypatch.setattr(cli.subprocess, "call", fake_call)

    assert cli.dashboard() == 0


def test_missing_dashboard(monkeypatch, tmp_path):

    monkeypatch.setattr(
        cli,
        "resolve_workspace",
        lambda: tmp_path,
    )

    monkeypatch.setattr(
        cli,
        "PACKAGE_ROOT",
        tmp_path,
    )

    monkeypatch.setattr(
        sys,
        "argv",
        ["smartrecruit"],
    )

    with pytest.raises(SystemExit) as error:
        cli.dashboard()

    assert error.value.code == 2
