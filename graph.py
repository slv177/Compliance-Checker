from langgraph.graph import StateGraph, START, END
from state import ComplianceState
from nodes import extractor_node, checker_node, reporter_node, retriever_node

graph = StateGraph(ComplianceState)

# добавляем  узел, для экстракции
graph.add_node("extractor", extractor_node)
# Добавляем узел, для проверки
graph.add_node("checker", checker_node)
# Добавляем узел, для ретривера
graph.add_node("retriever", retriever_node)
# Добавляем узел, для составления отчета для человека
graph.add_node("reporter", reporter_node)


# строим ребра графа
graph.add_edge(START, "retriever")
graph.add_edge("retriever", "extractor")
graph.add_edge("extractor", "checker")
graph.add_edge("checker", "reporter")
graph.add_edge("reporter", END)

app = graph.compile()
