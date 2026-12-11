"""Unit tests for controlled academic promotion policy."""

import hashlib
import json
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src import promotion_policy as policy


def test_sha256_file(tmp_path):

    path = tmp_path / "artifact.bin"
    path.write_bytes(b"synthetic artifact")

    assert policy.sha256_file(path) == hashlib.sha256(
        b"synthetic artifact"
    ).hexdigest()


def test_sha256_missing_file(tmp_path):

    with pytest.raises(FileNotFoundError):
        policy.sha256_file(tmp_path / "missing.bin")


@pytest.fixture
def workspace(tmp_path):

    root = tmp_path / "workspace"
    root.mkdir()

    original = root / "mlflow.db"
    original.write_bytes(b"protected synthetic database")

    sandbox = root / "mlartifacts/registry_maturity/test"
    sandbox.mkdir(parents=True)

    database = sandbox / "registry.db"
    database.write_bytes(b"isolated synthetic database")

    return SimpleNamespace(
        root=root,
        original=original,
        sandbox=sandbox,
        database=database,
    )


def test_valid_registry_location(workspace):

    assert policy.validate_registry_location(
        workspace.root,
        workspace.database,
    ) == workspace.database.resolve()


def test_external_registry_rejected(workspace, tmp_path):

    external = tmp_path / "registry.db"
    external.touch()

    with pytest.raises(ValueError, match="Registry must be isolated"):
        policy.validate_registry_location(
            workspace.root,
            external,
        )


def test_original_registry_rejected(workspace):

    with pytest.raises(ValueError, match="Registry must be isolated"):
        policy.validate_registry_location(
            workspace.root,
            workspace.original,
        )


def test_unexpected_registry_filename(workspace):

    database = workspace.sandbox / "other.db"
    database.touch()

    with pytest.raises(ValueError, match="Unexpected registry filename"):
        policy.validate_registry_location(
            workspace.root,
            database,
        )


def test_missing_registry(workspace):

    database = workspace.sandbox / "missing/registry.db"

    with pytest.raises(FileNotFoundError, match="Registry database missing"):
        policy.validate_registry_location(
            workspace.root,
            database,
        )


def test_hardlinked_original_registry_rejected(workspace):

    workspace.database.unlink()

    try:
        os.link(workspace.original, workspace.database)
    except OSError:
        pytest.skip("Hard links unavailable on this filesystem")

    with pytest.raises(ValueError, match="Registry points to original"):
        policy.validate_registry_location(
            workspace.root,
            workspace.database,
        )


def test_isolated_registry_without_original(workspace):

    workspace.original.unlink()

    assert policy.validate_registry_location(
        workspace.root,
        workspace.database,
    ) == workspace.database.resolve()


def governance_tags(digest):

    return {
        "purpose": "academic_research",
        "deployment_status": "not_approved",
        "deployment_approved": "false",
        "production_promotion_allowed": "false",
        "human_review_required": "true",
        "model_sha256": digest,
        "registration_type": "retrospective",
    }


@pytest.fixture
def registered_version():

    version = SimpleNamespace(
        name=policy.BASELINE_NAME,
        version=1,
        status="READY",
        run_id="synthetic-registration",
        tags=governance_tags(policy.BASELINE_SHA256),
    )

    client = Mock()
    client.get_model_version_by_alias.return_value = version

    return client, version


def validate_version(client):

    return policy.validate_registered_version(
        client,
        policy.BASELINE_NAME,
        policy.BASELINE_ALIAS,
        policy.BASELINE_SHA256,
    )


def test_valid_registered_version(registered_version):

    client, version = registered_version

    assert validate_version(client) is version

    client.get_model_version_by_alias.assert_called_once_with(
        policy.BASELINE_NAME,
        policy.BASELINE_ALIAS,
    )


def test_unexpected_registered_model(registered_version):

    client, version = registered_version
    version.name = "unexpected-model"

    with pytest.raises(ValueError, match="Unexpected registered model"):
        validate_version(client)


@pytest.mark.parametrize("status", [
    "PENDING_REGISTRATION",
    "FAILED_REGISTRATION",
    "UNKNOWN",
])
def test_model_not_ready(registered_version, status):

    client, version = registered_version
    version.status = status

    with pytest.raises(ValueError, match="Model version is not ready"):
        validate_version(client)


