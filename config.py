from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from models import ExtractionResult, ComplianceReport
from tools import check_liability_limit

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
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
