# eval/matching.py

from typing import List, Tuple, Set
from core.schema import Entity


def _norm_text(text: str) -> str:
    if text is None:
        return ""
    # simple normalization: strip whitespace
    return text.strip()


def match_entities(
    gold: List[Entity],
    preds: List[Entity],
) -> Tuple[List[Entity], List[Entity], List[Entity]]:
    """
    Match predicted entities to gold entities.

    Matching logic (more forgiving than strict span-only):
    - type must be equal
    - normalized text must be equal
    - spans should overlap when both sides have spans,
      but if either side has start/end == None, we match by (type, text) only.

    Returns:
        tp: list of predicted Entities that matched some gold
        fp: list of predicted Entities with no match
        fn: list of gold Entities with no matching prediction
    """

    # --- deduplicate predictions by (type, text, start, end) to avoid double FP ---
    seen_pred_keys: Set[tuple] = set()
    unique_preds: List[Entity] = []
    for p in preds:
        key = (p.type, _norm_text(p.text), p.start, p.end)
        if key in seen_pred_keys:
            continue
        seen_pred_keys.add(key)
        unique_preds.append(p)

    preds = unique_preds

    matched_gold_idx: Set[int] = set()
    matched_pred_idx: Set[int] = set()

    # --- First pass: strict matches (type + text + overlapping spans if present) ---
    for pi, p in enumerate(preds):
        p_text = _norm_text(p.text)
        for gi, g in enumerate(gold):
            if gi in matched_gold_idx:
                continue
            if p.type != g.type:
                continue

            g_text = _norm_text(g.text)
            if p_text != g_text:
                continue

            # span logic
            if p.start is not None and p.end is not None and g.start is not None and g.end is not None:
                # require overlap of spans
                if not (p.end > g.start and g.end > p.start):
                    continue  # no overlap, skip

            # either both have spans that overlap OR one side has None -> accept
            matched_gold_idx.add(gi)
            matched_pred_idx.add(pi)
            break

    # --- Second pass: relaxed matches for remaining (type + text only) ---
    for pi, p in enumerate(preds):
        if pi in matched_pred_idx:
            continue
        p_text = _norm_text(p.text)
        for gi, g in enumerate(gold):
            if gi in matched_gold_idx:
                continue
            if p.type != g.type:
                continue
            g_text = _norm_text(g.text)
            if p_text != g_text:
                continue
            # ignore spans entirely in this relaxed pass
            matched_gold_idx.add(gi)
            matched_pred_idx.add(pi)
            break

    tp = [preds[i] for i in matched_pred_idx]
    fp = [preds[i] for i in range(len(preds)) if i not in matched_pred_idx]
    fn = [gold[i] for i in range(len(gold)) if i not in matched_gold_idx]

    return tp, fp, fn
