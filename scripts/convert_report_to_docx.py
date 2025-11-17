"""Convert ASSIGNMENT_REPORT.md to Word document format."""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Create document
doc = Document()

# Set narrow margins
sections = doc.sections
for section in sections:
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

# Title
title = doc.add_heading('PII Redaction for Legal Documents', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle = doc.add_heading('Data Scientist Candidate Assignment Report', 2)
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph()  # spacing

# === APPROACH ===
doc.add_heading('Approach', 1)

p = doc.add_paragraph()
p.add_run('I chose ').font.size = Pt(11)
bold_run = p.add_run('Google Gemini 2.5 Flash')
bold_run.bold = True
bold_run.font.size = Pt(11)
rest = p.add_run(' for this task because LLMs understand context in ways regex or traditional NER can\'t. The key insight: regex can\'t distinguish between "born 23 August 1987" (personal date to redact) and "filed 15 July 2025" (procedural date to keep)—but LLMs can.')
rest.font.size = Pt(11)

p = doc.add_paragraph()
bold_run = p.add_run('System Architecture:')
bold_run.bold = True
bold_run.font.size = Pt(11)

p = doc.add_paragraph('Document → Gemini API (with engineered prompt) → JSON entities → Span detection → Placeholder assignment → Redacted output', style='List Bullet')
p.runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Design Decisions:')
bold_run.bold = True
bold_run.font.size = Pt(11)

decisions = [
    'Multi-occurrence detection: Finds ALL instances of a PII value, not just the first—critical for privacy',
    '12 entity types: Expanded beyond the 5 required types to handle real legal documents (passports, IDs, licenses, references)',
    'Typed placeholders: [REDACTED_NAME_1] format for auditability and document structure preservation',
    'Text normalization: Handle escaped characters from Excel (e.g., \\\\- → -) for accurate span matching'
]
for decision in decisions:
    p = doc.add_paragraph(decision, style='List Number')
    p.runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Prompt Engineering Process:')
bold_run.bold = True
bold_run.font.size = Pt(11)
rest = p.add_run(' Spent 60% of project time iteratively refining the extraction prompt. Each version addressed specific failure patterns discovered through evaluation.')
rest.font.size = Pt(11)

# === RESULTS ===
doc.add_heading('Results', 1)

p = doc.add_paragraph()
bold_run = p.add_run('Overall Performance:')
bold_run.bold = True
bold_run.font.size = Pt(11)

# Create table
table = doc.add_table(rows=4, cols=3)
table.style = 'Light Grid Accent 1'

# Header row
header_cells = table.rows[0].cells
header_cells[0].text = 'Metric'
header_cells[1].text = 'Score'
header_cells[2].text = 'Notes'
for cell in header_cells:
    cell.paragraphs[0].runs[0].bold = True
    cell.paragraphs[0].runs[0].font.size = Pt(10)

# Data rows
data = [
    ('F1-Score', '68.1%', 'Balanced precision-recall tradeoff'),
    ('Precision', '55.5%', '111 correct / 200 predicted'),
    ('Recall', '88.1%', '111 correct / 126 total PII (15 missed)')
]
for i, (metric, score, note) in enumerate(data, 1):
    row = table.rows[i]
    row.cells[0].text = metric
    row.cells[1].text = score
    row.cells[2].text = note
    for cell in row.cells:
        cell.paragraphs[0].runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Evaluation Dataset: ')
bold_run.bold = True
bold_run.font.size = Pt(10)
rest = p.add_run('4 legal documents (partnership agreements, court opinions) with 126 manually annotated PII entities across 12 types.')
rest.font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Key Insight: ')
bold_run.bold = True
bold_run.font.size = Pt(10)
rest = p.add_run('High recall (88.1%) means the system catches most PII—critical for privacy protection. Lower precision means some false positives, but missing PII is far worse than over-redacting in legal contexts.')
rest.font.size = Pt(10)

# === ANALYSIS ===
doc.add_heading('Analysis', 1)

p = doc.add_paragraph()
bold_run = p.add_run('What types of entities were easiest/hardest to detect?')
bold_run.bold = True
bold_run.font.size = Pt(11)

p = doc.add_paragraph()
bold_run = p.add_run('Easiest (100% recall):')
bold_run.font.size = Pt(10)
bold_run.bold = True

easiest = [
    'Emails, phone numbers, IDs, passports: Clear patterns with minimal ambiguity',
    'Reference numbers: Consistent formats (case numbers, certificate codes)'
]
for item in easiest:
    p = doc.add_paragraph(item, style='List Bullet')
    p.runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Hardest (most missed PII among the 15 false negatives):')
bold_run.font.size = Pt(10)
bold_run.bold = True

hardest = [
    'Company names: Distinguishing "Bank of Ireland" (specific company) from "the bank" (generic reference)',
    'Bank information: Complex labeled fields like "Account Number: IE64 BOFI 9073 2847 6391 52"',
    'Names with titles: "Mr. Shingali" appearing alone without first name',
    'Addresses: Complex multi-part addresses like "17 Rue du Marché-aux-Herbes, L-1728 Luxembourg City"'
]
for item in hardest:
    p = doc.add_paragraph(item, style='List Bullet')
    p.runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Common failure patterns observed:')
bold_run.font.size = Pt(10)
bold_run.bold = True

patterns = [
    'Substring addresses: Extracting "Ireland" instead of full "Bank of Ireland" company name',
    'Title handling: Missing "Mr./Ms. + Surname" when it appears without a first name',
    'Label inclusion: Inconsistent on whether to extract "Sort Code: 90-73-28" with or without the label',
    'Multi-occurrence: Same PII appearing multiple times (system correctly extracts all, but creates many predictions)'
]
for pattern in patterns:
    p = doc.add_paragraph(pattern, style='List Number')
    p.runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('How did the LLM approach compare to expectations?')
bold_run.bold = True
bold_run.font.size = Pt(11)

p = doc.add_paragraph()
bold_run = p.add_run('Better than expected:')
bold_run.font.size = Pt(10)
bold_run.bold = True

better = [
    'Context-aware: Distinguishes personal dates ("born 23 August 1987") from procedural dates',
    'Handles variations: Apostrophes, diacritics, multiple name formats automatically',
    'Flexible: No regex patterns to maintain for 12 entity types'
]
for item in better:
    p = doc.add_paragraph(item, style='List Bullet')
    p.runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Worse than expected:')
bold_run.font.size = Pt(10)
bold_run.bold = True

worse = [
    'Required 148-line detailed prompt (expected ~50 lines)',
    'Slower than hoped: ~40 seconds per document with rate limiting',
    'Needs very explicit instructions: "Mr. + SingleWord → extract WITH title" level of detail'
]
for item in worse:
    p = doc.add_paragraph(item, style='List Bullet')
    p.runs[0].font.size = Pt(10)

# === IMPROVEMENTS ===
doc.add_heading('Improvements', 1)

p = doc.add_paragraph()
bold_run = p.add_run('What would I do with more time/resources?')
bold_run.bold = True
bold_run.font.size = Pt(11)

p = doc.add_paragraph()
bold_run = p.add_run('Immediate (1-2 days):')
bold_run.font.size = Pt(10)
bold_run.bold = True

immediate = [
    'Add confidence scores to flag uncertain extractions for human review',
    'Post-processing filters: Known generic terms list ("Partner", "Dublin" as city not name)',
    'Two-pass validation: Second LLM call to verify ambiguous entities'
]
for item in immediate:
    p = doc.add_paragraph(item, style='List Bullet')
    p.runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Medium-term (1-2 weeks):')
bold_run.font.size = Pt(10)
bold_run.bold = True

medium = [
    'Hybrid approach: Regex for structured entities (emails, phones) + LLM for ambiguous ones',
    'Active learning: Use corrections from human reviewers to generate new prompt examples',
    'Performance optimization: Batch processing, faster model (Gemini 1.5 Flash), parallel API calls'
]
for item in medium:
    p = doc.add_paragraph(item, style='List Bullet')
    p.runs[0].font.size = Pt(10)

p = doc.add_paragraph()
bold_run = p.add_run('Long-term (1+ month):')
bold_run.font.size = Pt(10)
bold_run.bold = True

longterm = [
    'Fine-tune a smaller model (BERT-based NER) on legal documents for speed',
    'Build entity knowledge base: Maintain list of known government entities vs private companies',
    'Document-type-specific prompts: Different rules for contracts vs court opinions'
]
for item in longterm:
    p = doc.add_paragraph(item, style='List Bullet')
    p.runs[0].font.size = Pt(10)

# === LEARNINGS ===
doc.add_heading('Learnings', 1)

p = doc.add_paragraph()
bold_run = p.add_run('Key insights from this exercise:')
bold_run.bold = True
bold_run.font.size = Pt(11)

learnings = [
    'Prompt engineering is debugging in natural language. You can\'t anticipate all edge cases upfront. The cycle is: run evaluation → analyze failures → add explicit rules → repeat.',
    'Context is why LLMs win for PII. Regex can find dates, but can\'t distinguish "born 23 August 1987" (personal) from "filed 15 July 2025" (procedural). This contextual understanding is the LLM\'s core advantage.',
    'Recall matters more than precision for PII. Missing even one piece of personal information is a privacy violation. Over-redacting is annoying but safe. Optimizing for high recall (88.1%) is the right tradeoff.',
    'The boring stuff has huge impact. Text normalization, finding ALL occurrences not just the first, proper span detection—these unglamorous tasks separate working systems from demos.',
    'Metrics reveal blind spots. Without evaluation, I thought the system was working well. Metrics showed specific failures that needed fixing. Can\'t improve what you don\'t measure.',
    'LLMs need extreme explicitness. "Extract names with titles" doesn\'t work. "If you see \'Mr. + SingleWord\' → extract WITH title" works. The detail required surprised me.'
]
for i, learning in enumerate(learnings, 1):
    p = doc.add_paragraph(f'{i}. ', style='List Number')
    bold_run = p.add_run(learning.split('.')[0] + '.')
    bold_run.bold = True
    bold_run.font.size = Pt(10)
    rest = p.add_run(' '.join(learning.split('.')[1:]))
    rest.font.size = Pt(10)

# Save
doc.save('ASSIGNMENT_REPORT.docx')
print("Word document created: ASSIGNMENT_REPORT.docx")

