"""Cross-platform exclusive orchestration process lock."""

import errno
import os

from contextlib import contextmanager
from pathlib import Path


from src.paths import resolve_workspace


ROOT = resolve_workspace()

DEFAULT_LOCK_PATH = (
    ROOT
    / "reports"
    / "orchestration"
    / ".pipeline.lock"
)


class PipelineLockedError(RuntimeError):
    """Another orchestration execution holds the lock."""


def acquire_lock(stream):

    stream.seek(0)

    if os.name == "nt":

        import msvcrt

        try:

            msvcrt.locking(
                stream.fileno(),
                msvcrt.LK_NBLCK,
                1,
            )

        except OSError as error:

            if error.errno in (
                errno.EACCES,
                errno.EAGAIN,
                errno.EDEADLK,
            ):

                raise PipelineLockedError(
                    "Another orchestration execution is active."
                ) from None

            raise

    else:

        import fcntl

        try:

            fcntl.flock(
                stream.fileno(),
                fcntl.LOCK_EX | fcntl.LOCK_NB,
            )

        except BlockingIOError:

            raise PipelineLockedError(
                "Another orchestration execution is active."
            ) from None


def release_lock(stream):

    stream.seek(0)

    if os.name == "nt":

        import msvcrt

        msvcrt.locking(
            stream.fileno(),
            msvcrt.LK_UNLCK,
            1,
        )

    else:

        import fcntl

        fcntl.flock(
            stream.fileno(),
            fcntl.LOCK_UN,
        )


@contextmanager
def pipeline_lock(path=DEFAULT_LOCK_PATH):

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with path.open("a+b", buffering=0) as stream:

        acquire_lock(stream)

        try:

            yield

        finally:

            release_lock(stream)
