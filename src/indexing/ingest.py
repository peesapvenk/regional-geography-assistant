import argparse

from src.indexing.chunk_text import chunk_text
from src.indexing.embed_chunks import embed_chunks
from src.indexing.read_pdf import extract_pdf
from src.indexing.store_embeddings import store_embeddings


def main():
    parser = argparse.ArgumentParser(description="Index textbook chunks for retrieval.")
    parser.add_argument(
        "--limit", type=int,
        help="Maximum number of chunks to index. Defaults to all chunks.",
    )
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be at least 1.")

    pages_path = extract_pdf()
    chunks_path = chunk_text(pages_path)
    embeddings_path = embed_chunks(chunks_path, limit=args.limit)
    store_embeddings(embeddings_path)


if __name__ == "__main__":
    main()
