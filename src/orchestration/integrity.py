"""Integrity verification for protected academic artifacts."""

import hashlib

from pathlib import Path
from types import MappingProxyType


from src.paths import resolve_workspace


ROOT = resolve_workspace()

EXPECTED_HASHES = MappingProxyType({
    "data/gold/development_processes.parquet":
        "d7929b9067cccb069ef955462a5318f57f6598f9a1d1624102945c926abcd80f",

    "models/B_random_forest_tuned.joblib":
        "a34b785a29fbf41d091685d689a8b917f555400bd3969b53449d5a1ff3abdcd4",

    "reports/metrics/final_evaluation.json":
        "5e58b657baac662a19de0b6cb73e31dea4d55ffd2a73a89e915c76a1ef4bea2e",

    "reports/metrics/initial_model_results.json":
        "9fc29e169840183a31f7f175c82265809e5ca4c6398f1f25d2404dfcc48890da",

    "reports/metrics/mlflow_summary.json":
        "7ab499fe017af44ff93a09101f37841d51b2e7c02c75d28ec0ff88c7b7d19774",

    "reports/metrics/model_analysis.json":
        "75397df6976a39d612d0156faa973a205804537f29db4863700fda f2c526c8cd".replace(" ", ""),

    "reports/metrics/split_summary.json":
        "36c0a20924ef6dee3b18da73b94d63bef0f854a5e67289dde451f5762cdc9555",

    "reports/metrics/tuning_results.json":
        "e1bf0d796e11c708b09d939b6665bfe3dbe12805df685d536b16ba548a4312e7",
})


class IntegrityError(RuntimeError):
    """Protected artifact integrity validation failed."""


def sha256_file(path):

    digest = hashlib.sha256()

    with Path(path).open("rb") as stream:

        for chunk in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):

            digest.update(chunk)

    return digest.hexdigest()


def resolve_artifact(root, relative_path):

    root = Path(root).resolve()

    relative = Path(relative_path)

    if relative.is_absolute() or ".." in relative.parts:

        raise IntegrityError(
            "Invalid protected artifact path."
        )

    path = root / relative

    if path.resolve() != path:

        raise IntegrityError(
            "Redirected protected artifact."
        )

    if not path.is_file():

        raise IntegrityError(
            "Protected artifact is missing."
        )

    return path


def capture_snapshot(root=ROOT):

    snapshot = {}

    for relative_path in EXPECTED_HASHES:

        path = resolve_artifact(
            root,
            relative_path,
        )

        snapshot[relative_path] = sha256_file(path)

    return snapshot


def verify_original_artifacts(root=ROOT):

    snapshot = capture_snapshot(root)

    mismatches = [
        path
        for path, expected in EXPECTED_HASHES.items()
        if snapshot[path] != expected
    ]

    if mismatches:

        raise IntegrityError(
            "Original artifact checksum mismatch."
        )

    return {
        "integrity_status": "verified",
        "algorithm": "SHA256",
        "verified_artifact_count": len(snapshot),
        "artifacts": snapshot,
        "original_artifacts_modified": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
    }


def verify_unchanged(before, after):

    if set(before) != set(EXPECTED_HASHES):

        raise IntegrityError(
            "Invalid initial artifact snapshot."
        )

    if set(after) != set(EXPECTED_HASHES):

        raise IntegrityError(
            "Invalid final artifact snapshot."
        )

    if before != after:

        raise IntegrityError(
            "Protected artifacts changed during execution."
        )

    return True
