import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
REDACTED_DIR = os.path.join(RESULTS_DIR, "redacted")
LOGS_DIR = os.path.join(RESULTS_DIR, "logs")
PROMPTS_DIR = os.path.join(BASE_DIR, "prompts")

DOCUMENT_SPREADSHEET_PATH = os.path.join(DATA_DIR, "DocumentSpreadsheet.xlsx")
TAGS_DOCX_PATH = os.path.join(DATA_DIR, "Test tags.docx")

# Make sure result folders exist
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(REDACTED_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# LLM config
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

