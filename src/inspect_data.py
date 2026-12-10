"""Inspeccion inicial del dataset JTH - SmartRecruit AI."""


import pandas as pd


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()
BRONZE = ROOT / "data" / "bronze"

FILES = [
    "candidates.csv",
    "jobs.csv",
    "history.csv",
]


def inspect_dataset():

    for filename in FILES:

        path = BRONZE / filename
        df = pd.read_csv(path, low_memory=False)

        print("\n" + "=" * 80)
        print(f"ARCHIVO: {filename}")
        print("=" * 80)

        print(f"Filas: {len(df):,}")
        print(f"Columnas: {len(df.columns)}")
        print(f"Duplicados completos: {df.duplicated().sum():,}")

        print(
            f"Memoria: "
            f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
        )

        summary = pd.DataFrame({
            "tipo": df.dtypes.astype(str),
            "nulos": df.isna().sum(),
            "nulos_pct": (df.isna().mean() * 100).round(2),
            "valores_unicos": df.nunique(dropna=True),
        })

        print("\nDICCIONARIO TECNICO DE VARIABLES:")
        print(summary.to_string())

        print("\nCOLUMNAS DISPONIBLES:")
        print(df.columns.tolist())

    print("\n" + "=" * 80)
    print("INSPECCION COMPLETADA")
    print("=" * 80)


if __name__ == "__main__":
    inspect_dataset()
