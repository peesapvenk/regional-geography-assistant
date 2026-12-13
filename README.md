# World Regional Geography Assistant

Ask questions about content in the *World Regional Geography* textbook in your browser. The app finds relevant passages in a local ChromaDB index and uses them to generate an answer with PDF page citations.

NOTE THAT THIS IS A WORK IN PROGRESS.

## 1. Set up the project

Install [uv](https://docs.astral.sh/uv/getting-started/installation/). The project requires Python 3.13 or later and uses Python 3.13 by default through `.python-version`.

From the project folder, install the locked dependencies and prepare the local files. The examples use PowerShell.

Open `.env` and set `OPENAI_API_KEY` to your [OpenAI API key](https://platform.openai.com/api-keys). The project needs API access to `text-embedding-3-small` and `gpt-5.4-mini`. [OpenAI API setup and billing](https://developers.openai.com/api/docs/quickstart)

Download [*World Regional Geography* (PDF)](https://caitiefinlayson.com/WRGTextbook.pdf) and save it under `data/WRGTextbook.pdf`.

Git ignores `.env` and `data/`, which hold your key, textbook, and generated index.

## 2. Ingest and index the textbook content

Run the full pipeline once from the project folder.

```powershell
uv run --env-file .env python -m src.indexing.ingest
```

The command extracts text and PDF page numbers, splits the text into chunks, sends every chunk to OpenAI in batches of up to 25, and writes the index to `data/chroma_sample/`.

For a quick sample run, add `--limit 5` to index just the first five chunks. The index persists across app restarts. Rerunning ingestion requests embeddings again for the selected chunks and updates their existing IDs in ChromaDB.

## 3. Run the browser app to ask questions

```powershell
uv run --env-file .env python main.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000), enter a question, and click **Ask a question**.

## Attribution

This project uses [*World Regional Geography*](https://caitiefinlayson.com/worldregional/) by Caitlin (Caitie) Finlayson as its knowledge source. The textbook is licensed under the [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License (CC BY-NC-SA 4.0)](https://creativecommons.org/licenses/by-nc-sa/4.0/), except where otherwise noted. The textbook's content has been processed through text extraction, chunking and embedding generation for use in a Retrieval-Augmented Generation (RAG) application. This project is intended for non-commercial, educational purposes. Any adaptations of the textbook content that are shared are subject to the original license terms.
