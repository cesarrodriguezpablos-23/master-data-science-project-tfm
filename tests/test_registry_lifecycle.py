"""Tests for controlled synthetic registry lifecycle transitions."""

from datetime import datetime
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import UUID

import pytest

from src import registry_lifecycle as lifecycle


@pytest.mark.parametrize("value, expected", [
    (1, "1"),
    (2, "2"),
    (100, "100"),
    ("1", "1"),
    ("25", "25"),
])
def test_valid_version_number(value, expected):

    assert lifecycle.validate_version_number(value) == expected


@pytest.mark.parametrize("value", [
    True,
    False,
    None,
    0,
    -1,
    1.5,
    1.0,
    "",
    "0",
    "-1",
    "+1",
    "01",
    "001",
    " 1",
    "1 ",
    "1.0",
    "abc",
    "1e2",
    "1_0",
    "??",
    "?",
    [],
    {},
])
def test_invalid_version_number(value):

    with pytest.raises(ValueError, match="Invalid version number"):
        lifecycle.validate_version_number(value)


@pytest.fixture
def registered_version():

    version = SimpleNamespace(
        name=lifecycle.MODEL_NAME,
        version="1",
        status="READY",
        tags=dict(lifecycle.REQUIRED_TAGS),
    )

    client = Mock()
    client.get_model_version.return_value = version

    return client, version


def test_valid_demo_version(registered_version):

    client, version = registered_version

    assert lifecycle.validate_demo_version(client, 1) is version

    client.get_model_version.assert_called_once_with(
        lifecycle.MODEL_NAME,
        "1",
    )


def test_invalid_demo_version_number(registered_version):

    client, _ = registered_version

    with pytest.raises(ValueError, match="Invalid version number"):
        lifecycle.validate_demo_version(client, True)

    client.get_model_version.assert_not_called()


def test_unexpected_registered_model(registered_version):

    client, version = registered_version
    version.name = "unexpected-model"

    with pytest.raises(ValueError, match="Unexpected registered model"):
        lifecycle.validate_demo_version(client, 1)


def test_unexpected_registered_version(registered_version):

    client, version = registered_version
    version.version = "2"

    with pytest.raises(ValueError, match="Unexpected registered version"):
        lifecycle.validate_demo_version(client, 1)


@pytest.mark.parametrize("status", [
    "PENDING_REGISTRATION",
    "FAILED_REGISTRATION",
    "UNKNOWN",
])
def test_demo_version_not_ready(registered_version, status):

    client, version = registered_version
    version.status = status

    with pytest.raises(ValueError, match="Model version is not ready"):
        lifecycle.validate_demo_version(client, 1)


@pytest.mark.parametrize("key", list(lifecycle.REQUIRED_TAGS))
@pytest.mark.parametrize("missing", [True, False])
def test_invalid_synthetic_governance(registered_version, key, missing):

    client, version = registered_version

    if missing:
        version.tags.pop(key)
    else:
        version.tags[key] = "invalid"

    with pytest.raises(
        ValueError,
        match=f"Invalid synthetic governance tag: {key}",
    ):
        lifecycle.validate_demo_version(client, 1)


@pytest.fixture
def registry_context(tmp_path, monkeypatch):

    monkeypatch.chdir(tmp_path)

    fallback = tmp_path / "fallback.db"
    fallback_uri = "sqlite:///" + fallback.as_posix()

    monkeypatch.setenv("MLFLOW_TRACKING_URI", fallback_uri)
    monkeypatch.setenv("MLFLOW_REGISTRY_URI", fallback_uri)

    root = tmp_path / "workspace"
    root.mkdir()

    original = root / "mlflow.db"
    original.write_bytes(b"protected synthetic original")

    sandbox = root / "mlartifacts/registry_maturity/lifecycle"
    sandbox.mkdir(parents=True)

    database = sandbox / "registry.db"
    database.write_bytes(b"synthetic isolated registry")

    versions = {
        str(number): SimpleNamespace(
            name=lifecycle.MODEL_NAME,
            version=str(number),
            status="READY",
            tags=dict(lifecycle.REQUIRED_TAGS),
        )
        for number in (1, 2, 3)
    }

    state = {
        "current": "1",
        "aliases": {lifecycle.LIFECYCLE_ALIAS: "1"},
    }

    client = Mock(spec_set=[
        "get_registered_model",
        "get_model_version",
        "get_model_version_by_alias",
        "set_registered_model_alias",
    ])

    client.get_registered_model.side_effect = (
        lambda name: SimpleNamespace(
            aliases=dict(state["aliases"])
        )
    )

    client.get_model_version.side_effect = (
        lambda name, version: versions[version]
    )

    client.get_model_version_by_alias.side_effect = (
        lambda name, alias: versions[state["current"]]
    )

    def update_alias(name, alias, version):

        assert name == lifecycle.MODEL_NAME
        assert alias == lifecycle.LIFECYCLE_ALIAS

        state["current"] = str(version)
        state["aliases"][alias] = str(version)

    client.set_registered_model_alias.side_effect = update_alias

    constructor = Mock(return_value=client)

    monkeypatch.setattr(
        lifecycle,
        "MlflowClient",
        constructor,
    )

    return SimpleNamespace(
        root=root,
        original=original,
        database=database,
        client=client,
        constructor=constructor,
        versions=versions,
        state=state,
    )


