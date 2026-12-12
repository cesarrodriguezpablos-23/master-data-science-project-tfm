"""Tests for isolated academic registry aliases."""

import sqlite3
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src import academic_aliases as module


BASELINE = "SmartRecruit_AI_DummyBaseline"
CHALLENGER = "SmartRecruit_AI_RandomForest"


@pytest.fixture
def registry(tmp_path, monkeypatch):

    root = tmp_path

    historical = root / "mlflow.db"
    historical.write_bytes(b"protected historical registry")

    source = (
        root
        / "mlartifacts/registry_maturity/source"
        / "registry.db"
    )

    source.parent.mkdir(parents=True)

    with sqlite3.connect(source) as connection:
        connection.execute(
            "CREATE TABLE evidence (value TEXT)"
        )
        connection.execute(
            "INSERT INTO evidence VALUES ('preserved')"
        )

    aliases = {
        BASELINE: {"academic_baseline": "1"},
        CHALLENGER: {"academic_reference": "1"},
    }

    result = {
        "deployment_decision": "NO-GO",
        "production_promotion_allowed": False,
        "academic_promotion_decision": "REJECTED",
        "comparison": {
            "academic_reference_recommendation": BASELINE,
        },
        "baseline": {
            "name": BASELINE,
            "version": "1",
            "run_id": "baseline-run",
        },
        "challenger": {
            "name": CHALLENGER,
            "version": "1",
            "run_id": "challenger-run",
        },
    }

    client = Mock()

    def set_alias(name, alias, version):
        aliases[name][alias] = str(version)

    def resolve(name, alias):
        return SimpleNamespace(
            version=aliases[name][alias],
            run_id=(
                "baseline-run"
                if name == BASELINE
                else "challenger-run"
            ),
        )

    client.set_registered_model_alias.side_effect = set_alias
    client.get_model_version_by_alias.side_effect = resolve

    client.get_registered_model.side_effect = (
        lambda name: SimpleNamespace(
            aliases=dict(aliases[name])
        )
    )

    assessment = Mock(return_value=result)

    monkeypatch.setattr(
        module, "assess_promotion", assessment
    )

    monkeypatch.setattr(
        module, "MlflowClient", Mock(return_value=client)
    )

    return SimpleNamespace(
        root=root,
        source=source,
        historical=historical,
        result=result,
        aliases=aliases,
        client=client,
        assessment=assessment,
    )


def test_create_academic_aliases(registry):

    source_hash = module.sha256_file(registry.source)
    historical_hash = module.sha256_file(registry.historical)

    result = module.create_academic_aliases(
        registry.root, registry.source
    )

    assert result["champion"] == BASELINE
    assert result["challenger"] == CHALLENGER

    assert result["aliases"] == {
        BASELINE: {
            "academic_baseline": "1",
            "champion": "1",
        },
        CHALLENGER: {
            "academic_reference": "1",
            "challenger": "1",
        },
    }

    assert result["deployment_decision"] == "NO-GO"
    assert result["deployment_approved"] is False
    assert result["automatic_promotion_allowed"] is False
    assert result["production_promotion_allowed"] is False
    assert result["human_review_required"] is True

    assert module.sha256_file(registry.source) == source_hash
    assert (
        module.sha256_file(registry.historical)
        == historical_hash
    )

    copied = registry.root / Path(result["registry"])

    assert copied != registry.source
    assert copied.is_file()

    registry.assessment.assert_called_once_with(
        registry.root, copied
    )

    with sqlite3.connect(copied) as connection:
        assert connection.execute(
            "SELECT value FROM evidence"
        ).fetchone() == ("preserved",)


@pytest.mark.parametrize(
    "field,value",
    [
        ("deployment_decision", "GO"),
        ("production_promotion_allowed", True),
        ("academic_promotion_decision", "APPROVED"),
    ],
)
def test_reject_unsafe_policy(registry, field, value):

    registry.result[field] = value

    with pytest.raises(ValueError, match="promotion policy"):
        module.create_academic_aliases(
            registry.root, registry.source
        )

    registry.client.set_registered_model_alias.assert_not_called()


def test_reject_unexpected_recommendation(registry):

    registry.result["comparison"][
        "academic_reference_recommendation"
    ] = CHALLENGER

    with pytest.raises(ValueError, match="promotion policy"):
        module.create_academic_aliases(
            registry.root, registry.source
        )


def test_reject_existing_alias(registry):

    registry.aliases[BASELINE]["champion"] = "1"

    with pytest.raises(ValueError, match="already exists"):
        module.create_academic_aliases(
            registry.root, registry.source
        )


def test_reject_incorrect_alias_resolution(registry):

    registry.client.get_model_version_by_alias.side_effect = None

    registry.client.get_model_version_by_alias.return_value = (
        SimpleNamespace(version="99", run_id="incorrect")
    )

    with pytest.raises(RuntimeError, match="resolution failed"):
        module.create_academic_aliases(
            registry.root, registry.source
        )


def test_reject_unexpected_alias_changes(registry):

    def unexpected_change(name, alias, version):
        registry.aliases[name][alias] = str(version)
        registry.aliases[name]["unexpected"] = "1"

    registry.client.set_registered_model_alias.side_effect = (
        unexpected_change
    )

    with pytest.raises(RuntimeError, match="Unexpected alias"):
        module.create_academic_aliases(
            registry.root, registry.source
        )


@pytest.mark.parametrize(
    "protected",
    ["source", "historical"],
)
def test_detect_protected_database_changes(registry, protected):

    def mutate(root, database):
        path = getattr(registry, protected)
        path.write_bytes(b"unexpected modification")
        return registry.result

    registry.assessment.side_effect = mutate

    with pytest.raises(RuntimeError, match="registry changed"):
        module.create_academic_aliases(
            registry.root, registry.source
        )


def test_reject_external_registry(registry):

    external = registry.root / "registry.db"
    external.write_bytes(b"external")

    with pytest.raises(ValueError, match="isolated"):
        module.create_academic_aliases(
            registry.root, external
        )

    registry.assessment.assert_not_called()
