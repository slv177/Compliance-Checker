from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from dotenv import load_dotenv


def retrieve_context(pdf_path: str, rules: list[str], k: int = 2) -> str:
    load_dotenv()
    loader = PyPDFLoader(pdf_path)

    # 1а разбиваем договор из pdf на чанки
    docs = loader.load()
    mysplitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = mysplitter.split_documents(docs)

    # 1б передаем чанки и модель для создания эмбедингов в хранилище векторов
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectorstore = InMemoryVectorStore.from_documents(
        chunks, embeddings
    )  # pass chunks through openai

    # 2 берем по одному правилу , векторизуем, пототом ищем k подобных в vectorstore
    # найденые присоединяем к found_chunks
    found_chunks = []

    for rule in rules:
        unique_texts = vectorstore.similarity_search(
            rule, k=k
        )  # передаем одно правило в поиск похожих
        found_chunks.extend(unique_texts)

    # делаем сет для проверки на дупликацию, и список для возврата.
    # поиск по сету = 1, список сохраняет порядок - чанки под первое, под второе и так далее правило
    seen = set()
    context = list()

    for item in found_chunks:
        if item.page_content not in seen:
            seen.add(item.page_content)  # работаем с содержимым объекта Document
            context.append(item.page_content)  # работаем с содержимым объекта Document
    return "\n\n".join(context)  # склеиваем содержимое списка в одну строку


if __name__ == "__main__":
    print(
        "retrieve_context",
        retrieve_context(
            "data/sample_contract.pdf",
            ["liability_limit", "governing law", "data protection"],
        ),
    )