@pytest.mark.parametrize("key", [
    "purpose",
    "deployment_status",
    "deployment_approved",
    "production_promotion_allowed",
    "human_review_required",
    "model_sha256",
    "registration_type",
])
@pytest.mark.parametrize("missing", [False, True])
def test_invalid_governance_tags(registered_version, key, missing):

    client, version = registered_version

    if missing:
        version.tags.pop(key)
    else:
        version.tags[key] = "invalid"

    with pytest.raises(ValueError, match=f"Invalid governance tag: {key}"):
        validate_version(client)


def test_alias_snapshot_normalizes_versions():

    client = Mock()

    client.get_registered_model.side_effect = [
        SimpleNamespace(aliases={policy.BASELINE_ALIAS: 1}),
        SimpleNamespace(aliases={policy.ACADEMIC_ALIAS: "2"}),
    ]

    assert policy.alias_snapshot(client) == {
        policy.BASELINE_NAME: {policy.BASELINE_ALIAS: "1"},
        policy.CHALLENGER_NAME: {policy.ACADEMIC_ALIAS: "2"},
    }


def test_empty_alias_snapshot():

    client = Mock()
    client.get_registered_model.return_value = SimpleNamespace(
        aliases={}
    )

    assert policy.alias_snapshot(client) == {
        policy.BASELINE_NAME: {},
        policy.CHALLENGER_NAME: {},
    }


@pytest.fixture
def registration_metrics():

    expected = {
        name: 0.25
        for name in policy.METRIC_NAMES
    }

    expected["rows"] = 100

    run = SimpleNamespace(
        info=SimpleNamespace(status="FINISHED"),
        data=SimpleNamespace(metrics={
            f"test_{name}": value
            for name, value in expected.items()
        }),
    )

    client = Mock()
    client.get_run.return_value = run

    version = SimpleNamespace(run_id="synthetic-registration")

    return client, version, run, expected


def test_valid_registration_metrics(registration_metrics):

    client, version, _, expected = registration_metrics

    policy.verify_registration_metrics(
        client,
        version,
        expected,
    )

    client.get_run.assert_called_once_with(version.run_id)


@pytest.mark.parametrize("status", ["RUNNING", "FAILED", "KILLED"])
def test_unfinished_registration_run(registration_metrics, status):

    client, version, run, expected = registration_metrics
    run.info.status = status

    with pytest.raises(ValueError, match="Registration run is not finished"):
        policy.verify_registration_metrics(
            client,
            version,
            expected,
        )


@pytest.mark.parametrize("metric", policy.METRIC_NAMES)
def test_registration_metric_mismatch(registration_metrics, metric):

    client, version, run, expected = registration_metrics
    run.data.metrics[f"test_{metric}"] += 0.5

    with pytest.raises(
        ValueError,
        match=f"Registration metric mismatch: {metric}",
    ):
        policy.verify_registration_metrics(
            client,
            version,
            expected,
        )


@pytest.mark.parametrize("value", [
    float("nan"),
    float("inf"),
    float("-inf"),
])
def test_non_finite_registration_metric(registration_metrics, value):

    client, version, run, expected = registration_metrics
    run.data.metrics["test_average_precision"] = value

    with pytest.raises(ValueError, match="Invalid registration metric"):
        policy.verify_registration_metrics(
            client,
            version,
            expected,
        )


