from typing import TypedDict
from models import Clause, ComplianceResult


class ComplianceState(TypedDict):
    # описываем state который запустим в оборот к агентам
    pdf_path: str  # путь к pdf
    relevant_excerpts: str  # сырой текст контракта
    clauses: list[Clause]  # найденые clause списком
    results: list[ComplianceResult]
    report: str
    presence: dict # тут будет тип клаузы и bool от детектора
