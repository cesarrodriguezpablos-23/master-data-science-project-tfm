"""Isolated academic training with dataset lineage."""

import argparse
from uuid import uuid4

import mlflow
from mlflow.tracking import MlflowClient

from src.paths import resolve_workspace
from src.training_lineage import sha256_file


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--stage",
        choices=["initial", "tuning"],
        required=True,
    )

    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run a reduced academic validation.",
    )

    args = parser.parse_args()

    root = resolve_workspace()

    protected_database = root / "mlflow.db"

    original_hash = (
        sha256_file(protected_database)
        if protected_database.is_file()
        else None
    )

    output_dir = (
        root
        / "mlartifacts"
        / "training_lineage"
        / uuid4().hex
    ).resolve()

    output_dir.mkdir(parents=True, exist_ok=False)

    database = output_dir / "training_lineage.db"

    tracking_uri = "sqlite:///" + database.as_posix()

    if mlflow.active_run() is not None:
        raise RuntimeError("Unexpected active run.")

    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_registry_uri(tracking_uri)

    client = MlflowClient(
        tracking_uri=tracking_uri,
        registry_uri=tracking_uri,
    )

    experiment_id = client.create_experiment(
        "SmartRecruit_Academic_Training",
        artifact_location=(
            output_dir / "artifacts"
        ).as_uri(),
    )

    tracking = {
        "uri": tracking_uri,
        "experiment_id": experiment_id,
        "output_dir": output_dir,
    }

    try:

        if args.stage == "initial":

            from src import train_models

            if args.smoke:
                train_models.EXPERIMENTS = {
                    "B": "2024-07-01"
                }

            train_models.main(tracking=tracking)

        else:

            from src import tune_models

            if args.smoke:
                tune_models.PARAMETER_GRIDS = {
                    "logistic_regression": {
                        "model__C": [1.0],
                        "model__class_weight": [None],
                    }
                }

            tune_models.main(tracking=tracking)

        runs = client.search_runs([experiment_id])

        expected_runs = (
            (4 if args.smoke else 8)
            if args.stage == "initial"
            else (1 if args.smoke else 50)
        )

        assert len(runs) == expected_runs

        for run in runs:

            assert run.info.status == "FINISHED"

            assert len(
                run.data.params["dataset_sha256"]
            ) == 64

            assert run.data.tags["governance"] == "NO-GO"

            assert (
                run.data.tags["production_approved"]
                == "false"
            )

            for folder in (
                "lineage",
                "model",
                "reports",
            ):
                assert client.list_artifacts(
                    run.info.run_id,
                    folder,
                )

        assert not client.search_registered_models()

        print("\n=== TRAINING LINEAGE VALIDATION ===")
        print("Stage:", args.stage)
        print("Reduced validation:", args.smoke)
        print("Expected runs:", expected_runs)
        print("Finished runs:", len(runs))
        print("Dataset fingerprints: PASS")
        print("Training artifacts: PASS")
        print("Production promotion: NO")
        print("Output:", output_dir)

    finally:

        if original_hash is not None:
            assert (
                sha256_file(protected_database)
                == original_hash
            )

        print("Historical database integrity: PASS")

    print("\nISOLATED TRAINING: PASS")


if __name__ == "__main__":
    main()
