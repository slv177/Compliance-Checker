#   1. Модель Clause (один пункт контракта) — подумай, какие поля.
#   Минимум: тип пункта и его текст. Подсказка для размышления:
#   тип пункта лучше сделать обычной строкой или Literal[...] с фиксированным
#   списком? (вспомни with_structured_output из agent6.py — что даёт Literal модели?)

#   2. Модель ExtractionResult — обёртка со списком: clauses: list[Clause].
#   Зачем обёртка, а не просто список? Затем, что with_structured_output требует один Pydantic-класс на выходе.
#   Напиши models.py с этими двумя моделями, покажи мне —
#   разберём твой выбор по Literal и полям, потом перейдём к State и Extractor'у.
from pydantic import BaseModel, Field
from typing import Literal


class Clause(BaseModel):
    # сущность описывающая условие, которое мы ищем в тексте договора
    # писать ['applicable law', 'responsibility limit', 'data protection']  не стоит,
    #  потому что потом будем по этм меткам сравнивать if clause.clause_type == 'applicable_law':
    clause_type: Literal[
        "applicable_law", "responsibility_limit", "data_protection"
    ] = Field(description="One of obligated clauses/paragraphs")
    text: str = Field(description="Citation from contract text")


class ExtractionResult(BaseModel):
    # описание того, что экстрактор должен вернуть в соответствии с description из clause
    clauses: list[Clause] = Field(
        description="Найди в тексте договора пункты, касающиеся того, что описано в description. "
        "Верни точную цитату. Запрещается менять текст."
    )


class ComplianceResult(BaseModel):
    rule: str = Field(description="что ищем")  # какое требование проверяли
    passed: bool = Field(
        description="соблюдено ли требование в договоре"
    )  # соблюдено или нет
    reason: str = Field(description="обоснование")  # пояснение
    # цитата заполняется кодом в checker_node, а не LLM (значение от LLM перезаписывается) —
    # код не может перефразировать или сократить цитату
    quote: str | None = None


class ComplianceReport(BaseModel):
    results: list[ComplianceResult] = Field(
        description="вердикт, результаты проверки каждого требования"
    )
