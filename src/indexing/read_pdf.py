import json
from pathlib import Path

from pypdf import PdfReader

from src.common.config import DATA_FOLDER

SHORT_PAGE_LIMIT = 100
DEFAULT_PDF_PATH = DATA_FOLDER / "WRGTextbook.pdf"


def extract_pdf(pdf_path: Path = DEFAULT_PDF_PATH) -> Path:
    reader = PdfReader(pdf_path)
    page_texts = []
    for page in reader.pages:
        page_text = page.extract_text().strip()
        page_texts.append(page_text)

    # Start page numbers at 1 so they match the PDF viewer's page counter.
    page_records = []
    total_characters = 0
    for page_number, page_text in enumerate(page_texts, start=1):
        character_count = len(page_text)
        total_characters += character_count
        if character_count < SHORT_PAGE_LIMIT:
            print(f"Review PDF page {page_number}: only {character_count} characters")

        page_record = {
            "filename": pdf_path.name,
            "pdf_page": page_number,
            "text": page_text,
        }
        page_records.append(page_record)

    combined_text = "\n\n".join(page_texts)
    text_path = pdf_path.with_suffix(".txt")
    text_path.write_text(combined_text, encoding="utf-8")

    pages_path = pdf_path.with_suffix(".json")
    pages_json = json.dumps(page_records, ensure_ascii=False, indent=2)
    pages_path.write_text(pages_json + "\n", encoding="utf-8")

    print(f"Read {len(page_texts)} pages. Saved text to: {text_path}")
    print(f"Extracted {total_characters:,} characters. Saved page records to: {pages_path}")
    return pages_path


if __name__ == "__main__":
    extract_pdf()
