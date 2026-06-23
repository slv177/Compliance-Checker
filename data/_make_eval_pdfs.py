"""Тестовая фикстура для EVAL: генерирует 5 договоров с разными конфигурациями клаузул.
НЕ часть приложения — данные для измерения качества checker'а.
Запуск: python data/_make_eval_pdfs.py

Порог лимита ответственности в приложении (tools.py): 1_000_000.
Каждый договор намеренно собран с известным составом клаузул — см. словарь CONTRACTS.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from pathlib import Path

styles = getSampleStyleSheet()
here = Path(__file__).parent

filler = (
    "The parties acknowledge that the recitals set forth above are true and correct "
    "and are incorporated herein by reference. Capitalised terms used but not defined "
    "in this Section shall have the meanings ascribed to them elsewhere in this Agreement. "
    "The headings used in this Agreement are for convenience of reference only and shall "
    "not affect the interpretation of any provision hereof. "
)

# тексты клаузул-кирпичиков
LAW = ("This Agreement shall be governed by and construed in accordance with the laws of "
       "Switzerland, and the parties submit to the exclusive jurisdiction of the courts of Zurich.")

def liability(amount):
    return (f"The total liability of the Reinsurer under this Agreement shall not exceed "
            f"USD {amount:,} in the aggregate per treaty year.")

GDPR = ("The parties shall process all personal data in accordance with the General Data "
        "Protection Regulation (EU) 2016/679 (GDPR) and applicable data protection laws, "
        "implementing appropriate technical and organisational security measures.")

# Конфигурация каждого договора: какие клаузулы вложить.
# law: bool | liability: сумма или None | gdpr: bool
CONTRACTS = {
    "full_compliant.pdf":  {"law": True,  "liability": 5_000_000, "gdpr": True},
    "missing_gdpr.pdf":    {"law": True,  "liability": 5_000_000, "gdpr": False},
    "low_liability.pdf":   {"law": True,  "liability": 500_000,   "gdpr": True},
    "missing_law.pdf":     {"law": False, "liability": 5_000_000, "gdpr": True},
    "only_law.pdf":        {"law": True,  "liability": None,      "gdpr": False},
}


def build(path, cfg):
    story = [Paragraph("REINSURANCE AGREEMENT", styles["Title"]), Spacer(1, 12)]
    story += [Paragraph("1. Definitions", styles["Heading2"]),
              Paragraph(filler * 3, styles["BodyText"]), Spacer(1, 12)]

    story += [Paragraph("2. Liability", styles["Heading2"]), Paragraph(filler, styles["BodyText"])]
    if cfg["liability"] is not None:
        story += [Paragraph(liability(cfg["liability"]), styles["BodyText"])]
    story += [Paragraph(filler * 2, styles["BodyText"]), Spacer(1, 12)]

    story += [Paragraph("3. Governing Law", styles["Heading2"]), Paragraph(filler, styles["BodyText"])]
    if cfg["law"]:
        story += [Paragraph(LAW, styles["BodyText"])]
    story += [Paragraph(filler * 2, styles["BodyText"]), Spacer(1, 12)]

    story += [Paragraph("4. Data Protection", styles["Heading2"]), Paragraph(filler, styles["BodyText"])]
    if cfg["gdpr"]:
        story += [Paragraph(GDPR, styles["BodyText"])]
    story += [Paragraph(filler * 2, styles["BodyText"])]

    SimpleDocTemplate(str(path), pagesize=A4).build(story)


for name, cfg in CONTRACTS.items():
    build(here / name, cfg)
    print(f"создан {name}: {cfg}")
