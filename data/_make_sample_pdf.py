"""Тестовая фикстура: генерирует sample_contract.pdf — учебный договор перестрахования
на несколько страниц. НЕ часть приложения, просто данные для отработки RAG.
Запуск: python data/_make_sample_pdf.py
В договоре намеренно ЕСТЬ applicable law и liability limit, но НЕТ data protection / GDPR.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from pathlib import Path

styles = getSampleStyleSheet()
out = Path(__file__).parent / "sample_contract.pdf"

# Много "наполнителя", чтобы документ был длинным и retrieval имел смысл —
# нужные клаузулы спрятаны среди шума, как в настоящем договоре.
filler = (
    "The parties acknowledge that the recitals set forth above are true and correct "
    "and are incorporated herein by reference. Capitalised terms used but not defined "
    "in this Section shall have the meanings ascribed to them elsewhere in this Agreement. "
    "The headings used in this Agreement are for convenience of reference only and shall "
    "not affect the interpretation of any provision hereof. "
)

blocks = [
    ("REINSURANCE AGREEMENT", "Title"),
    (
        'This Reinsurance Agreement (the "Agreement") is entered into between the Ceding '
        "Company and the Reinsurer as of the Effective Date.",
        "BodyText",
    ),
    ("1. Definitions", "Heading2"),
    (filler * 3, "BodyText"),
    ("2. Scope of Reinsurance", "Heading2"),
    (filler * 3, "BodyText"),
    ("3. Premium and Payment", "Heading2"),
    (filler * 2, "BodyText"),
    (
        "The Reinsurer shall be entitled to a minimum reinsurance premium for each treaty year.",
        "BodyText",
    ),
    ("4. Liability", "Heading2"),
    (filler * 2, "BodyText"),
    (
        "The total liability of the Reinsurer under this Agreement shall not exceed "
        "USD 5,000,000 (five million United States dollars) in the aggregate per treaty year.",
        "BodyText",
    ),
    (filler * 2, "BodyText"),
    ("5. Governing Law", "Heading2"),
    (filler * 2, "BodyText"),
    (
        "This Agreement shall be governed by and construed in accordance with the laws of "
        "Switzerland, and the parties submit to the exclusive jurisdiction of the courts of Zurich.",
        "BodyText",
    ),
    (filler * 3, "BodyText"),
    ("6. Term and Termination", "Heading2"),
    (filler * 3, "BodyText"),
    # ВНИМАНИЕ: раздела про data protection / GDPR здесь намеренно НЕТ.
]

story = []
for text, style in blocks:
    story.append(Paragraph(text, styles[style]))
    story.append(Spacer(1, 12))
    if style == "Heading2":
        story.append(Spacer(1, 6))

SimpleDocTemplate(str(out), pagesize=A4).build(story)
print(f"Создан: {out}")
