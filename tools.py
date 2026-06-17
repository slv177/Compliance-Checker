from langchain_core.tools import tool


@tool
def check_liability_limit(amount: float) -> str:
    """Функция для оценки лимита ответственности по договору.
    Передай сюда лимит ответственности из договора и получишь вердикт
    о соответствии требованиям по лимиту ответственности"""
    fixed_limit = 1_000_000.00

    if amount >= fixed_limit:
        return f"Лимит в договоре {amount} соответствует минимальному требуемому порогу {fixed_limit}"
    else:
        return f"Лимит в договоре {amount} не соответствует минимальному требуемому порогу {fixed_limit}"


TOOLS = {"check_liability_limit": check_liability_limit}
