# PII Redaction for Legal Documents

An LLM-based system for detecting and redacting Personally Identifiable Information (PII) in legal documents using Google Gemini.

## Features

- Detects multiple PII types: names, addresses, emails, phone numbers, dates, IDs, passports, licenses, bank information, and reference numbers
- Context-aware extraction using LLM reasoning
- Multi-occurrence detection (finds ALL instances)
- Typed placeholders for auditability

## Requirements

- Python 3.9 or higher
- Operating Systems: macOS, Linux, Windows
- Free Google Gemini API key from [Google AI Studio](https://makersuite.google.com/)

## Setup

**1. Create virtual environment:**

macOS/Linux:
```bash
cd pii_redaction
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Windows:
```bash
cd pii_redaction
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**2. Configure API key:**

Create a `.env` file in the `pii_redaction/` directory:

```
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Get your free API key: https://makersuite.google.com/

## How to Run

**1. Run PII extraction:**

```bash
python scripts/run_inference.py
```

**2. Evaluate performance:**

```bash
python scripts/run_evaluation.py
```

**3. View detailed error analysis (optional):**

```bash
python scripts/print_errors.py
```

## Where to Find Results

After running the system, check these folders:

### Redacted Documents
**Location:** `pii_redaction/results/redacted/`

Contains the final redacted versions of your documents:
- `TestA.redacted.txt`
- `TestC.redacted.txt`
- `TestD.redacted.txt`
- `TestF.redacted.txt`

PII is replaced with typed placeholders like `[REDACTED_NAME_1]`, `[REDACTED_EMAIL_1]`, etc.

### Evaluation Metrics
**Location:** `pii_redaction/results/metrics.json`

Contains overall performance metrics (Precision, Recall, F1-Score) and per-entity type breakdown.

### Predictions
**Location:** `pii_redaction/results/predictions.jsonl`

Contains the raw extracted entities in JSON format for each document.

## Project Structure

```
pii_redaction/
├── README.md                    # Setup and usage instructions
├── requirements.txt             # Dependencies
├── .env                         # API key (create this)
│
├── data/                        # Input documents
├── prompts/                     # LLM prompts
├── results/                     # Output folder
│   ├── redacted/               # ← Redacted documents here
│   ├── predictions.jsonl       # ← Extracted entities here
│   └── metrics.json            # ← Performance metrics here
│
├── scripts/                     # Execution scripts
├── core/                        # Core logic
└── models_client/              # LLM client
```

## Design Decisions

- **High recall priority**: Missing PII is worse than over-redacting
- **Multi-occurrence extraction**: Finds ALL instances of each PII value
- **Context-aware**: Uses LLM reasoning to distinguish personal vs procedural information
- **Aggressive extraction**: When uncertain, system extracts to avoid privacy violations

## Common Issues

**API key error:**
- Check your `.env` file has correct `GEMINI_API_KEY`
- Get a new key from https://makersuite.google.com/

**Rate limit error:**
- System includes delays between documents
- Free tier has usage limits
- Wait a few minutes and retry

**Import error:**
```bash
pip install --upgrade -r requirements.txt
```


**Compatible with:** Python 3.9+, macOS/Linux/Windows

