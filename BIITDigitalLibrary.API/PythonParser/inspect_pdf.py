import argparse
import hashlib
import json
import sys
from pathlib import Path

import pymupdf

def inspect_pdf(pdf_path: Path) -> dict:
    if not pdf_path.is_file():
        raise ValueError("PDF file does not exist.")

    sha256 = hashlib.sha256()

    with pdf_path.open("rb") as file:
        if file.read(5) != b"%PDF-":
            raise ValueError("Invalid PDF signature.")

        file.seek(0)

        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    with pymupdf.open(str(pdf_path)) as document:
        if not document.is_pdf:
            raise ValueError("The selected file is not a PDF.")

        if document.needs_pass:
            raise ValueError("Password-protected PDFs are unsupported.")

        page_count = document.page_count

        if page_count < 1:
            raise ValueError("PDF contains no pages.")

    return {
        "Sha256": sha256.hexdigest(),
        "PageCount": page_count,
        "FileSizeBytes": pdf_path.stat().st_size
    }

def main():
    parser = argparse.ArgumentParser(
        description="Inspect PDF without modifying it."
    )

    parser.add_argument("pdf_path")
    args = parser.parse_args()

    try:
        result = inspect_pdf(Path(args.pdf_path))
        print(json.dumps(result))
        return 0

    except Exception as error:
        print(str(error), file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())