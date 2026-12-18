import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"

embedding_model = SentenceTransformer(MODEL_NAME)

client = chromadb.PersistentClient(path="vector_db")

collection = client.get_or_create_collection(
    name="knowledge_base"
)


def add_documents(
    chunks,
    source="unknown",
    page=None,
    user_id=None
):
    if not chunks:
        print("No chunks to add.")
        return

    embeddings = embedding_model.encode(
        chunks
    ).tolist()

    ids = [
        f"user_{user_id}_{source}_page_{page}_chunk_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "user_id": str(user_id) if user_id is not None else "global",
            "source": source,
            "page": page,
            "chunk": i
        }
        for i in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(
        f"Added {len(chunks)} chunks "
        f"from {source}, "
        f"user={user_id}, "
        f"page={page}"
    )


def get_collection():
    return collection