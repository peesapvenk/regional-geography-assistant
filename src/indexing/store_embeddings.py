import json
from pathlib import Path

import chromadb

from src.common.config import COLLECTION_NAME, DATABASE_FOLDER, DATA_FOLDER


def store_embeddings(sample_path: Path = DATA_FOLDER / "WRGTextbook.sample-embeddings.json") -> None:
    if not sample_path.is_file():
        raise SystemExit("Run `uv run --env-file .env python -m src.indexing.embed_chunks` first.")

    sample_json = sample_path.read_text(encoding="utf-8")
    sample = json.loads(sample_json)
    chunks = sample["chunks"]
    if not chunks:
        raise SystemExit("The sample file has no embeddings to store.")

    chunk_ids = []
    embeddings = []
    texts = []
    sources = []
    for chunk in chunks:
        chunk_ids.append(chunk["chunk_id"])
        embeddings.append(chunk["embedding"])
        texts.append(chunk["text"])
        source = {
            "filename": chunk["filename"],
            "pdf_page": chunk["pdf_page"],
        }
        source_url = chunk.get("source_url")
        if source_url:
            source["source_url"] = source_url
        sources.append(source)

    database_path = sample_path.parent / DATABASE_FOLDER
    client = chromadb.PersistentClient(path=str(database_path))
    model = sample["model"]
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}},
        metadata={"embedding_model": model},
    )
    if (collection.metadata or {}).get("embedding_model") != model:
        raise SystemExit("The sample uses a different model from the stored embeddings.")

    collection.upsert(ids=chunk_ids, embeddings=embeddings, documents=texts, metadatas=sources)
    print(f"The sample database contains {collection.count()} chunks at {database_path}")


if __name__ == "__main__":
    store_embeddings()
