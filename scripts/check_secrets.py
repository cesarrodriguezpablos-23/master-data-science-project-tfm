"""Check repository files for new potential secrets."""

from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from detect_secrets import SecretsCollection
from detect_secrets.settings import transient_settings


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / ".secrets.baseline"

GOOGLE_KEY_PATTERN = re.compile(
    rb"AIza[0-9A-Za-z_-]{35}"
)


def repository_files():
    """Return tracked and non-ignored untracked files."""

    output = subprocess.check_output(
        [
            "git",
            "ls-files",
            "--cached",
            "--others",
            "--exclude-standard",
            "-z",
        ],
        cwd=ROOT,
    )

    return sorted({
        os.fsdecode(name).replace("\\", "/")
        for name in output.split(b"\0")
        if name
    })


def main():
    """Fail closed on unexpected or unapproved findings."""

    os.chdir(ROOT)

    baseline = json.loads(
        BASELINE.read_text(encoding="utf-8")
    )

    if baseline.get("version") != "1.5.0":
        raise RuntimeError("Unexpected baseline version")

    approved = set()

    for filename, matches in baseline["results"].items():

        for match in matches:

            if match.get("is_secret") is not False:
                raise RuntimeError(
                    "Baseline contains unapproved findings"
                )

            approved.add((
                filename.replace("\\", "/"),
                match["type"],
                match["hashed_secret"],
            ))

    files = repository_files()

    collection = SecretsCollection()

    google_findings = []
    forbidden_files = []
    scanned = 0

    settings = {
        "plugins_used": baseline["plugins_used"],
        "filters_used": baseline["filters_used"],
    }

    with transient_settings(settings):

        for filename in files:

            path = Path(filename)

            if filename == ".secrets.baseline":
                continue

            if (
                path.is_symlink()
                or not path.is_file()
                or not path.resolve().is_relative_to(ROOT)
            ):

                forbidden_files.append(filename)
                continue

            if (
                path.name == ".env"
                or path.suffix.lower() in {
                    ".db", ".sqlite", ".sqlite3"
                }
                or ".venv" in path.parts
            ):

                forbidden_files.append(filename)
                continue

            content = path.read_bytes()

            for match in GOOGLE_KEY_PATTERN.finditer(content):

                line = content.count(
                    b"\n", 0, match.start()
                ) + 1

                google_findings.append((filename, line))

            collection.scan_file(filename)

            scanned += 1

    findings = []

    for filename, matches in collection.json().items():

        for match in matches:

            identity = (
                filename.replace("\\", "/"),
                match["type"],
                match["hashed_secret"],
            )

            if identity not in approved:

                findings.append({
                    "file": filename,
                    "line": match["line_number"],
                    "type": match["type"],
                })

    print("Repository files inventoried:", len(files))
    print("Files submitted to scanner:", scanned)
    print("Approved baseline identities:", len(approved))
    print("New potential secrets:", len(findings))
    print("Google API key matches:", len(google_findings))
    print("Forbidden repository files:", len(forbidden_files))

    for detector, count in sorted(
        Counter(
            item["type"] for item in findings
        ).items()
    ):
        print(f"{detector}: {count}")

    for item in findings:

        print(
            f"{item['file']}:{item['line']} "
            f"| {item['type']}"
        )

    for filename, line in google_findings:

        print(f"{filename}:{line} | Google API key pattern")

    for filename in forbidden_files:

        print(f"{filename} | Forbidden repository file")

    print("Secret values displayed: NO")

    if findings or google_findings or forbidden_files:

        print("SECRET SECURITY GATE: FAIL")
        return 1

    print("SECRET SECURITY GATE: PASS")
    return 0


if __name__ == "__main__":

    try:
        sys.exit(main())

    except Exception as error:

        print(
            "SECRET SECURITY GATE ERROR:",
            type(error).__name__,
        )

        sys.exit(2)
