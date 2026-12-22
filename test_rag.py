import io

import pytest
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from pypdf import PdfWriter

import rag

WORDS = ["engine", "brakes", "battery"]


class FakeEmbeddings(Embeddings):
    """Embed texts by the known words they contain, so no model is downloaded."""

    def embed_query(self, text):
        return [float(word in text) for word in WORDS]

    def embed_documents(self, texts):
        return [self.embed_query(text) for text in texts]


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(rag, "load_embeddings", FakeEmbeddings)


def test_answer_cites_the_best_match(monkeypatch):
    prompts = []
    monkeypatch.setattr(rag, "ask", lambda prompt, system: prompts.append(prompt) or "Answer")
    store = rag.build_store(
        [Document(f"about {word}", metadata={"source": "manual.pdf", "page": i}) for i, word in enumerate(WORDS, 1)]
    )
    text, sources = rag.answer("my brakes squeak", store, "system")
    assert text == "Answer"
    assert rag.cite(sources[0]) == "manual.pdf, page 2"
    assert "[manual.pdf, page 2]\nabout brakes" in prompts[0]


def test_pdf_without_text_is_rejected():
    writer, buffer = PdfWriter(), io.BytesIO()
    writer.add_blank_page(200, 200)
    writer.write(buffer)
    with pytest.raises(ValueError, match="scanned"):
        rag.build_store(rag.read_pdf(buffer, "blank.pdf"))