@pytest.fixture
def assessment(workspace, monkeypatch):

    root = workspace.root

    models = root / "models"
    models.mkdir()

    baseline_path = models / "B_dummy.joblib"
    challenger_path = models / "B_random_forest_tuned.joblib"

    baseline_path.write_bytes(b"synthetic baseline")
    challenger_path.write_bytes(b"synthetic challenger")

    baseline_digest = policy.sha256_file(baseline_path)
    challenger_digest = policy.sha256_file(challenger_path)

    monkeypatch.setattr(
        policy, "BASELINE_SHA256", baseline_digest
    )
    monkeypatch.setattr(
        policy, "CHALLENGER_SHA256", challenger_digest
    )

    baseline = SimpleNamespace(
        name=policy.BASELINE_NAME,
        version=1,
        status="READY",
        run_id="baseline-registration",
        tags={
            **governance_tags(baseline_digest),
            "model_role": "baseline",
            "training_source_run_id": "historical-training",
            "evaluation_source_run_id": "historical-evaluation",
        },
    )

    challenger = SimpleNamespace(
        name=policy.CHALLENGER_NAME,
        version=1,
        status="READY",
        run_id="historical-evaluation",
        tags=governance_tags(challenger_digest),
    )

    baseline_metrics = {
        name: 0.25
        for name in policy.METRIC_NAMES
    }

    challenger_metrics = {
        name: 0.30
        for name in policy.METRIC_NAMES
    }

    baseline_metrics["rows"] = 100
    challenger_metrics["rows"] = 100

    final = {
        "baseline_test": baseline_metrics,
        "test": challenger_metrics,
    }

    analysis = {"synthetic": True}
    initial = {"results": []}

    reports = root / "reports/metrics"
    reports.mkdir(parents=True)

    for filename, report in (
        ("final_evaluation.json", final),
        ("model_analysis.json", analysis),
        ("initial_model_results.json", initial),
    ):

        (reports / filename).write_text(
            json.dumps(report),
            encoding="utf-8",
        )

    client = Mock()

    versions = {
        policy.BASELINE_NAME: baseline,
        policy.CHALLENGER_NAME: challenger,
    }

    aliases = {
        policy.BASELINE_NAME: {policy.BASELINE_ALIAS: 1},
        policy.CHALLENGER_NAME: {policy.ACADEMIC_ALIAS: 1},
    }

    client.get_model_version_by_alias.side_effect = (
        lambda name, alias: versions[name]
    )

    client.get_registered_model.side_effect = (
        lambda name: SimpleNamespace(
            aliases=dict(aliases[name])
        )
    )

    runs = {
        baseline.run_id: baseline_metrics,
        challenger.run_id: challenger_metrics,
    }

    client.get_run.side_effect = (
        lambda run_id: SimpleNamespace(
            info=SimpleNamespace(status="FINISHED"),
            data=SimpleNamespace(metrics={
                f"test_{name}": value
                for name, value in runs[run_id].items()
            }),
        )
    )

    constructor = Mock(return_value=client)

    monkeypatch.setattr(
        policy, "MlflowClient", constructor
    )

    historical_baseline = Mock()
    historical_challenger = Mock()

    monkeypatch.setattr(
        policy,
        "validate_source_runs",
        historical_baseline,
    )

    monkeypatch.setattr(
        policy,
        "validate_source_run",
        historical_challenger,
    )

    comparison = Mock(return_value={
        "academic_promotion_decision": "REJECTED",
        "scientific_gate_passed": False,
    })

    monkeypatch.setattr(
        policy, "compare_models", comparison
    )

    return SimpleNamespace(
        workspace=workspace,
        client=client,
        constructor=constructor,
        baseline=baseline,
        challenger=challenger,
        baseline_path=baseline_path,
        challenger_path=challenger_path,
        aliases=aliases,
        final=final,
        analysis=analysis,
        initial=initial,
        reports=reports,
        comparison=comparison,
        historical_baseline=historical_baseline,
        historical_challenger=historical_challenger,
    )


def assess(fixture):

    return policy.assess_promotion(
        fixture.workspace.root,
        fixture.workspace.database,
    )


