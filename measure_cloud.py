from numpy import dot, array
from numpy.linalg import norm
from reference_clauses import REFERENCE
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 1 готовим окружение где будем считать косинусную близость для каждого чанка

#делаем embeddings, это модель которая нам сделает эмбединги
load_dotenv()
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

# вот как будем считать косинусное растояние
def cosine(a, b):
    a, b = array(a), array(b)
    return dot(a, b) /(norm(a) * norm(b))

def load_chunks(pdf_path):
    docs = PyPDFLoader(pdf_path).load()
    return splitter.split_documents(docs)

# берем куски договоров, и делаем словарь, где клазуле соответствует облако эмбедингов от эталонных кусков договоров
ref_vectors = {cls: embeddings.embed_documents(examples) for cls, examples in REFERENCE.items()}


#2 работаем с самими контрактами

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

path_to_contracts = Path("./data")
contracts_list = [str(f) for f in path_to_contracts.glob("*.pdf")]

for contract in contracts_list:
    chunks = load_chunks(contract)
    chunk_vectors = embeddings.embed_documents([c.page_content for c in chunks])
    for cls in ref_vectors:
        best = max(cosine(cv, rv)
                    for cv in chunk_vectors
                    for rv in ref_vectors[cls])
        print(contract, cls, round(best, 4))
