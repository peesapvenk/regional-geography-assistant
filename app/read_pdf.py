from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader


def main():
    pdf_path = Path(__file__).resolve().parents[1] / "data" / "WRGTextbook.pdf"

    loader = PyPDFLoader(str(pdf_path))
    pages = loader.load()

    page_texts = []
    for page in pages:
        page_text = page.page_content
        page_texts.append(page_text)

    text = "\n\n".join(page_texts)

    output_path = pdf_path.with_suffix(".txt")
    output_path.write_text(text, encoding="utf-8")
    print(f"Read {len(pages)} pages. Saved text to: {output_path}")
    print(text[:1000])


if __name__ == "__main__":
    main()
