"""Retrieval-augmented generation over PDFs with LangChain."""

from functools import lru_cache

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from llm import ask

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def load_embeddings():
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def read_pdf(file, name: str) -> list[Document]:
    """Read a PDF into overlapping chunks that remember their file and page."""
    pages = [
        Document(page.extract_text() or "", metadata={"source": name, "page": number})
        for number, page in enumerate(PdfReader(file).pages, start=1)
    ]
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    return splitter.split_documents(pages)


def build_store(chunks: list[Document]) -> InMemoryVectorStore:
    if not chunks:
        raise ValueError("No text found. The PDF may contain only scanned images.")
    return InMemoryVectorStore.from_documents(chunks, load_embeddings())


def cite(document: Document) -> str:
    return f"{document.metadata['source']}, page {document.metadata['page']}"


def answer(question: str, store: InMemoryVectorStore, system: str) -> tuple[str, list[Document]]:
    sources = store.similarity_search(question, k=4)
    excerpts = "\n\n".join(f"[{cite(source)}]\n{source.page_content}" for source in sources)
    prompt = f"Document excerpts:\n{excerpts}\n\nQuestion: {question}"
    return ask(prompt, system=system), sources
