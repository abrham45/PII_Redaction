import os
import json
import re
import logging
import google.generativeai as genai
from config import PROMPTS_DIR

logger = logging.getLogger(__name__)

class GeminiClient:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        api_key = os.environ["GEMINI_API_KEY"]
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name=model_name)
        logger.info(f"Initialized Gemini client with model: {model_name}")

        prompt_path = os.path.join(PROMPTS_DIR, "extraction_prompt.txt")
        with open(prompt_path, "r", encoding="utf-8") as f:
            self.extraction_prompt = f.read()
        logger.debug(f"Loaded extraction prompt ({len(self.extraction_prompt)} chars)")

    def _extract_json_from_text(self, text: str):
        text = (text or "").strip()
        if not text:
            logger.error("Gemini returned an empty response")
            raise ValueError("Gemini returned an empty response")

        # Try direct JSON
        try:
            data = json.loads(text)
            logger.debug(f"Successfully parsed JSON directly")
            return data
        except json.JSONDecodeError:
            logger.debug("Direct JSON parsing failed, trying regex extraction")

        # Try to find the first {...} block
        m = re.search(r"\{[\s\S]*\}", text)
        if not m:
            logger.error(f"Could not find JSON in response: {text[:400]}")
            raise ValueError("No JSON object found in model response")

        json_block = m.group(0)
        logger.debug(f"Extracted JSON block using regex")
        return json.loads(json_block)

    def extract_entities_raw(self, document_text: str):
        # Build the actual prompt using the template
        prompt = self.extraction_prompt.replace("{DOCUMENT}", document_text)
        logger.debug(f"Calling Gemini API with document length: {len(document_text)} chars")

        try:
            response = self.model.generate_content(prompt)
        except Exception as e:
            logger.error(f"Gemini API call failed: {e}")
            raise

        if hasattr(response, "text"):
            raw = response.text
        else:
            raw = "".join(
                p.text for p in response.candidates[0].content.parts if hasattr(p, "text")
            )

        raw = raw.strip()
        logger.debug(f"Received response from Gemini: {len(raw)} chars")
        
        data = self._extract_json_from_text(raw)
        num_entities = len(data.get("entities", []))
        logger.info(f"Extracted {num_entities} entities from document")
        return data
