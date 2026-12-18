from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def create_embeddings(chunks):
    embeddings = model.encode(chunks)

    return embeddings


if __name__ == "__main__":
    chunks = [
        "Employees are entitled to 18 days of annual leave.",
        "Working hours are from 9 AM to 6 PM."
    ]

    embeddings = create_embeddings(chunks)

    print("Embedding created successfully!")
    print("Number of embeddings:", len(embeddings))
    print("Embedding size:", len(embeddings[0]))