from pathlib import Path

import pymupdf


def extract_text(file_path: str) -> str:
    """
    Extract text from PDF or TXT files.

    Args:
        file_path: Path of the uploaded document.

    Returns:
        Extracted text as a string.

    Raises:
        ValueError: If the file format is unsupported
                    or the document contains no readable text.
    """

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".txt":
        text = path.read_text(encoding="utf-8-sig")

    elif extension == ".pdf":
        with pymupdf.open(path) as pdf:
            text = "\n".join(
                page.get_text()
                for page in pdf
            )

    else:
        raise ValueError("Only PDF and TXT files are supported.")

    text = text.strip()

    if not text:
        raise ValueError("No readable text found in the document.")

    return text