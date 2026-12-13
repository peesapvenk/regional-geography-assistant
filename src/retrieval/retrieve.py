import argparse

import chromadb

from src.common.config import COLLECTION_NAME, DATABASE_FOLDER, DATA_FOLDER
from src.common.openai_api import request_embeddings


def find_passages(collection, query_embedding):
    result_count = min(4, collection.count())
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=result_count,
        include=["documents", "metadatas", "distances"],
    )


def open_collection():
    database_path = DATA_FOLDER / DATABASE_FOLDER
    if not database_path.is_dir():
        raise SystemExit("Run `uv run --env-file .env python -m src.indexing.ingest` first.")

    client = chromadb.PersistentClient(path=str(database_path))
    collection = client.get_collection(name=COLLECTION_NAME, embedding_function=None)

    if collection.count() == 0:
        raise SystemExit("The sample database has no chunks to search.")
    return collection


def find_question_passages(collection, question):
    question = question.strip()
    if not question:
        raise SystemExit("Enter a question.")
    model = (collection.metadata or {}).get("embedding_model")
    if not model:
        raise SystemExit("The sample database is missing its embedding model.")

    embedding_results = request_embeddings([question], model=model)
    question_result = embedding_results[0]
    query_embedding = question_result["embedding"]
    return find_passages(collection, query_embedding)


def main():
    parser = argparse.ArgumentParser(description="Find passages in the textbook sample.")
    parser.add_argument("question", nargs="?", help="Question to search for, in quotes.")
    args = parser.parse_args()
    if args.question is not None and not args.question.strip():
        parser.error("Enter a question.")

    collection = open_collection()
    if args.question is None:
        example = collection.get(limit=1, include=["embeddings"])
        query_id = example["ids"][0]
        query_embedding = example["embeddings"][0].tolist()
        print(f"Using stored chunk {query_id} as the query.")
        results = find_passages(collection, query_embedding)
    else:
        results = find_question_passages(collection, args.question)

    documents = results["documents"][0]
    sources = results["metadatas"][0]
    distances = results["distances"][0]

    for document, source, distance in zip(documents, sources, distances):
        filename = source["filename"]
        page_number = source["pdf_page"]
        print(f"\n{filename}, PDF page {page_number} (distance {distance:.3f})")
        print(document[:250])


if __name__ == "__main__":
    main()
