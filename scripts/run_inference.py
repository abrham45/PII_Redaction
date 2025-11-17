# scripts/run_inference.py

import json
import os
import sys
import time

from tqdm import tqdm

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config import RESULTS_DIR, REDACTED_DIR
from data.loader import load_documents_from_excel
from core.extraction import extract_entities_for_doc
from core.redaction import assign_placeholders, redact_document
from models_client.gemini_client import GeminiClient
from utils.logging_config import setup_logging


def main():
    logger = setup_logging("run_inference")
    logger.info("=== Starting PII Extraction Inference ===")
    
    try:
        client = GeminiClient()
        docs = load_documents_from_excel()
        logger.info(f"Loaded {len(docs)} documents")

        predictions_path = os.path.join(RESULTS_DIR, "predictions.jsonl")
        os.makedirs(RESULTS_DIR, exist_ok=True)
        os.makedirs(REDACTED_DIR, exist_ok=True)

        with open(predictions_path, "w", encoding="utf-8") as pred_f:
            for idx, (doc_id, doc) in enumerate(tqdm(docs.items(), desc="Processing documents")):
                logger.info(f"Processing document: {doc_id}")
                
                # 1) extract entities with LLM
                entities = extract_entities_for_doc(doc, client)
                
                # Add delay between documents to avoid rate limits (10 req/min free tier)
                if idx < len(docs) - 1:  # Don't delay after last document
                    logger.info("Waiting 15s to avoid rate limits...")
                    time.sleep(15)

                # 2) assign placeholders
                assign_placeholders(entities)
                logger.debug(f"Assigned placeholders to {len(entities)} entities")

                # 3) redact document text
                redacted_text = redact_document(doc, entities)

                # 4) save redacted doc
                out_path = os.path.join(REDACTED_DIR, f"{doc_id}.redacted.txt")
                with open(out_path, "w", encoding="utf-8") as out_f:
                    out_f.write(redacted_text)
                logger.info(f"Saved redacted document: {out_path}")

                # 5) save predictions as JSONL
                record = {
                    "doc_id": doc_id,
                    "entities": [
                        {
                            "type": e.type,
                            "text": e.text,
                            "start": e.start,
                            "end": e.end,
                            "placeholder": e.placeholder,
                        }
                        for e in entities
                    ],
                }
                pred_f.write(json.dumps(record) + "\n")

        logger.info(f"Saved predictions to {predictions_path}")
        logger.info(f"Redacted documents saved in: {REDACTED_DIR}")
        logger.info("=== Inference Complete ===")
        
    except Exception as e:
        logger.error(f"Error during inference: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
