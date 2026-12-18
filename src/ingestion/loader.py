from pathlib import Path
from pypdf import PdfReader


def load_text(file_path: str):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    # ==============================
    # TXT
    # ==============================

    if extension == ".txt":

        text = file_path.read_text(
            encoding="utf-8"
        )

        return [
            {
                "text": text,
                "source": file_path.name,
                "page": None
            }
        ]

    # ==============================
    # PDF
    # ==============================

    elif extension == ".pdf":

        reader = PdfReader(str(file_path))

        documents = []

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):

            text = page.extract_text() or ""

            if text.strip():

                documents.append(
                    {
                        "text": text,
                        "source": file_path.name,
                        "page": page_number
                    }
                )

        return documents

    else:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )