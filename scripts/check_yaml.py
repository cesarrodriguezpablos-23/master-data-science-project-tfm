"""Validate YAML syntax without displaying file contents."""

from pathlib import Path
import sys

import yaml


def main() -> int:
    """Reject invalid YAML documents."""

    failures = 0

    for filename in sys.argv[1:]:

        path = Path(filename)

        try:
            with path.open(encoding="utf-8-sig") as stream:
                list(yaml.safe_load_all(stream))

        except (OSError, UnicodeError, yaml.YAMLError):

            print(f"Invalid YAML: {filename}")

            failures += 1

    print("YAML files checked:", len(sys.argv[1:]))
    print("Invalid YAML files:", failures)

    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
