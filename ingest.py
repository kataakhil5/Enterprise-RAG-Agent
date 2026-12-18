from pathlib import Path

from src.ingestion.loader import load_text
from src.ingestion.chunker import split_document
from src.retrieval.vector_store import add_documents


DATA_FOLDER = Path("data/raw")


def main():

    files = []

    # TXT files
    files.extend(
        DATA_FOLDER.glob("*.txt")
    )

    # PDF files
    files.extend(
        DATA_FOLDER.glob("*.pdf")
    )

    if not files:

        print(
            "No .txt or .pdf files found."
        )

        return

    for file in files:

        print(
            f"\nProcessing: {file.name}"
        )

        documents = load_text(
            str(file)
        )

        for document in documents:

            chunks = split_document(
                document["text"]
            )

            add_documents(
                chunks,
                source=document["source"],
                page=document["page"]
            )

    print(
        "\nIngestion completed successfully!"
    )


if __name__ == "__main__":

    main()