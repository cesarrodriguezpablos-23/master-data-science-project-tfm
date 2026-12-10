
import pandas as pd

if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


path = resolve_workspace() / "data/gold/development_processes.parquet"

df = pd.read_parquet(path)

df["first_observed_date"] = pd.to_datetime(
    df["first_observed_date"]
)

df["label_available_date"] = pd.to_datetime(
    df["label_available_date"]
)

print("=" * 70)
print("SMARTRECRUIT AI - AUDITORIA PRE-MODELLING")
print("=" * 70)

print("\n1. DIMENSIONES")
print(df.shape)

print("\n2. TIPOS DE VARIABLES")
print(df.dtypes.to_string())

print("\n3. DISTRIBUCION TEMPORAL")

annual = pd.crosstab(
    df["first_observed_date"].dt.year,
    df["target"]
)

annual["total"] = annual.sum(axis=1)

annual["positive_rate"] = (
    annual[1] / annual["total"] * 100
).round(2)

print(annual.to_string())

print("\n4. PARTICIONES PROPUESTAS")

validation_start = pd.Timestamp("2024-01-01")
test_start = pd.Timestamp("2025-01-01")

train = df.loc[
    (df["first_observed_date"] < validation_start)
    & (df["label_available_date"] < validation_start)
].copy()

validation = df.loc[
    (df["first_observed_date"] >= validation_start)
    & (df["first_observed_date"] < test_start)
    & (df["label_available_date"] < test_start)
].copy()

test = df.loc[
    df["first_observed_date"] >= test_start
].copy()

partitions = {
    "train": train,
    "validation": validation,
    "test": test,
}

for name, part in partitions.items():

    print(f"\nParticion: {name}")
    print(f"Registros: {len(part)}")
    print(f"Positivos: {int(part['target'].sum())}")
    print(f"Negativos: {int((part['target'] == 0).sum())}")
    print(f"Tasa positiva: {part['target'].mean() * 100:.2f}%")
    print(f"Candidatos unicos: {part['candidate_id'].nunique()}")
    print(f"Ofertas unicas: {part['job_id'].nunique()}")

print("\n5. REGISTROS EXCLUIDOS POR CORTE TEMPORAL")

print(
    len(df) - sum(
        len(part) for part in partitions.values()
    )
)

print("\n6. SOLAPAMIENTO ENTRE PARTICIONES")

comparisons = [
    ("train", "validation"),
    ("train", "test"),
    ("validation", "test"),
]

for left, right in comparisons:

    a = partitions[left]
    b = partitions[right]

    candidates = set(a["candidate_id"]) & set(b["candidate_id"])

    jobs = set(a["job_id"]) & set(b["job_id"])

    pairs_a = set(zip(a["candidate_id"], a["job_id"]))
    pairs_b = set(zip(b["candidate_id"], b["job_id"]))

    print(f"\n{left} vs {right}")
    print(f"Candidatos compartidos: {len(candidates)}")
    print(f"Ofertas compartidas: {len(jobs)}")
    print(f"Pares compartidos: {len(pairs_a & pairs_b)}")

print("\n7. ESTADISTICAS DE VARIABLES NUMERICAS")

features = [
    "required_skills_count",
    "required_hard_skills_count",
    "required_programming_count",
    "required_tools_count",
    "required_experience_years",
    "expertise_count",
    "job_age_days",
]

print(df[features].describe().round(2).to_string())

print("\n8. TIPOS DE CONTRATO")
print(df["contract_type"].value_counts(dropna=False))

print("\n" + "=" * 70)
print("AUDITORIA PRE-MODELLING COMPLETADA")
print("=" * 70)
