from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.preprocessing import StandardScaler

from xgboost import XGBClassifier

if __package__:
    from .split_data import (
        NUMERIC_FEATURES,
        CATEGORICAL_FEATURES,
    )
else:
    from split_data import (
        NUMERIC_FEATURES,
        CATEGORICAL_FEATURES,
    )


RANDOM_STATE = 42


def build_preprocessor():

    numeric_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="median",
                    keep_empty_features=True,
                ),
            ),
            (
                "scaler",
                StandardScaler(),
            ),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="most_frequent",
                ),
            ),
            (
                "encoder",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False,
                ),
            ),
        ]
    )

    return ColumnTransformer(
        transformers=[
            (
                "numeric",
                numeric_pipeline,
                NUMERIC_FEATURES,
            ),
            (
                "categorical",
                categorical_pipeline,
                CATEGORICAL_FEATURES,
            ),
        ],
        remainder="drop",
    )


def build_models():

    return {
        "dummy": DummyClassifier(
            strategy="prior",
            random_state=RANDOM_STATE,
        ),

        "logistic_regression": LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),

        "random_forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=8,
            min_samples_leaf=10,
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=-1,
        ),

        "xgboost": XGBClassifier(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=1.0,
            objective="binary:logistic",
            eval_metric="logloss",
            random_state=RANDOM_STATE,
            n_jobs=-1,
            verbosity=0,
        ),
    }


def build_pipeline(model_name):

    models = build_models()

    if model_name not in models:
        raise ValueError(
            f"Modelo no reconocido: {model_name}"
        )

    return Pipeline(
        steps=[
            (
                "preprocessor",
                build_preprocessor(),
            ),
            (
                "model",
                models[model_name],
            ),
        ]
    )


if __name__ == "__main__":

    print("=" * 70)
    print("SMARTRECRUIT AI - PIPELINE DE MODELOS")
    print("=" * 70)

    print("\nVariables numericas:")

    for feature in NUMERIC_FEATURES:
        print(f" - {feature}")

    print("\nVariables categoricas:")

    for feature in CATEGORICAL_FEATURES:
        print(f" - {feature}")

    print("\nModelos disponibles:")

    for name in build_models():

        pipeline = build_pipeline(name)

        print(f"\n[OK] {name}")
        print(pipeline.named_steps["model"])

    print("\n[OK] Preprocesamiento modular")
    print("[OK] Imputacion de valores ausentes")
    print("[OK] Codificacion de variables categoricas")
    print("[OK] Semilla reproducible: 42")
    print("[OK] Cuatro pipelines construidos")

    print("\n" + "=" * 70)
    print("PIPELINE COMPLETADO")
    print("=" * 70)
