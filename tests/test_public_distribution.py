import sys
from pathlib import Path

from src import cli


def test_public_dashboard_uses_separate_workspace(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(
        Path, "home", lambda: tmp_path
    )

    monkeypatch.setattr(
        sys, "argv",
        ["smartrecruit", "--public", "--port", "8524"],
    )

    def forbidden():
        raise AssertionError(
            "Academic workspace must not be used"
        )

    monkeypatch.setattr(cli, "_workspace", forbidden)

    def fake_call(command, cwd, env):
        expected = (
            tmp_path / ".smartrecruit" / "public"
        ).resolve()

        assert cwd == expected
        assert expected.is_dir()
        assert env["SMARTRECRUIT_HOME"] == str(expected)
        assert any(
            item.endswith("public_dashboard.py")
            for item in command
        )
        assert "--server.port=8524" in command
        return 0

    monkeypatch.setattr(
        cli.subprocess, "call", fake_call
    )

    assert cli.dashboard() == 0


def test_public_dashboard_handles_keyboard_interrupt(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(
        Path, "home", lambda: tmp_path
    )

    monkeypatch.setattr(
        sys, "argv",
        ["smartrecruit", "--public"],
    )

    def interrupted(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(
        cli.subprocess, "call", interrupted
    )

    assert cli.dashboard() == 130
