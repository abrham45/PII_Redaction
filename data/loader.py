import re
from typing import Dict, List, Tuple

import pandas as pd
from docx import Document as DocxDocument

from core.schema import Document, Entity, normalize_entity_type
from config import DOCUMENT_SPREADSHEET_PATH, TAGS_DOCX_PATH

# ---------- Helpers to clean document text from Excel ----------

def _normalize_doc_text(raw: str) -> str:
    """
    Normalize escape sequences from the Excel:
      - '\\n' -> real newline
      - '\\-' and '\\\\-' -> '-' (handles both single and double escaping)
      - '\\t' -> tab (if present)
    """
    if not isinstance(raw, str):
        return ""
    # First handle double-escaped characters, then single-escaped
    s = raw.replace("\\\\-", "-").replace("\\n", "\n").replace("\\-", "-").replace("\\t", "\t")
    return s


def _clean_doc_text(raw: str) -> str:
    """
    Remove START/END markers and [Par-...] labels, then normalize.
    """
    s = _normalize_doc_text(raw)
    lines = s.splitlines()
    cleaned_lines: List[str] = []

    for line in lines:
        # Drop document markers
        if line.startswith("<START OF DOCUMENT"):
            continue
        if line.startswith("<END OF DOCUMENT"):
            continue

        # Remove [Par-xxxxx]: prefix if present
        line = re.sub(r"\[Par-[0-9A-Za-z]+\]:\s*", "", line)

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


# ---------- Load documents from DocumentSpreadsheet.xlsx ----------

def load_documents_from_excel() -> Dict[str, Document]:
    """
    Returns a dict of doc_id -> Document, e.g.
    {
      "TestA": Document(...),
      "TestC": Document(...),
      "TestD": Document(...),
      "TestF": Document(...),
    }

    Based on the known structure:
      - Column 2 header = Test_A content
      - Each row: col0 = "Test_C"/"Test_D"/"Test_F", col1 = document text
    """
    df = pd.read_excel(DOCUMENT_SPREADSHEET_PATH)

    docs: Dict[str, Document] = {}

    # Test_A text is stored in the second column header
    testA_raw = df.columns[1]
    docs["TestA"] = Document(id="TestA", text=_clean_doc_text(testA_raw))

    # Other docs are rows (Test_C, Test_D, Test_F)
    for i in range(df.shape[0]):
        row_label = df.iloc[i, 0]  # e.g. "Test_C"
        text_raw = df.iloc[i, 1]

        if not isinstance(row_label, str) or not isinstance(text_raw, str):
            continue

        doc_id = row_label.replace("_", "")  # "Test_C" -> "TestC"
        docs[doc_id] = Document(id=doc_id, text=_clean_doc_text(text_raw))

    return docs


# ---------- Load gold annotations from Test tags.docx ----------

def load_gold_annotations_from_docx() -> Dict[str, List[Entity]]:
    """
    Parse the Test tags.docx file into:
      {
        "TestA": [Entity(doc_id="TestA", type=..., text=...), ...],
        "TestC": [...],
        "TestD": [...],
        "TestF": [...],
      }

    Spans (start/end) are not set here; we only know type + text.
    """
    docx = DocxDocument(TAGS_DOCX_PATH)
    lines = [p.text.strip() for p in docx.paragraphs]

    current_doc_id: str | None = None
    pairs_by_doc: Dict[str, List[Tuple[str, str]]] = {}

    for line in lines:
        if not line:
            continue

        # Section headers, e.g. "Test A", "Test C", etc.
        if line.startswith("Test "):
            parts = line.split()
            if len(parts) >= 2:
                current_doc_id = f"{parts[0]}{parts[1]}"  # "Test" + "A" -> "TestA"
                pairs_by_doc.setdefault(current_doc_id, [])
            continue

        # Annotation lines start with "###"
        # e.g., "###Name #Orval O'Riocht"
        if line.startswith("###"):
            after = line[3:]  # drop leading ###
            pieces = after.split("#", 1)
            if len(pieces) != 2:
                continue
            raw_label = pieces[0].strip()
            value = pieces[1].strip()
            if not current_doc_id:
                continue
            pairs_by_doc.setdefault(current_doc_id, []).append((raw_label, value))

    # Convert label+value into Entity objects
    gold_by_doc: Dict[str, List[Entity]] = {}
    for doc_id, pairs in pairs_by_doc.items():
        ents: List[Entity] = []
        for raw_label, value in pairs:
            ent_type = normalize_entity_type(raw_label)
            ents.append(Entity(doc_id=doc_id, type=ent_type, text=value))
        gold_by_doc[doc_id] = ents

    return gold_by_doc


# ---------- Align text values to spans in the document ----------

def align_spans_for_doc(doc: Document, entities: List[Entity]) -> List[Entity]:
    """
    For each Entity.text, find a (start, end) span in doc.text.
    If the same text appears multiple times, we greedily assign
    non-overlapping occurrences.
    """
    text = doc.text
    used_ranges: List[Tuple[int, int]] = []

    def is_free(start: int, end: int) -> bool:
        for s, e in used_ranges:
            if not (end <= s or start >= e):
                return False
        return True

    for ent in entities:
        if not ent.text:
            continue

        start = text.find(ent.text)
        while start != -1:
            end = start + len(ent.text)
            if is_free(start, end):
                ent.start = start
                ent.end = end
                used_ranges.append((start, end))
                break
            start = text.find(ent.text, start + 1)

    return entities
