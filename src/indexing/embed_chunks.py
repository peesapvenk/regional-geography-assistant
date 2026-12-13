import json
from itertools import batched
from pathlib import Path

from src.common.config import DATA_FOLDER
from src.common.openai_api import EMBEDDING_MODEL, request_embeddings

BATCH_SIZE = 25


def embed_chunks(
    chunks_path: Path = DATA_FOLDER / "WRGTextbook.chunks.json",
    *,
    limit: int | None = None,
) -> Path:
    if limit is not None and limit < 1:
        raise ValueError("The chunk limit must be at least 1.")
    if not chunks_path.is_file():
        raise SystemExit("Run `uv run python -m src.indexing.chunk_text` first.")

    chunks_json = chunks_path.read_text(encoding="utf-8")
    chunks = json.loads(chunks_json)
    selected_chunks = chunks[:limit]  # None selects every chunk.
    if not selected_chunks:
        raise SystemExit("The chunk file has no text to embed.")

    embedded_chunks = []
    for batch in batched(selected_chunks, BATCH_SIZE):
        texts = []
        for chunk in batch:
            texts.append(chunk["text"])
        results = request_embeddings(texts)

        for result in results:
            batch_index = result["index"]
            embedded_chunk = batch[batch_index].copy()
            embedded_chunk["embedding"] = result["embedding"]
            embedded_chunks.append(embedded_chunk)
        print(f"Embedded {len(embedded_chunks)} of {len(selected_chunks)} chunks.")

    output = {"model": EMBEDDING_MODEL, "chunks": embedded_chunks}
    output_path = chunks_path.parent / "WRGTextbook.sample-embeddings.json"
    output_json = json.dumps(output, ensure_ascii=False, indent=2)
    output_path.write_text(output_json + "\n", encoding="utf-8")
    print(f"Saved {len(embedded_chunks)} embeddings to {output_path}")
    return output_path


if __name__ == "__main__":
    embed_chunks(limit=5)
