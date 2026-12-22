import io

import streamlit as st
from pypdf.errors import PyPdfError

from drive import DriveError, download_pdf
from llm import LLMError
from rag import answer, build_store, cite, read_pdf

DEFAULT_LINKS = ["https://drive.google.com/file/d/1JPf0XvDhn8QoDOlZDrxCOpu4WzKFESNz/view?usp=sharing"]
SYSTEM_PROMPT = (
    "Answer using only the document excerpts provided and mention the pages you used. "
    "If the excerpts do not contain the answer, say so."
)

st.set_page_config(page_title="Drive Document Chatbot", page_icon="📁")
st.title("📁 Drive Document Chatbot")
st.write("Chat with PDF files that are shared on Google Drive.")


@st.cache_resource(ttl=3600, max_entries=5, show_spinner="Reading the documents...")
def load_store(links: tuple[str, ...]):
    chunks = []
    for number, link in enumerate(links, start=1):
        chunks += read_pdf(io.BytesIO(download_pdf(link)), f"Document {number}")
    return build_store(chunks)


links_text = st.sidebar.text_area("Google Drive links, one per line", "\n".join(DEFAULT_LINKS), height=150)
st.sidebar.caption("Each file must be a PDF that anyone with the link can view.")
links = tuple(line.strip() for line in links_text.splitlines() if line.strip())
if not links:
    st.info("Add at least one Google Drive link in the sidebar.")
    st.stop()

try:
    store = load_store(links)
except (DriveError, PyPdfError, ValueError) as error:
    st.error(str(error))
    st.stop()

if st.session_state.get("links") != links:
    st.session_state.links = links
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).markdown(message["content"])

if question := st.chat_input("Ask about the documents"):
    st.chat_message("user").markdown(question)
    try:
        with st.spinner("Searching the documents..."):
            text, sources = answer(question, store, SYSTEM_PROMPT)
    except LLMError as error:
        st.error(str(error))
    else:
        pages = "; ".join(dict.fromkeys(cite(source) for source in sources))
        text = f"{text}\n\n*Searched: {pages}*"
        st.chat_message("assistant").markdown(text)
        st.session_state.messages += [
            {"role": "user", "content": question},
            {"role": "assistant", "content": text},
        ]
