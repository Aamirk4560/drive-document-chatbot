# 📁 Drive Document Chatbot

A Streamlit chatbot that answers questions about PDF files shared on Google Drive, using retrieval-augmented generation (RAG) with LangChain.

## Features

- Use one or more Google Drive links
- Chat history for the current session
- Answers name the documents and pages that were searched

## How it works

1. The app downloads the PDFs from their public links.
2. LangChain splits them into overlapping sections, which are embedded with `all-MiniLM-L6-v2` and kept in an in-memory vector store.
3. The 4 sections closest to the question are sent to a language model on Groq, which answers only from them.

## Getting started

You need Python 3.11 or newer.

```bash
git clone https://github.com/Aamirk4560/drive-document-chatbot.git
cd drive-document-chatbot
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # then add your API key to .env
streamlit run app.py
```

The app opens at http://localhost:8501.

## API key

The key is read from an environment variable and is never stored in the code.

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | Yes | Create one at https://console.groq.com/keys |
| `GROQ_MODEL` | No | Another [Groq model](https://console.groq.com/docs/models). The default is `openai/gpt-oss-20b` |

- **On your computer:** put the key in `.env`. Git ignores this file, so it is not uploaded.
- **On Hugging Face Spaces:** open the Space's **Settings**, then **Variables and secrets**, and add a **secret** named `GROQ_API_KEY`.
- **On Streamlit Community Cloud:** open the app's **Settings**, then **Secrets**, and add `GROQ_API_KEY = "your-key"`.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit chat interface |
| `drive.py` | Google Drive download |
| `rag.py` | PDF reading, search and answering |
| `llm.py` | Groq API wrapper |
| `test_drive.py`, `test_rag.py`, `test_llm.py` | Tests |
| `.env.example` | Template for the API key |

## Tests

```bash
pip install pytest
python -m pytest
```

The tests need no API key and make no paid requests.

## Limitations

- Files must be PDFs that anyone with the link can view.
- Each question is answered on its own, without the earlier chat messages.
- Scanned PDFs without selectable text are not supported.

## Author

Aamir Ali ([@Aamirk4560](https://github.com/Aamirk4560))
