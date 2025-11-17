# scripts/print_errors.py

import os
import sys
from typing import Dict, List

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config import RESULTS_DIR
from core.schema import Entity
from data.loader import (
    load_documents_from_excel,
    load_gold_annotations_from_docx,
    align_spans_for_doc,
)
from eval.matching import match_entities


def load_predictions(path: str) -> Dict[str, List[Entity]]:
    """
    Load predictions from results/predictions.jsonl into:
      { doc_id: [Entity, ...], ... }
    """
    import json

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


def pretty(e: Entity) -> str:
    return f"{e.type:<16} | {e.text:<45} | span=({e.start},{e.end})"


def main():
    predictions_path = os.path.join(RESULTS_DIR, "predictions.jsonl")

    # 1) Load predictions
    pred_by_doc = load_predictions(predictions_path)

    # 2) Load documents + gold entities (same as run_evaluation)
    docs = load_documents_from_excel()
    gold_raw = load_gold_annotations_from_docx()

    # 3) Align gold spans to cleaned text
    gold_by_doc: Dict[str, List[Entity]] = {}
    for doc_id, gold_ents in gold_raw.items():
        doc = docs.get(doc_id)
        if not doc:
            continue
        gold_by_doc[doc_id] = align_spans_for_doc(doc, gold_ents)

    print("\n==============================")
    print("      ERROR ANALYSIS          ")
    print("==============================\n")

    # 4) For each document: compute TP, FP, FN and print
    for doc_id, gold_ents in gold_by_doc.items():
        print(f"\n===== Document: {doc_id} =====\n")

        pred_ents = pred_by_doc.get(doc_id, [])

        tp, fp, fn = match_entities(gold_ents, pred_ents)

        # TRUE POSITIVES
        print(">>> TRUE POSITIVES (matched entities):")
        if not tp:
            print("  None")
        else:
            for p in tp:
                print("  TP:", pretty(p))

        # FALSE POSITIVES
        print("\n>>> FALSE POSITIVES (predicted but no matching gold):")
        if not fp:
            print("  None")
        else:
            for p in fp:
                print("  FP:", pretty(p))

        # FALSE NEGATIVES
        print("\n>>> FALSE NEGATIVES (gold entities that were missed):")
        if not fn:
            print("  None")
        else:
            for g in fn:
                print("  FN:", pretty(g))

        print("\n--------------------------------------")

    print("\nDone. Scroll up to inspect FP/FN patterns.\n")


if __name__ == "__main__":
    main()
