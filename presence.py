from numpy import dot, array
from numpy.linalg import norm
from pathlib import Path

from reference_clauses import REFERENCE
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# вот как будем считать косинусное растояние
def cosine(a, b):
    a, b = array(a), array(b)
    return dot(a, b) / (norm(a) * norm(b))


splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

def load_chunks(pdf_path):
    docs = PyPDFLoader(pdf_path).load()
    return splitter.split_documents(docs)


def build_cloud():
    # готовим облака референсных векторов для каждого типа клаузул и возвращаем их
    load_dotenv()
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    # берем заготовленные куски договоров, и делаем словарь, где клазуле соответствует облако эмбедингов от эталонных кусков договоров
    ref_vectors = {cls: embeddings.embed_documents(examples) for cls, examples in REFERENCE.items()}
    return ref_vectors


def detect_presence(pdf_path: str, ref_vectors, threshold: float = 0.63) -> dict[str, bool]:
    # принимаем путь к контракту, облако референсных меток и по необходимости пороговое значение.
    # возвращаем словарь вида Тип клаузы - Bool для этого контракта

    result = dict() # должно быть {clause_type:  bool}.

    # splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    # contracts_list = [str(f) for f in pdf_path.glob("*.pdf")]
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    chunks = load_chunks(pdf_path) #разбиваем текст на чанки, получаем список чанков
    chunk_vectors = embeddings.embed_documents([c.page_content for c in chunks]) # получаем список эмбедингов для этого контракта
        # где один чанк соответствует одному эмбедингу
    for cls in ref_vectors: # для каждого реф вектора
        best = max(cosine(cv, rv) # берем самый близкий чанк из этого контракта
                    for cv in chunk_vectors
                    for rv in ref_vectors[cls])
        score = round(best, 4) # округляем
        if score >= threshold: # и если он выше порога
            result[cls] = True # то записываем true  в результат, который потом вернет ф-ция
        else:
            result[cls] = False


    return result

if __name__ == '__main__':
    reference_vectors = build_cloud()
    path_to_contracts = Path("./data")
    contracts_list = [str(f) for f in path_to_contracts.glob("*.pdf")]
    for contract in contracts_list:
        presence = detect_presence(contract, reference_vectors)
        print(contract, presence)

