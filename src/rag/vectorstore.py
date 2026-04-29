from pathlib import Path

from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

VECTORSTORE_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "chroma_db"


def _get_embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings()


def get_vectorstore() -> Chroma:
    VECTORSTORE_PATH.mkdir(parents=True, exist_ok=True)
    return Chroma(
        persist_directory=str(VECTORSTORE_PATH),
        embedding_function=_get_embeddings(),
    )


def add_documents(texts: list, metadatas: list = None) -> int:
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    docs = []
    for i, text in enumerate(texts):
        meta = metadatas[i] if metadatas else {}
        chunks = splitter.create_documents([text], [meta])
        docs.extend(chunks)

    vs = get_vectorstore()
    vs.add_documents(docs)
    return len(docs)


def search(query: str, k: int = 4) -> list:
    try:
        vs = get_vectorstore()
        results = vs.similarity_search(query, k=k)
        return results
    except Exception:
        return []
