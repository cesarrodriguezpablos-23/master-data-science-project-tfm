"""Verify the integrity of the reviewed secret baseline."""

import argparse
import hashlib
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]

EXPECTED_SHA256 = (
    "3244447d023fb30d613febe6ade3a09f53"  # pragma: allowlist secret
    "fdb589cef0285968ece84f923b69f6"  # pragma: allowlist secret
)


def verify_baseline(path: Path) -> bool:
    """Compare baseline bytes against the approved digest."""

    if path.is_symlink() or not path.is_file():
        return False

    actual = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    return actual == EXPECTED_SHA256


def main() -> int:
    """Reject missing or modified security baselines."""

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--baseline",
        type=Path,
        default=ROOT / ".secrets.baseline",
    )

    args = parser.parse_args()

    try:
        valid = verify_baseline(args.baseline)

    except OSError:
        print("BASELINE INTEGRITY: ERROR")
        return 2

    if not valid:
        print("BASELINE INTEGRITY: FAIL")
        print("Security review required")
        return 1

    print("Approved baseline integrity: PASS")
    print("BASELINE INTEGRITY: PASS")

    return 0


if __name__ == "__main__":
    sys.exit(main())
