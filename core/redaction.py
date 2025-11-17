from collections import defaultdict
from typing import List
from core.schema import Document, Entity

def assign_placeholders(entities: List[Entity]) -> None:
    """
    Dynamically assign placeholders per document:

      NAME + first occurrence  -> [REDACTED_NAME_1]
      NAME + second occurrence -> [REDACTED_NAME_2]
      COMPANY_NAME + first     -> [REDACTED_COMPANY_NAME_1]
      ...

    The numbering is stable by sorting by start position.
    """
    counters = defaultdict(int)   # type -> count
    placeholder_map = {}          # (type, text) -> placeholder

    # only entities with a span
    entities_sorted = sorted(
        [e for e in entities if e.start is not None],
        key=lambda e: e.start,
    )

    for ent in entities_sorted:
        key = (ent.type, ent.text)
        if key not in placeholder_map:
            counters[ent.type] += 1
            idx = counters[ent.type]
            placeholder_map[key] = f"[REDACTED_{ent.type}_{idx}]"
        ent.placeholder = placeholder_map[key]


def redact_document(doc: Document, entities: List[Entity]) -> str:
    """
    Replace entity spans in the document with their placeholders.

    We replace from end to start so earlier replacements
    don't shift the indices of later ones.
    
    Deduplicates entities by span to avoid redacting the same location multiple times.
    """
    ents = [
        e for e in entities
        if e.start is not None and e.end is not None and e.placeholder
    ]
    
    # Deduplicate by (start, end) span to avoid multiple replacements at same location
    seen_spans = set()
    unique_ents = []
    for e in ents:
        span_key = (e.start, e.end)
        if span_key not in seen_spans:
            seen_spans.add(span_key)
            unique_ents.append(e)
    
    ents_sorted = sorted(unique_ents, key=lambda e: e.start, reverse=True)

    text = doc.text
    for ent in ents_sorted:
        text = text[:ent.start] + ent.placeholder + text[ent.end:]
    return text
