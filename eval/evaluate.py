from typing import Dict, List
from collections import defaultdict

from core.schema import Entity
from eval.matching import match_entities


def compute_metrics(
    gold_by_doc: Dict[str, List[Entity]],
    pred_by_doc: Dict[str, List[Entity]],
) -> Dict:
    tp_counts = defaultdict(int)
    fp_counts = defaultdict(int)
    fn_counts = defaultdict(int)

    # Match per document
    for doc_id, gold_ents in gold_by_doc.items():
        pred_ents = pred_by_doc.get(doc_id, [])
        tp, fp, fn = match_entities(gold_ents, pred_ents)

        for e in tp:
            tp_counts[e.type] += 1
        for e in fp:
            fp_counts[e.type] += 1
        for e in fn:
            fn_counts[e.type] += 1

    def safe_div(a: int, b: int) -> float:
        return a / b if b else 0.0

    per_type = {}
    all_types = set(list(tp_counts.keys()) + list(fp_counts.keys()) + list(fn_counts.keys()))

    total_tp = sum(tp_counts.values())
    total_fp = sum(fp_counts.values())
    total_fn = sum(fn_counts.values())

    for t in sorted(all_types):
        tp = tp_counts[t]
        fp = fp_counts[t]
        fn = fn_counts[t]

        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)
        f1 = safe_div(2 * precision * recall, precision + recall) if (precision + recall) > 0 else 0.0

        per_type[t] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }

    overall_precision = safe_div(total_tp, total_tp + total_fp)
    overall_recall = safe_div(total_tp, total_tp + total_fn)
    overall_f1 = safe_div(2 * overall_precision * overall_recall, overall_precision + overall_recall) \
        if (overall_precision + overall_recall) > 0 else 0.0

    overall = {
        "tp": total_tp,
        "fp": total_fp,
        "fn": total_fn,
        "precision": overall_precision,
        "recall": overall_recall,
        "f1": overall_f1,
    }

    return {
        "overall": overall,
        "per_type": per_type,
    }
