"""Create an isolated academic champion/challenger registry."""

import sqlite3
from pathlib import Path
from uuid import uuid4

from mlflow.tracking import MlflowClient

from src.promotion_policy import (
    assess_promotion,
    alias_snapshot,
    sha256_file,
    validate_registry_location,
)


def create_academic_aliases(root, source):

    root = Path(root).resolve()
    source = validate_registry_location(root, source)

    historical = root / "mlflow.db"
    historical_hash = sha256_file(historical)

    destination = (
        root
        / "mlartifacts/registry_maturity"
        / ("academic_aliases_" + uuid4().hex)
    )

    destination.mkdir(exist_ok=False)
    database = destination / "registry.db"

    source_hash = sha256_file(source)

    with sqlite3.connect(
        source.as_uri() + "?mode=ro",
        uri=True,
    ) as original:
        with sqlite3.connect(database) as copied:
            original.backup(copied)

    result = assess_promotion(root, database)

    if (
        result["deployment_decision"] != "NO-GO"
        or result["production_promotion_allowed"] is not False
        or result["academic_promotion_decision"] != "REJECTED"
        or result["comparison"][
            "academic_reference_recommendation"
        ] != result["baseline"]["name"]
    ):
        raise ValueError("Unexpected academic promotion policy.")

    uri = "sqlite:///" + database.as_posix()

    client = MlflowClient(
        tracking_uri=uri,
        registry_uri=uri,
    )

    expected = alias_snapshot(client)

    for alias, model in (
        ("champion", result["baseline"]),
        ("challenger", result["challenger"]),
    ):

        if alias in expected[model["name"]]:
            raise ValueError("Academic alias already exists.")

        client.set_registered_model_alias(
            model["name"],
            alias,
            model["version"],
        )

        resolved = client.get_model_version_by_alias(
            model["name"],
            alias,
        )

        if (
            str(resolved.version) != model["version"]
            or resolved.run_id != model["run_id"]
        ):
            raise RuntimeError("Academic alias resolution failed.")

        expected[model["name"]][alias] = model["version"]

    actual = alias_snapshot(client)

    if actual != expected:
        raise RuntimeError("Unexpected alias changes.")

    if sha256_file(source) != source_hash:
        raise RuntimeError("Source registry changed.")

    if sha256_file(historical) != historical_hash:
        raise RuntimeError("Historical registry changed.")

    return {
        "policy_version": "1.0.0",
        "purpose": "academic_research",
        "registry": str(database.relative_to(root)),
        "champion": result["baseline"]["name"],
        "challenger": result["challenger"]["name"],
        "aliases": actual,
        "academic_promotion_decision": "REJECTED",
        "deployment_decision": "NO-GO",
        "deployment_approved": False,
        "automatic_promotion_allowed": False,
        "production_promotion_allowed": False,
        "human_review_required": True,
        "source_registry_unchanged": True,
        "historical_registry_unchanged": True,
    }
