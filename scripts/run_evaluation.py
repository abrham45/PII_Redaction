import json
import os
import sys
from typing import Dict, List

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config import RESULTS_DIR
from data.loader import (
    load_documents_from_excel,
    load_gold_annotations_from_docx,
    align_spans_for_doc,
)
from core.schema import Entity
from eval.evaluate import compute_metrics


def load_predictions(path: str) -> Dict[str, List[Entity]]:
    """
    Load predictions from results/predictions.jsonl into:
      { doc_id: [Entity, ...], ... }
    """
    pred_by_doc: Dict[str, List[Entity]] = {}

    if not os.path.exists(path):
        raise FileNotFoundError(f"Predictions file not found at: {path}")

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            doc_id = record["doc_id"]
            ents = [
                Entity(
                    doc_id=doc_id,
                    type=item["type"],
                    text=item["text"],
                    start=item.get("start"),
                    end=item.get("end"),
                    placeholder=item.get("placeholder"),
                )
                for item in record.get("entities", [])
            ]
            pred_by_doc[doc_id] = ents

    return pred_by_doc


def main():
    predictions_path = os.path.join(RESULTS_DIR, "predictions.jsonl")
    metrics_path = os.path.join(RESULTS_DIR, "metrics.json")

    # 1) Load predictions
    pred_by_doc = load_predictions(predictions_path)

    # 2) Load documents + gold entities
    docs = load_documents_from_excel()
    gold_raw = load_gold_annotations_from_docx()

    # 3) Align gold entity texts to spans in the actual document text
    gold_by_doc: Dict[str, List[Entity]] = {}
    for doc_id, gold_ents in gold_raw.items():
        doc = docs.get(doc_id)
        if not doc:
            continue
        gold_by_doc[doc_id] = align_spans_for_doc(doc, gold_ents)

    # 4) Compute metrics
    metrics = compute_metrics(gold_by_doc, pred_by_doc)

    # 5) Save metrics JSON
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    # 6) Print a short summary to console
    print("=== Overall Metrics ===")
    print(json.dumps(metrics["overall"], indent=2))

    print("\n=== Per-Type Metrics ===")
    for t, vals in metrics["per_type"].items():
        print(f"{t}: precision={vals['precision']:.3f}, recall={vals['recall']:.3f}, f1={vals['f1']:.3f}")


if __name__ == "__main__":
    main()
