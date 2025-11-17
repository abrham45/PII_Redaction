from typing import List, Set, Tuple
import logging

from core.schema import Document, Entity, normalize_entity_type
from models_client.gemini_client import GeminiClient

logger = logging.getLogger(__name__)


def extract_entities_for_doc(doc: Document, client: GeminiClient) -> List[Entity]:
    """
    Run Gemini on a single document and convert the JSON
    response into a list of Entity objects.

    Handles multiple occurrences of the same text and deduplicates
    entities to avoid redundant extractions.
    """
    data = client.extract_entities_raw(doc.text)
    entities_json = data.get("entities", [])
    entities: List[Entity] = []
    
    # Track seen entities to avoid duplicates: (type, text, start, end)
    seen: Set[Tuple[str, str, int, int]] = set()
    # Track used spans to avoid overlaps
    used_spans: List[Tuple[int, int]] = []

    def is_span_free(start: int, end: int) -> bool:
        """Check if a span doesn't overlap with already used spans."""
        for used_start, used_end in used_spans:
            if not (end <= used_start or start >= used_end):
                return False
        return True

    for item in entities_json:
        raw_type = item.get("type", "")
        text = item.get("text", "").strip()
        if not text:
            continue

        ent_type = normalize_entity_type(raw_type)
        
        # Find ALL occurrences of this text in the document
        search_start = 0
        found_any = False
        
        while search_start < len(doc.text):
            idx = doc.text.find(text, search_start)
            if idx == -1:
                break
            
            end_idx = idx + len(text)
            
            # Check if this span is free (no overlaps)
            if is_span_free(idx, end_idx):
                # Check if we haven't already recorded this exact entity
                entity_key = (ent_type, text, idx, end_idx)
                if entity_key not in seen:
                    ent = Entity(
                        doc_id=doc.id,
                        type=ent_type,
                        text=text,
                        start=idx,
                        end=end_idx
                    )
                    entities.append(ent)
                    seen.add(entity_key)
                    used_spans.append((idx, end_idx))
                    found_any = True
                    logger.debug(f"Found entity: {ent_type} '{text}' at [{idx}:{end_idx}]")
            
            # Continue searching for more occurrences
            search_start = idx + 1
        
        # If no occurrence found in text, still create entity without span
        if not found_any:
            entity_key = (ent_type, text, -1, -1)
            if entity_key not in seen:
                ent = Entity(doc_id=doc.id, type=ent_type, text=text)
                entities.append(ent)
                seen.add(entity_key)
                logger.warning(f"Entity text not found in document: {ent_type} '{text}'")

    logger.info(f"Processed {len(entities_json)} raw entities -> {len(entities)} unique entities for doc {doc.id}")
    return entities
