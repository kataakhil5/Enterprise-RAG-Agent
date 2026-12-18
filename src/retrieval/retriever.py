import chromadb
from sentence_transformers import SentenceTransformer


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_NAME = "all-MiniLM-L6-v2"

VECTOR_DB_PATH = "vector_db"

COLLECTION_NAME = "knowledge_base"


# ============================================================
# EMBEDDING MODEL
# ============================================================

embedding_model = SentenceTransformer(
    MODEL_NAME
)


# ============================================================
# CHROMADB
# ============================================================

client = chromadb.PersistentClient(
    path=VECTOR_DB_PATH
)


collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


# ============================================================
# ADD DOCUMENTS
# ============================================================

def add_documents(
    chunks,
    source="unknown",
    page=None,
    user_id=None
):
    """
    Add document chunks to ChromaDB.

    Each chunk receives metadata containing:
    - user_id
    - source
    - page
    - chunk number
    """

    if not chunks:

        print(
            "[VECTOR STORE] "
            "No chunks to add."
        )

        return


    embeddings = embedding_model.encode(
        chunks
    ).tolist()


    ids = [
        (
            f"user_{user_id}_"
            f"{source}_"
            f"page_{page}_"
            f"chunk_{i}"
        )
        for i in range(
            len(chunks)
        )
    ]


    metadatas = [

        {
            "user_id": (
                str(user_id)
                if user_id is not None
                else "global"
            ),

            "source": source,

            "page": page,

            "chunk": i
        }

        for i in range(
            len(chunks)
        )
    ]


    collection.upsert(

        ids=ids,

        documents=chunks,

        embeddings=embeddings,

        metadatas=metadatas
    )


    print(
        f"[VECTOR STORE] Added "
        f"{len(chunks)} chunks | "
        f"source={source} | "
        f"user={user_id} | "
        f"page={page}"
    )


# ============================================================
# DELETE DOCUMENT VECTORS
# ============================================================

def delete_documents(
    source,
    user_id
):
    """
    Delete all ChromaDB vectors belonging
    to one user's document.

    The combination of:
        user_id + source

    identifies the uploaded document.

    This prevents one user from deleting
    another user's vectors.
    """

    if not source:

        raise ValueError(
            "Document source is required."
        )


    if user_id is None:

        raise ValueError(
            "User ID is required."
        )


    user_id_string = str(
        user_id
    )


    print()
    print(
        "=" * 60
    )

    print(
        "[VECTOR STORE] "
        "DELETE DOCUMENT"
    )

    print(
        f"[VECTOR STORE] "
        f"User ID: {user_id_string}"
    )

    print(
        f"[VECTOR STORE] "
        f"Source: {source}"
    )


    # --------------------------------------------------------
    # FIND MATCHING VECTORS
    # --------------------------------------------------------

    try:

        results = collection.get(

            where={
                "$and": [
                    {
                        "user_id":
                            user_id_string
                    },
                    {
                        "source":
                            source
                    }
                ]
            }

        )

    except Exception as e:

        print(
            "[VECTOR STORE] "
            f"Could not find vectors: {e}"
        )

        raise


    ids = results.get(
        "ids",
        []
    )


    print(
        f"[VECTOR STORE] "
        f"Matching vectors: {len(ids)}"
    )


    # --------------------------------------------------------
    # DELETE VECTORS
    # --------------------------------------------------------

    if ids:

        try:

            collection.delete(
                ids=ids
            )

        except Exception as e:

            print(
                "[VECTOR STORE] "
                f"Vector deletion failed: {e}"
            )

            raise


        print(
            "[VECTOR STORE] "
            f"Deleted {len(ids)} vectors."
        )

    else:

        print(
            "[VECTOR STORE] "
            "No matching vectors found."
        )


    print(
        "=" * 60
    )


    return len(ids)


# ============================================================
# GET COLLECTION
# ============================================================

def get_collection():

    return collection


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print(
        "JARVIS Vector Store"
    )

    print(
        f"Collection: "
        f"{COLLECTION_NAME}"
    )

    print(
        f"Total vectors: "
        f"{collection.count()}"
    )