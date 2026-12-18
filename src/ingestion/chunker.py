from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_document(text: str):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = splitter.split_text(text)

    return chunks


if __name__ == "__main__":
    with open("data/raw/sample.txt", "r", encoding="utf-8") as file:
        text = file.read()

    chunks = split_document(text)

    print(f"Total chunks: {len(chunks)}")

    for i, chunk in enumerate(chunks[:3], start=1):
        print(f"\n--- CHUNK {i} ---")
        print(chunk)