def test_complete_promotion_assessment(assessment):

    original = assessment.workspace.original.read_bytes()
    isolated = assessment.workspace.database.read_bytes()

    result = assess(assessment)

    assert result["academic_promotion_decision"] == "REJECTED"
    assert result["deployment_decision"] == "NO-GO"
    assert result["promotion_executed"] is False
    assert result["deployment_approved"] is False
    assert result["automatic_promotion_allowed"] is False
    assert result["production_promotion_allowed"] is False
    assert result["automated_hiring_allowed"] is False
    assert result["human_review_required"] is True

    assert result["aliases_unchanged"] is True
    assert result["original_registry_unchanged"] is True
    assert result["registration_metrics_verified"] == 16
    assert result["historical_baseline_metrics_verified"] == 32

    assert result["baseline"]["version"] == "1"
    assert result["challenger"]["version"] == "1"

    assert result["baseline"]["model_sha256"] == (
        policy.BASELINE_SHA256
    )

    assert result["challenger"]["model_sha256"] == (
        policy.CHALLENGER_SHA256
    )

    assert result["historical_training_run_id"] == (
        "historical-training"
    )

    assert result["historical_evaluation_run_id"] == (
        "historical-evaluation"
    )

    for key in (
        "final_evaluation",
        "model_analysis",
        "initial_model_results",
    ):

        assert result["source_reports"][f"{key}_sha256"] == (
            policy.sha256_file(
                assessment.reports / f"{key}.json"
            )
        )

    uri = "sqlite:///" + (
        assessment.workspace.database.resolve().as_posix()
    )

    assessment.constructor.assert_called_once_with(
        tracking_uri=uri,
        registry_uri=uri,
    )

    assessment.historical_baseline.assert_called_once_with(
        assessment.client,
        "historical-training",
        "historical-evaluation",
        assessment.initial,
        assessment.final,
    )

    assessment.historical_challenger.assert_called_once_with(
        assessment.client,
        "historical-evaluation",
        assessment.final,
    )

    assessment.comparison.assert_called_once_with(
        assessment.final,
        assessment.analysis,
    )

    assessment.client.set_registered_model_alias.assert_not_called()
    assessment.client.delete_registered_model_alias.assert_not_called()
    assessment.client.create_model_version.assert_not_called()

    assert assessment.workspace.original.read_bytes() == original
    assert assessment.workspace.database.read_bytes() == isolated


def test_unexpected_baseline_role(assessment):

    assessment.baseline.tags["model_role"] = "challenger"

    with pytest.raises(ValueError, match="Unexpected baseline role"):
        assess(assessment)


def test_evaluation_source_mismatch(assessment):

    assessment.baseline.tags["evaluation_source_run_id"] = "wrong-run"

    with pytest.raises(ValueError, match="Evaluation source mismatch"):
        assess(assessment)


@pytest.mark.parametrize("role", ["baseline", "challenger"])
def test_model_artifact_mismatch(assessment, role):

    path = getattr(assessment, f"{role}_path")
    path.write_bytes(b"modified synthetic artifact")

    with pytest.raises(
        ValueError,
        match=f"{role.capitalize()} artifact mismatch",
    ):
        assess(assessment)


def test_unexpected_alias_mutation(assessment):

    def mutate(*args):

        assessment.aliases[policy.BASELINE_NAME][
            policy.BASELINE_ALIAS
        ] = 2

        return {"academic_promotion_decision": "REJECTED"}

    assessment.comparison.side_effect = mutate

    with pytest.raises(RuntimeError, match="Unexpected alias mutation"):
        assess(assessment)


def test_original_registry_mutation_detected(assessment):

    def mutate(*args):

        assessment.workspace.original.write_bytes(
            b"modified temporary database"
        )

        return {"academic_promotion_decision": "REJECTED"}

    assessment.comparison.side_effect = mutate

    with pytest.raises(RuntimeError, match="Original registry changed"):
        assess(assessment)


def test_scientific_success_does_not_authorize_deployment(assessment):

    assessment.comparison.return_value = {
        "academic_promotion_decision": "ELIGIBLE_FOR_MANUAL_REVIEW",
        "scientific_gate_passed": True,
    }

    result = assess(assessment)

    assert result["comparison"]["scientific_gate_passed"] is True
    assert result["promotion_executed"] is False
    assert result["deployment_approved"] is False
    assert result["production_promotion_allowed"] is False
    assert result["automatic_promotion_allowed"] is False
    assert result["deployment_decision"] == "NO-GO"

    assessment.client.set_registered_model_alias.assert_not_called()


def test_original_registry_resolved_path_protection(
    workspace,
    monkeypatch,
):

    original_resolve = Path.resolve

    def controlled_resolve(self, *args, **kwargs):

        if self == workspace.original:
            return workspace.database

        return original_resolve(
            self,
            *args,
            **kwargs,
        )

    monkeypatch.setattr(
        Path,
        "resolve",
        controlled_resolve,
    )

    with pytest.raises(
        ValueError,
        match="Original registry is protected",
    ):
        policy.validate_registry_location(
            workspace.root,
            workspace.database,
        )
