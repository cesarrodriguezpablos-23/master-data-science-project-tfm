"""Automated tests for protected artifact integrity."""

import hashlib
import json
import re

from pathlib import Path
from types import MappingProxyType

import pytest

from src.orchestration import integrity


@pytest.fixture
def synthetic_artifacts(tmp_path, monkeypatch):

    expected = {}

    for index, relative_path in enumerate(
        integrity.EXPECTED_HASHES
    ):

        path = tmp_path / relative_path

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        content = f"SYNTHETIC_ARTIFACT_{index}".encode()

        path.write_bytes(content)

        expected[relative_path] = hashlib.sha256(
            content
        ).hexdigest()

    monkeypatch.setattr(
        integrity,
        "EXPECTED_HASHES",
        MappingProxyType(expected),
    )

    return tmp_path, expected


def test_original_manifest_has_eight_artifacts():

    assert len(integrity.EXPECTED_HASHES) == 8


def test_original_manifest_hash_format():

    for digest in integrity.EXPECTED_HASHES.values():

        assert re.fullmatch(
            r"[a-f0-9]{64}",
            digest,
        )


def test_original_manifest_is_immutable():

    with pytest.raises(TypeError):

        integrity.EXPECTED_HASHES["invalid"] = "invalid"


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"SmartRecruit AI",
        b"synthetic" * 200000,
        bytes(range(256)),
    ],
)
def test_sha256_file(tmp_path, content):

    path = tmp_path / "artifact.bin"

    path.write_bytes(content)

    expected = hashlib.sha256(content).hexdigest()

    assert integrity.sha256_file(path) == expected


def test_sha256_missing_file(tmp_path):

    with pytest.raises(FileNotFoundError):

        integrity.sha256_file(
            tmp_path / "missing.bin"
        )


def test_resolve_valid_artifact(tmp_path):

    path = tmp_path / "artifact.bin"

    path.write_bytes(b"synthetic")

    assert integrity.resolve_artifact(
        tmp_path,
        "artifact.bin",
    ) == path.resolve()


@pytest.mark.parametrize(
    "relative_path",
    [
        "../outside.bin",
        "data/../../outside.bin",
        "data/../artifact.bin",
    ],
)
def test_path_traversal_is_rejected(
    tmp_path,
    relative_path,
):

    with pytest.raises(
        integrity.IntegrityError,
        match="Invalid protected artifact path",
    ):

        integrity.resolve_artifact(
            tmp_path,
            relative_path,
        )


def test_absolute_path_is_rejected(tmp_path):

    with pytest.raises(
        integrity.IntegrityError,
        match="Invalid protected artifact path",
    ):

        integrity.resolve_artifact(
            tmp_path,
            str(tmp_path / "artifact.bin"),
        )


def test_missing_artifact_is_rejected(tmp_path):

    with pytest.raises(
        integrity.IntegrityError,
        match="Protected artifact is missing",
    ):

        integrity.resolve_artifact(
            tmp_path,
            "missing.bin",
        )


def test_directory_is_not_an_artifact(tmp_path):

    directory = tmp_path / "directory"

    directory.mkdir()

    with pytest.raises(integrity.IntegrityError):

        integrity.resolve_artifact(
            tmp_path,
            "directory",
        )


def test_redirected_artifact_is_rejected(
    tmp_path,
    monkeypatch,
):

    path = tmp_path / "artifact.bin"

    path.write_bytes(b"synthetic")

    original_resolve = Path.resolve

    def redirected_resolve(self, *args, **kwargs):

        if self == path:

            return tmp_path / "redirected.bin"

        return original_resolve(
            self,
            *args,
            **kwargs,
        )

    monkeypatch.setattr(
        Path,
        "resolve",
        redirected_resolve,
    )

    with pytest.raises(
        integrity.IntegrityError,
        match="Redirected protected artifact",
    ):

        integrity.resolve_artifact(
            tmp_path,
            "artifact.bin",
        )


def test_capture_complete_snapshot(
    synthetic_artifacts,
):

    root, expected = synthetic_artifacts

    assert integrity.capture_snapshot(root) == expected