def transition(context, **overrides):

    arguments = {
        "root": context.root,
        "database": context.database,
        "expected_current": 1,
        "target_version": 2,
        "action": "promote",
        "reason": "Controlled synthetic promotion",
        "manual_approval": True,
    }

    arguments.update(overrides)

    return lifecycle.transition_version(**arguments)


@pytest.mark.parametrize("approval", [
    False,
    None,
    0,
    1,
    "true",
    "yes",
])
def test_explicit_manual_approval_required(registry_context, approval):

    with pytest.raises(PermissionError, match="Explicit manual approval"):
        transition(registry_context, manual_approval=approval)

    registry_context.constructor.assert_not_called()


@pytest.mark.parametrize("action", [
    "deploy",
    "delete",
    "PROMOTE",
    "",
    None,
])
def test_unsupported_action(registry_context, action):

    with pytest.raises(ValueError, match="Unsupported lifecycle action"):
        transition(registry_context, action=action)

    registry_context.constructor.assert_not_called()


@pytest.mark.parametrize("reason", [None, 123, True, [], {}])
def test_reason_must_be_string(registry_context, reason):

    with pytest.raises(ValueError, match="Reason must be a string"):
        transition(registry_context, reason=reason)

    registry_context.constructor.assert_not_called()


@pytest.mark.parametrize("reason", ["", "   ", "x" * 501])
def test_invalid_transition_reason(registry_context, reason):

    with pytest.raises(ValueError, match="Invalid transition reason"):
        transition(registry_context, reason=reason)

    registry_context.constructor.assert_not_called()


@pytest.mark.parametrize("field", [
    "expected_current",
    "target_version",
])
def test_invalid_transition_version(registry_context, field):

    with pytest.raises(ValueError, match="Invalid version number"):
        transition(registry_context, **{field: "01"})

    registry_context.constructor.assert_not_called()


@pytest.mark.parametrize("action", ["promote", "rollback"])
def test_noop_transition(registry_context, action):

    with pytest.raises(ValueError, match="Version transition is a no-op"):
        transition(
            registry_context,
            action=action,
            target_version=1,
        )

    registry_context.constructor.assert_not_called()


def test_promotion_requires_newer_version(registry_context):

    with pytest.raises(ValueError, match="Promotion requires a newer version"):
        transition(
            registry_context,
            expected_current=2,
            target_version=1,
        )

    registry_context.constructor.assert_not_called()


def test_rollback_requires_older_version(registry_context):

    with pytest.raises(ValueError, match="Rollback requires an older version"):
        transition(registry_context, action="rollback")

    registry_context.constructor.assert_not_called()


def test_original_registry_rejected(registry_context):

    with pytest.raises(ValueError, match="Registry must be isolated"):
        transition(
            registry_context,
            database=registry_context.original,
        )

    registry_context.constructor.assert_not_called()


@pytest.mark.parametrize("aliases", [
    {},
    {"production": "1"},
    {"academic_demo": "1", "production": "1"},
])
def test_unexpected_aliases(registry_context, aliases):

    registry_context.state["aliases"] = aliases

    with pytest.raises(ValueError, match="Unexpected aliases"):
        transition(registry_context)

    registry_context.client.set_registered_model_alias.assert_not_called()


@pytest.mark.parametrize("version", ["1", "2"])
def test_unready_transition_version(registry_context, version):

    registry_context.versions[version].status = "FAILED_REGISTRATION"

    with pytest.raises(ValueError, match="Model version is not ready"):
        transition(registry_context)

    registry_context.client.set_registered_model_alias.assert_not_called()


def test_stale_current_version(registry_context):

    registry_context.state["current"] = "2"

    with pytest.raises(RuntimeError, match="Current alias differs"):
        transition(registry_context)

    registry_context.client.set_registered_model_alias.assert_not_called()


