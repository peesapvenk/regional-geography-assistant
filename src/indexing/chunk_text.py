import json
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.common.config import DATA_FOLDER

DEFAULT_PAGES_PATH = DATA_FOLDER / "WRGTextbook.json"


def chunk_text(pages_path: Path = DEFAULT_PAGES_PATH) -> Path:
    if not pages_path.is_file():
        raise SystemExit("Run `uv run python -m src.indexing.read_pdf` first.")

    pages_json = pages_path.read_text(encoding="utf-8")
    page_records = json.loads(pages_json)
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

    # Split one page at a time so each chunk can cite a single page.
    chunks = []
    for page_record in page_records:
        filename = page_record["filename"]
        page_number = page_record["pdf_page"]
        page_text = page_record["text"]
        page_chunks = splitter.split_text(page_text)

        for chunk_number, chunk_text in enumerate(page_chunks, start=1):
            chunk_id = f"{filename}:{page_number}:{chunk_number}"
            chunk = {
                "chunk_id": chunk_id,
                "filename": filename,
                "pdf_page": page_number,
                "text": chunk_text,
            }
            chunks.append(chunk)

    chunks_path = pages_path.with_suffix(".chunks.json")
    chunks_json = json.dumps(chunks, ensure_ascii=False, indent=2)
    chunks_path.write_text(chunks_json + "\n", encoding="utf-8")
    print(f"Saved {len(chunks)} chunks to {chunks_path}")
    return chunks_path


if __name__ == "__main__":
    chunk_text()
