from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI
from models import ExtractionResult, ComplianceReport
from tools import check_liability_limit
from langchain_aws import ChatBedrockConverse

load_dotenv()

# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
llm = ChatBedrockConverse(model="global.anthropic.claude-haiku-4-5-20251001-v1:0", region_name="us-east-1", temperature=0)
structured_llm = llm.with_structured_output(ExtractionResult)
checker_llm = llm.with_structured_output(ComplianceReport)
tool_llm = llm.bind_tools(
    [
        check_liability_limit,
    ]
)


REQUIRED_RULES = [
    "Contract must specify the applicable law (governing law).",
    "Contract must define a liability limit.",
    "Contract must include a data protection / GDPR clause.",
]

RULE_KEYS = ["applicable_law", "responsibility_limit", "data_protection"]
#           REQUIRED_RULES[0]   REQUIRED_RULES[1]       REQUIRED_RULES[2]

# человекочитаемые названия клауз для заголовков секций отчета
RULE_TITLES = {
    "applicable_law": "Applicable Law (Governing Law)",
    "responsibility_limit": "Liability Limit",
    "data_protection": "Data Protection / GDPR",
}