def test_verify_original_artifacts_success(
    synthetic_artifacts,
):

    root, expected = synthetic_artifacts

    result = integrity.verify_original_artifacts(root)

    assert result["integrity_status"] == "verified"

    assert result["algorithm"] == "SHA256"

    assert result["verified_artifact_count"] == 8

    assert result["artifacts"] == expected

    assert result["original_artifacts_modified"] is False


def test_integrity_report_is_json_serializable(
    synthetic_artifacts,
):

    root, _ = synthetic_artifacts

    result = integrity.verify_original_artifacts(root)

    recovered = json.loads(
        json.dumps(result, allow_nan=False)
    )

    assert recovered == result


def test_integrity_report_preserves_governance(
    synthetic_artifacts,
):

    root, _ = synthetic_artifacts

    result = integrity.verify_original_artifacts(root)

    assert result["deployment_approved"] is False

    assert result["deployment_decision"] == "NO-GO"


def test_modified_artifact_is_detected(
    synthetic_artifacts,
):

    root, expected = synthetic_artifacts

    path = root / next(iter(expected))

    path.write_bytes(b"MODIFIED_SYNTHETIC_ARTIFACT")

    with pytest.raises(
        integrity.IntegrityError,
        match="Original artifact checksum mismatch",
    ):

        integrity.verify_original_artifacts(root)


def test_deleted_artifact_is_detected(
    synthetic_artifacts,
):

    root, expected = synthetic_artifacts

    path = root / next(iter(expected))

    path.unlink()

    with pytest.raises(
        integrity.IntegrityError,
        match="Protected artifact is missing",
    ):

        integrity.capture_snapshot(root)


def test_unchanged_snapshots_are_accepted(
    synthetic_artifacts,
):

    root, _ = synthetic_artifacts

    before = integrity.capture_snapshot(root)

    after = integrity.capture_snapshot(root)

    assert integrity.verify_unchanged(before, after)


def test_changed_snapshots_are_rejected(
    synthetic_artifacts,
):

    root, expected = synthetic_artifacts

    before = integrity.capture_snapshot(root)

    path = root / next(iter(expected))

    path.write_bytes(b"CHANGED")

    after = integrity.capture_snapshot(root)

    with pytest.raises(
        integrity.IntegrityError,
        match="Protected artifacts changed",
    ):

        integrity.verify_unchanged(before, after)


def test_incomplete_initial_snapshot(
    synthetic_artifacts,
):

    _, expected = synthetic_artifacts

    with pytest.raises(
        integrity.IntegrityError,
        match="Invalid initial artifact snapshot",
    ):

        integrity.verify_unchanged({}, expected)


def test_incomplete_final_snapshot(
    synthetic_artifacts,
):

    _, expected = synthetic_artifacts

    with pytest.raises(
        integrity.IntegrityError,
        match="Invalid final artifact snapshot",
    ):

        integrity.verify_unchanged(expected, {})


def test_extra_initial_artifact_is_rejected(
    synthetic_artifacts,
):

    _, expected = synthetic_artifacts

    before = dict(expected)

    before["unexpected.bin"] = "invalid"

    with pytest.raises(integrity.IntegrityError):

        integrity.verify_unchanged(before, expected)


def test_extra_final_artifact_is_rejected(
    synthetic_artifacts,
):

    _, expected = synthetic_artifacts

    after = dict(expected)

    after["unexpected.bin"] = "invalid"

    with pytest.raises(integrity.IntegrityError):

        integrity.verify_unchanged(expected, after)


def test_verification_does_not_modify_artifacts(
    synthetic_artifacts,
):

    root, expected = synthetic_artifacts

    before = {
        relative_path: (
            (root / relative_path).read_bytes(),
            (root / relative_path).stat().st_mtime_ns,
        )
        for relative_path in expected
    }

    integrity.verify_original_artifacts(root)

    after = {
        relative_path: (
            (root / relative_path).read_bytes(),
            (root / relative_path).stat().st_mtime_ns,
        )
        for relative_path in expected
    }

    assert before == after


def test_integrity_report_excludes_raw_content(
    synthetic_artifacts,
):

    root, _ = synthetic_artifacts

    result = integrity.verify_original_artifacts(root)

    serialized = json.dumps(result)

    assert "SYNTHETIC_ARTIFACT_" not in serialized
