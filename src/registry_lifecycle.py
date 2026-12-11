"""Manual version transitions for synthetic registry demonstrations."""

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from mlflow.tracking import MlflowClient

from src.promotion_policy import (
    sha256_file,
    validate_registry_location,
)


MODEL_NAME = "SmartRecruit_AI_SyntheticLifecycle"

LIFECYCLE_ALIAS = "academic_demo"

POLICY_VERSION = "1.0.0"

REQUIRED_TAGS = {
    "purpose": "synthetic_lifecycle_test",
    "synthetic_only": "true",
    "deployment_approved": "false",
    "production_promotion_allowed": "false",
    "automated_hiring_allowed": "false",
}


def validate_version_number(value):

    if isinstance(value, bool):
        raise ValueError("Invalid version number.")

    value = str(value)

    if not value.isascii() or not value.isdecimal():
        raise ValueError("Invalid version number.")

    if int(value) <= 0 or str(int(value)) != value:
        raise ValueError("Invalid version number.")

    return value


def validate_demo_version(client, version):

    version = validate_version_number(version)

    registered = client.get_model_version(
        MODEL_NAME,
        version,
    )

    if registered.name != MODEL_NAME:
        raise ValueError("Unexpected registered model.")

    if str(registered.version) != version:
        raise ValueError("Unexpected registered version.")

    if registered.status != "READY":
        raise ValueError("Model version is not ready.")

    for key, value in REQUIRED_TAGS.items():

        if registered.tags.get(key) != value:
            raise ValueError(
                f"Invalid synthetic governance tag: {key}"
            )

    return registered


def transition_version(
    root,
    database,
    expected_current,
    target_version,
    action,
    reason,
    manual_approval=False,
):

    if manual_approval is not True:
        raise PermissionError(
            "Explicit manual approval is required."
        )

    if action not in {"promote", "rollback"}:
        raise ValueError("Unsupported lifecycle action.")

    if not isinstance(reason, str):
        raise ValueError("Reason must be a string.")

    reason = reason.strip()

    if not reason or len(reason) > 500:
        raise ValueError("Invalid transition reason.")

    current = validate_version_number(
        expected_current
    )

    target = validate_version_number(
        target_version
    )

    if current == target:
        raise ValueError("Version transition is a no-op.")

    if action == "promote" and int(target) <= int(current):
        raise ValueError(
            "Promotion requires a newer version."
        )

    if action == "rollback" and int(target) >= int(current):
        raise ValueError(
            "Rollback requires an older version."
        )

    root = Path(root).resolve()

    database = validate_registry_location(
        root,
        database,
    )

    original = root / "mlflow.db"

    original_digest = sha256_file(original)

    uri = "sqlite:///" + database.as_posix()

    client = MlflowClient(
        tracking_uri=uri,
        registry_uri=uri,
    )

    registered_model = client.get_registered_model(
        MODEL_NAME
    )

    if set(registered_model.aliases) != {
        LIFECYCLE_ALIAS
    }:
        raise ValueError(
            "Unexpected aliases in synthetic registry."
        )

    validate_demo_version(client, current)
    validate_demo_version(client, target)

    resolved = client.get_model_version_by_alias(
        MODEL_NAME,
        LIFECYCLE_ALIAS,
    )

    if str(resolved.version) != current:
        raise RuntimeError(
            "Current alias differs from expected version."
        )

    if sha256_file(original) != original_digest:
        raise RuntimeError("Original registry changed.")

    event_id = uuid4().hex

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    client.set_registered_model_alias(
        MODEL_NAME,
        LIFECYCLE_ALIAS,
        target,
    )

    updated = client.get_model_version_by_alias(
        MODEL_NAME,
        LIFECYCLE_ALIAS,
    )

    if str(updated.version) != target:
        raise RuntimeError(
            "Alias transition verification failed."
        )

    if sha256_file(original) != original_digest:
        raise RuntimeError("Original registry changed.")

    return {
        "event_id": event_id,
        "timestamp_utc": timestamp,
        "policy_version": POLICY_VERSION,
        "purpose": "synthetic_lifecycle_test",
        "model_name": MODEL_NAME,
        "alias": LIFECYCLE_ALIAS,
        "action": action,
        "previous_version": current,
        "target_version": target,
        "resolved_version": str(updated.version),
        "reason": reason,
        "manual_approval": True,
        "synthetic_only": True,
        "transition_verified": True,
        "original_registry_unchanged": True,
        "automatic_promotion_allowed": False,
        "production_promotion_allowed": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "automated_hiring_allowed": False,
    }
