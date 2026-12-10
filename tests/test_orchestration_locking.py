"""Automated tests for cross-platform orchestration locking."""

import errno
import os
import subprocess
import sys

from pathlib import Path
from unittest.mock import Mock

import pytest

from src.orchestration.locking import (
    DEFAULT_LOCK_PATH,
    PipelineLockedError,
    acquire_lock,
    release_lock,
    pipeline_lock,
)


ROOT = Path(__file__).resolve().parents[1]


CHILD_CODE = """
import sys

from src.orchestration.locking import (
    pipeline_lock,
    PipelineLockedError,
)

try:

    with pipeline_lock(sys.argv[1]):

        print("CHILD_ACQUIRED", flush=True)

except PipelineLockedError:

    print("CHILD_BLOCKED", flush=True)

    sys.exit(23)
"""


CRASH_CODE = """
import os
import sys

from src.orchestration.locking import pipeline_lock

with pipeline_lock(sys.argv[1]):

    print("CHILD_LOCK_ACQUIRED", flush=True)

    os._exit(17)
"""


def run_child(code, path):

    return subprocess.run(
        [
            sys.executable,
            "-c",
            code,
            str(path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )


def test_default_lock_location():

    assert DEFAULT_LOCK_PATH == (
        ROOT
        / "reports"
        / "orchestration"
        / ".pipeline.lock"
    )


def test_lock_file_is_created(tmp_path):

    path = tmp_path / "pipeline.lock"

    assert not path.exists()

    with pipeline_lock(path):

        assert path.is_file()


def test_parent_directories_are_created(tmp_path):

    path = (
        tmp_path
        / "nested"
        / "directory"
        / "pipeline.lock"
    )

    with pipeline_lock(path):

        assert path.is_file()


def test_lock_accepts_string_path(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pipeline_lock(str(path)):

        assert path.exists()


def test_concurrent_acquisition_is_rejected(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pipeline_lock(path):

        with pytest.raises(PipelineLockedError):

            with pipeline_lock(path):

                pytest.fail(
                    "Concurrent lock was accepted."
                )


def test_lock_can_be_reacquired(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pipeline_lock(path):

        pass

    with pipeline_lock(path):

        assert path.exists()


def test_lock_file_persists_after_release(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pipeline_lock(path):

        pass

    assert path.is_file()


def test_existing_lock_file_is_not_active_lock(tmp_path):

    path = tmp_path / "pipeline.lock"

    path.touch()

    with pipeline_lock(path):

        assert path.exists()


def test_independent_lock_paths(tmp_path):

    first = tmp_path / "first.lock"

    second = tmp_path / "second.lock"

    with pipeline_lock(first):

        with pipeline_lock(second):

            assert first.exists()

            assert second.exists()


def test_exception_is_propagated(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pytest.raises(
        RuntimeError,
        match="SYNTHETIC_FAILURE",
    ):

        with pipeline_lock(path):

            raise RuntimeError("SYNTHETIC_FAILURE")


def test_lock_is_released_after_exception(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pytest.raises(RuntimeError):

        with pipeline_lock(path):

            raise RuntimeError("SYNTHETIC_FAILURE")

    with pipeline_lock(path):

        assert path.exists()


def test_lock_is_released_after_keyboard_interrupt(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pytest.raises(KeyboardInterrupt):

        with pipeline_lock(path):

            raise KeyboardInterrupt

    with pipeline_lock(path):

        assert path.exists()


def test_direct_acquire_and_release(tmp_path):

    path = tmp_path / "pipeline.lock"

    with path.open("a+b", buffering=0) as stream:

        acquire_lock(stream)

        release_lock(stream)

        acquire_lock(stream)

        release_lock(stream)


def test_failed_acquisition_does_not_release_owner(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pipeline_lock(path):

        for _ in range(3):

            with pytest.raises(PipelineLockedError):

                with pipeline_lock(path):

                    pytest.fail("Lock owner was bypassed.")


def test_child_process_is_blocked(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pipeline_lock(path):

        result = run_child(CHILD_CODE, path)

        assert result.returncode == 23, result.stderr

        assert "CHILD_BLOCKED" in result.stdout


def test_child_process_acquires_after_release(tmp_path):

    path = tmp_path / "pipeline.lock"

    with pipeline_lock(path):

        pass

    result = run_child(CHILD_CODE, path)

    assert result.returncode == 0, result.stderr

    assert "CHILD_ACQUIRED" in result.stdout


def test_abrupt_process_termination_releases_lock(tmp_path):

    path = tmp_path / "pipeline.lock"

    result = run_child(CRASH_CODE, path)

    assert result.returncode == 17, result.stderr

    assert "CHILD_LOCK_ACQUIRED" in result.stdout

    assert path.exists()

    with pipeline_lock(path):

        assert path.exists()


def test_lock_does_not_modify_existing_content(tmp_path):

    path = tmp_path / "pipeline.lock"

    original = b"SYNTHETIC_LOCK_CONTENT"

    path.write_bytes(original)

    with pipeline_lock(path):

        pass

    assert path.read_bytes() == original


def test_directory_cannot_be_used_as_lock_file(tmp_path):

    path = tmp_path / "directory"

    path.mkdir()

    with pytest.raises(OSError):

        with pipeline_lock(path):

            pytest.fail("Invalid lock path accepted.")


def test_unexpected_os_error_is_propagated(
    tmp_path,
    monkeypatch,
):

    path = tmp_path / "pipeline.lock"

    failure = OSError(
        errno.EIO,
        "SYNTHETIC_IO_FAILURE",
    )

    if os.name == "nt":

        import msvcrt

        monkeypatch.setattr(
            msvcrt,
            "locking",
            Mock(side_effect=failure),
        )

    else:

        import fcntl

        monkeypatch.setattr(
            fcntl,
            "flock",
            Mock(side_effect=failure),
        )

    with pytest.raises(OSError) as captured:

        with pipeline_lock(path):

            pytest.fail("Unexpected error ignored.")

    assert captured.value.errno == errno.EIO


@pytest.mark.skipif(
    os.name != "nt",
    reason="Windows-specific lock error handling.",
)
@pytest.mark.parametrize(
    "error_number",
    [
        errno.EACCES,
        errno.EAGAIN,
        errno.EDEADLK,
    ],
)
def test_windows_contention_error_mapping(
    tmp_path,
    monkeypatch,
    error_number,
):

    import msvcrt

    monkeypatch.setattr(
        msvcrt,
        "locking",
        Mock(
            side_effect=OSError(
                error_number,
                "SYNTHETIC_CONTENTION",
            )
        ),
    )

    with pytest.raises(PipelineLockedError):

        with pipeline_lock(
            tmp_path / "pipeline.lock"
        ):

            pytest.fail("Contention was ignored.")


@pytest.mark.skipif(
    os.name == "nt",
    reason="Linux-specific lock error handling.",
)
def test_linux_contention_error_mapping(
    tmp_path,
    monkeypatch,
):

    import fcntl

    monkeypatch.setattr(
        fcntl,
        "flock",
        Mock(
            side_effect=BlockingIOError(
                errno.EAGAIN,
                "SYNTHETIC_CONTENTION",
            )
        ),
    )

    with pytest.raises(PipelineLockedError):

        with pipeline_lock(
            tmp_path / "pipeline.lock"
        ):

            pytest.fail("Contention was ignored.")
