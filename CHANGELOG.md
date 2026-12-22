# Changelog

## First GitHub version

Changes from the original [Hugging Face Space](https://huggingface.co/spaces/aamirk4560/RAG_Based_Drive_doc_chatbot):

- Drive links can be changed in the app. Before, a single link was fixed in the code. That link is still the default.
- Documents are processed once. Before, they were downloaded and processed again for every question.
- Private or missing files give a clear message.
- Replaced requirements that only work with an NVIDIA graphics card or are no longer maintained.
- Removed the API key from the files, and replaced the AI model that Groq has shut down.
- Added tests.
