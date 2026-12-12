"""Evaluate documentary evidence against synthetic CV annotations."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.recruitment.pdf_reader import read_resume
from src.recruitment.evidence import find_evidence
from src.recruitment.talent_analysis import filter_documentary_results


DATASET = ROOT / "docs" / "evaluacion_documental"
OUTPUT = ROOT / "reports" / "metrics"

if "--holdout" in sys.argv:
    DATASET = DATASET / "holdout"
    OUTPUT = OUTPUT / "documentary_holdout"

POSITIVE = {
    "experiencia_documentada",
    "competencia_declarada",
}


def divide(numerator, denominator):
    return numerator / denominator if denominator else 0.0


def main():
    truth = json.loads(
        (DATASET / "ground_truth.json").read_text(
            encoding="utf-8-sig"
        )
    )

    requirements = truth["requirements"]

    tp = fp = tn = fn = 0

    page_tp = page_fp = page_fn = 0

    exact_pages = 0
    detected_positive = 0

    details = []
    errors = []
    documents = []

    for case in truth["documents"]:

        path = DATASET / "cvs" / case["filename"]

        document = read_resume(
            path.name,
            path.read_bytes(),
        )

        evidence = find_evidence(
            document,
            requirements,
        )

        expected_count = 0
        predicted_count = 0
        profile_requirements = []

        for term in requirements:

            expected = case["requirements"][term]
            expected_positive = expected["positive"]
            expected_pages = set(expected["pages"])

            references = [
                item for item in evidence
                if item.requirement == term
            ]

            positive_references = [
                item for item in references
                if item.classification in POSITIVE
            ]

            predicted = bool(positive_references)

            predicted_pages = {
                item.page
                for item in positive_references
            }

            expected_count += int(expected_positive)
            predicted_count += int(predicted)

            if expected_positive and predicted:
                tp += 1
                outcome = "TP"

            elif not expected_positive and predicted:
                fp += 1
                outcome = "FP"

            elif expected_positive and not predicted:
                fn += 1
                outcome = "FN"

            else:
                tn += 1
                outcome = "TN"

            page_tp += len(
                expected_pages & predicted_pages
            )

            page_fp += len(
                predicted_pages - expected_pages
            )

            page_fn += len(
                expected_pages - predicted_pages
            )

            if expected_positive and predicted:
                detected_positive += 1

                if expected_pages == predicted_pages:
                    exact_pages += 1

            serialized = [
                {
                    "term": item.requirement,
                    "page": item.page,
                    "excerpt": item.excerpt,
                    "classification": item.classification,
                }
                for item in references
            ]

            row = {
                "document": case["id"],
                "requirement": term,
                "expected": expected_positive,
                "predicted": predicted,
                "outcome": outcome,
                "expected_pages": sorted(expected_pages),
                "predicted_pages": sorted(predicted_pages),
                "references": serialized,
            }

            details.append(row)

            if (
                outcome in {"FP", "FN"}
                or expected_pages != predicted_pages
            ):
                errors.append(row)

            profile_requirements.append({
                "requirement": term,
                "references": serialized,
            })

        profile = {
            "display_name": case["id"],
            "requirements": profile_requirements,
        }

        filtered = filter_documentary_results(
            {"results": [profile]},
            requirements,
            minimum_coverage=70,
        )

        expected_coverage = (
            100 * expected_count / len(requirements)
        )

        predicted_coverage = (
            100 * predicted_count / len(requirements)
        )

        documents.append({
            "document": case["id"],
            "scenario": case["scenario"],
            "expected_coverage": expected_coverage,
            "predicted_coverage": predicted_coverage,
            "expected_inclusion": expected_coverage >= 70,
            "actual_inclusion": bool(filtered),
            "correct_filter": (
                bool(filtered) == (expected_coverage >= 70)
            ),
        })

        print(
            f"{case['id']} | "
            f"Esperado: {expected_coverage:.0f}% | "
            f"Detectado: {predicted_coverage:.0f}% | "
            f"{'INCLUIDO' if filtered else 'EXCLUIDO'}"
        )

    precision = divide(tp, tp + fp)
    recall = divide(tp, tp + fn)
    f1 = divide(2 * precision * recall, precision + recall)
    accuracy = divide(tp + tn, tp + tn + fp + fn)

    page_precision = divide(page_tp, page_tp + page_fp)
    page_recall = divide(page_tp, page_tp + page_fn)

    metrics = {
        "documents": len(documents),
        "evaluated_pairs": len(details),
        "confusion_matrix": {
            "true_positives": tp,
            "false_positives": fp,
            "true_negatives": tn,
            "false_negatives": fn,
        },
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": accuracy,
        "page_precision": page_precision,
        "page_recall": page_recall,
        "exact_page_match_on_true_positives": divide(
            exact_pages, detected_positive
        ),
        "filter_accuracy": divide(
            sum(item["correct_filter"] for item in documents),
            len(documents),
        ),
        "threshold": 70,
        "search_mode": "contextual_terms_with_controlled_alias_expansion",
        "results_by_document": documents,
    }

    OUTPUT.mkdir(parents=True, exist_ok=True)

    for filename, payload in [
        ("documentary_evaluation.json", metrics),
        ("documentary_errors.json", errors),
        ("documentary_details.json", details),
    ]:
        (OUTPUT / filename).write_text(
            json.dumps(
                payload,
                indent=2,
                ensure_ascii=False,
            ) + "\n",
            encoding="utf-8",
        )

    print("\n========== RESULTADOS ==========")
    print(f"Combinaciones evaluadas: {len(details)}")
    print(f"Verdaderos positivos: {tp}")
    print(f"Falsos positivos: {fp}")
    print(f"Verdaderos negativos: {tn}")
    print(f"Falsos negativos: {fn}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall: {recall:.2%}")
    print(f"F1-score: {f1:.2%}")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"Precision de paginas: {page_precision:.2%}")
    print(f"Recall de paginas: {page_recall:.2%}")

    print(
        "Coincidencia exacta de paginas en VP: "
        f"{metrics['exact_page_match_on_true_positives']:.2%}"
    )

    print(
        "Exactitud del filtro: "
        f"{metrics['filter_accuracy']:.2%}"
    )

    print("\n========== ANALISIS DE ERRORES ==========")

    for error in errors:
        print(
            f"{error['document']} | "
            f"{error['requirement']} | "
            f"{error['outcome']} | "
            f"Esperado: {error['expected']} | "
            f"Detectado: {error['predicted']}"
        )

    print("\nInformes JSON guardados correctamente.")


if __name__ == "__main__":
    main()