def test_original_mutation_before_transition(registry_context):

    def resolve_alias(*args):

        registry_context.original.write_bytes(
            b"modified temporary original"
        )

        return registry_context.versions["1"]

    registry_context.client.get_model_version_by_alias.side_effect = (
        resolve_alias
    )

    with pytest.raises(RuntimeError, match="Original registry changed"):
        transition(registry_context)

    registry_context.client.set_registered_model_alias.assert_not_called()


def test_alias_transition_verification_failure(registry_context):

    registry_context.client.set_registered_model_alias.side_effect = None

    with pytest.raises(RuntimeError, match="Alias transition verification failed"):
        transition(registry_context)

    registry_context.client.set_registered_model_alias.assert_called_once()


def test_original_mutation_after_transition(registry_context):

    def update_alias(*args):

        registry_context.state["current"] = "2"

        registry_context.original.write_bytes(
            b"modified temporary original"
        )

    registry_context.client.set_registered_model_alias.side_effect = (
        update_alias
    )

    with pytest.raises(RuntimeError, match="Original registry changed"):
        transition(registry_context)

    registry_context.client.set_registered_model_alias.assert_called_once()


def test_successful_manual_promotion(registry_context):

    original = registry_context.original.read_bytes()
    database = registry_context.database.read_bytes()

    result = transition(
        registry_context,
        reason="  Controlled synthetic promotion  ",
    )

    assert result["action"] == "promote"
    assert result["previous_version"] == "1"
    assert result["target_version"] == "2"
    assert result["resolved_version"] == "2"
    assert result["reason"] == "Controlled synthetic promotion"

    assert result["policy_version"] == lifecycle.POLICY_VERSION
    assert result["purpose"] == "synthetic_lifecycle_test"
    assert result["model_name"] == lifecycle.MODEL_NAME
    assert result["alias"] == lifecycle.LIFECYCLE_ALIAS

    assert UUID(result["event_id"]).hex == result["event_id"]

    timestamp = datetime.fromisoformat(result["timestamp_utc"])
    assert timestamp.utcoffset().total_seconds() == 0

    assert result["manual_approval"] is True
    assert result["synthetic_only"] is True
    assert result["transition_verified"] is True
    assert result["original_registry_unchanged"] is True

    assert result["automatic_promotion_allowed"] is False
    assert result["production_promotion_allowed"] is False
    assert result["deployment_approved"] is False
    assert result["automated_hiring_allowed"] is False
    assert result["deployment_decision"] == "NO-GO"

    registry_context.client.set_registered_model_alias.assert_called_once_with(
        lifecycle.MODEL_NAME,
        lifecycle.LIFECYCLE_ALIAS,
        "2",
    )

    uri = "sqlite:///" + registry_context.database.as_posix()

    registry_context.constructor.assert_called_once_with(
        tracking_uri=uri,
        registry_uri=uri,
    )

    assert registry_context.state["current"] == "2"
    assert registry_context.original.read_bytes() == original
    assert registry_context.database.read_bytes() == database


def test_successful_manual_rollback(registry_context):

    registry_context.state["current"] = "2"
    registry_context.state["aliases"][lifecycle.LIFECYCLE_ALIAS] = "2"

    result = transition(
        registry_context,
        expected_current=2,
        target_version=1,
        action="rollback",
        reason="Restore previous synthetic version",
    )

    assert result["action"] == "rollback"
    assert result["previous_version"] == "2"
    assert result["target_version"] == "1"
    assert result["resolved_version"] == "1"
    assert result["deployment_decision"] == "NO-GO"
    assert registry_context.state["current"] == "1"


def test_complete_promotion_rollback_cycle(registry_context):

    promotion = transition(registry_context)

    rollback = transition(
        registry_context,
        expected_current=2,
        target_version=1,
        action="rollback",
    )

    assert promotion["resolved_version"] == "2"
    assert rollback["resolved_version"] == "1"
    assert promotion["event_id"] != rollback["event_id"]

    assert registry_context.state["current"] == "1"
    assert registry_context.client.set_registered_model_alias.call_count == 2


def test_maximum_reason_length(registry_context):

    result = transition(registry_context, reason="x" * 500)

    assert len(result["reason"]) == 500


def test_manual_approval_default_is_denied(registry_context):

    with pytest.raises(PermissionError, match="Explicit manual approval"):
        lifecycle.transition_version(
            registry_context.root,
            registry_context.database,
            1,
            2,
            "promote",
            "Synthetic transition",
        )

    registry_context.constructor.assert_not_called()
