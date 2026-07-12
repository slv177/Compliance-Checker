from config import llm, structured_llm, checker_llm, REQUIRED_RULES
from langchain_core.messages import SystemMessage, HumanMessage
from state import ComplianceState
from config import tool_llm, RULE_KEYS, RULE_TITLES
from tools import TOOLS
from rag import retrieve_context
from presence import detect_presence, build_cloud

REF_CLOUD = build_cloud()

def extractor_node(state: ComplianceState) -> dict:
    # узел, который формирует добавку в state: ComplianceState, где будут куски договора
    relevant_excerpts = state["relevant_excerpts"]
    # в системном промпте роль и поведение
    result = structured_llm.invoke(
        [
            SystemMessage(
                content="Ты извлекаешь обязательные пункты из контракта. "
                "Верни точные цитаты. Никогда не меняй текст."
            ),
            HumanMessage(content=relevant_excerpts),
        ]
    )
    return {"clauses": result.clauses}


def retriever_node(state: ComplianceState) -> dict:
    # узел, который вернет в state свойство, где будет прописаны
    # подходящие куски контракта
    # и потом LangGraph допишет это в сам state
    path = state["pdf_path"]
    # берем из state путь к контракту, добавляем поля и количество близких
    context = retrieve_context(path, REQUIRED_RULES, k=2)
    return {"relevant_excerpts": context}


def presence_node(state: ComplianceState) -> dict:
    presence = detect_presence(state['pdf_path'], REF_CLOUD)
    return {"presence": presence}


def checker_node(state: ComplianceState) -> dict:
    # второй агент сверяет извлеченные экстрактором пункты с правиломи
    # нужен свой llm потому что другая форма выхода ComplianceReport,
    # мы ее задали в моделях тоже
    clauses_text = "\n".join(f"- {c.clause_type}: {c.text}" for c in state["clauses"])
    ai_msg = tool_llm.invoke([HumanMessage(content=clauses_text)])
    tool_results = []  # список ответов от tools

    for call in ai_msg.tool_calls:
        tool_we_need = TOOLS[call["name"]]
        tool_verdict = tool_we_need.invoke(call["args"])
        tool_results.append(tool_verdict)

    rules_text = "\n".join(f"- {r}" for r in REQUIRED_RULES)
    tool_verdict_text = "\n".join(f"- {r}" for r in tool_results)
    report = checker_llm.invoke(
        [
            SystemMessage(
                content="проверяешь договор на соответствование требованиям, "
                "по каждому правилу вердикт passed + reason, reason пиши по-английски"
            ),
            HumanMessage(
                content=f"Extracted clauses:\n{clauses_text}\n\nRequired rules:\n{rules_text}"
                f"\nTool verdict (liability limit, trust this): \n{tool_verdict_text}"
            ),
            #                     «trust this» — намёк модели: по лимиту верь коду, не пересчитывай сам.
        ]
    )

    # жестко проверяем, есть ли в договоре вообще похожий на клаузу пункт.
    # если нет, то сразу отбрасываем
    presence = state["presence"]
    results = report.results
    # цитаты переносим в результат кодом, не через LLM — код не перефразирует.
    # quote остается ЧИСТОЙ цитатой без пометок: подтвержденность видна из presence,
    # а слова-пометки добавляет reporter на этапе презентации
    quotes = {c.clause_type: c.text for c in state["clauses"]}
    for key, res in zip(RULE_KEYS, results):
        res.quote = quotes.get(key)
        if not presence[key]:
            res.passed = False

    return {"results": report.results}


def reporter_node(state: ComplianceState) -> dict:
    # отчет собирает КОД, а не LLM: название, вердикт и цитата — факты,
    # LLM мог бы их пересказать/сократить. LLM пишет только резюме и рекомендации
    results = state["results"]
    presence = state["presence"]

    sections = []
    for key, res in zip(RULE_KEYS, results):
        verdict = "✅ PASSED" if res.passed else "❌ FAILED"
        if res.quote is None:
            quote_block = "*Clause not found in the contract.*"
        elif presence[key]:
            quote_block = f'**Contract quote:**\n> "{res.quote}"'
        else:
            # extractor что-то нашел, но детектор наличие не подтвердил
            quote_block = (
                "**Contract quote (unconfirmed — presence detector "
                f'did not find this clause):**\n> "{res.quote}"'
            )
        sections.append(
            f"### {RULE_TITLES[key]}\n\n"
            f"**Verdict:** {verdict}\n\n"
            f"**Assessment:** {res.reason}\n\n"
            f"{quote_block}"
        )

    passed_count = sum(r.passed for r in results)
    header = (
        "# Contract Compliance Report\n\n"
        f"**Result: {passed_count} of {len(results)} requirements met**"
    )

    facts = "\n".join(
        f"- {RULE_TITLES[key]}: {'passed' if res.passed else 'FAILED'} — {res.reason}"
        for key, res in zip(RULE_KEYS, results)
    )
    summary = llm.invoke(
        [
            SystemMessage(
                content="You are finishing a contract compliance report. "
                "Based on the per-rule verdicts, write a short overall summary "
                "(1-2 sentences) and concrete recommendations for the failed rules. "
                "Markdown, no headings, in English."
            ),
            HumanMessage(content=facts),
        ]
    )

    report = "\n\n---\n\n".join(
        [header, *sections, f"## Summary & Recommendations\n\n{summary.content}"]
    )
    return {"report": report}
