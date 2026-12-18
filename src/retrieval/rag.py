import os

from dotenv import load_dotenv
from groq import Groq

from src.retrieval.retriever import search


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found in .env"
    )

groq_client = Groq(
    api_key=api_key
)

MODEL_NAME = "openai/gpt-oss-20b"


def generate_answer(
    query,
    user_id=None,
    filename=None
):
    """
    Generate an answer using only the
    documents available to the user.

    user_id:
        Limits retrieval to the user's documents.

    filename:
        Optional. Limits retrieval to one
        specific uploaded document.
    """

    query = query.strip()

    if not query:
        return (
            "Please enter a question.",
            []
        )

    print()
    print("=" * 60)
    print("[RAG] GENERATING ANSWER")
    print("=" * 60)
    print(f"[RAG] Question: {query}")
    print(f"[RAG] User ID: {user_id}")
    print(f"[RAG] Filename: {filename}")

    # --------------------------------------------------
    # RETRIEVE DOCUMENTS
    # --------------------------------------------------

    documents, metadatas, distances = search(
        query=query,
        top_k=5,
        user_id=user_id,
        filename=filename
    )

    if not documents:

        print(
            "[RAG] No matching documents found."
        )

        return (
            "I don't have enough information "
            "in the knowledge base.",
            []
        )

    # --------------------------------------------------
    # BUILD CONTEXT
    # --------------------------------------------------

    context_parts = []

    sources = []

    for document, metadata in zip(
        documents,
        metadatas
    ):

        if not metadata:
            metadata = {}

        source = metadata.get(
            "source",
            "Unknown"
        )

        page = metadata.get(
            "page"
        )

        if page is not None:
            location = (
                f"{source}, Page {page}"
            )
        else:
            location = source

        context_parts.append(
            f"SOURCE: {location}\n"
            f"CONTENT:\n{document}"
        )

        if location not in sources:
            sources.append(location)

    context = "\n\n".join(
        context_parts
    )

    # --------------------------------------------------
    # PROMPT
    # --------------------------------------------------

    prompt = f"""
You are JARVIS, an enterprise AI knowledge
assistant.

Your job is to answer the user's question
using ONLY the document content provided
below.

DOCUMENT CONTENT
================

{context}

================

USER QUESTION
=============

{query}

IMPORTANT RULES

1. Use ONLY the provided document content.

2. Do NOT invent information.

3. Do NOT use information from your
   general knowledge.

4. If the answer exists in the documents,
   answer it directly and clearly.

5. If the question asks about a specific
   uploaded document, use the content from
   that document.

6. If the user asks to summarize a document,
   summarize only the retrieved document
   content.

7. If the user asks to print, list, or show
   information from a document, reproduce
   the relevant document content instead of
   answering from general knowledge.

8. If the requested information is not
   present in the provided documents, say:

   "I don't have enough information in
   the knowledge base."

9. Keep the answer concise unless the user
   asks for detailed information.

10. Never mention documents that were not
    included in the provided context.

ANSWER:
"""

    # --------------------------------------------------
    # GROQ
    # --------------------------------------------------

    try:

        response = (
            groq_client
            .chat
            .completions
            .create(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are JARVIS, "
                            "a document-grounded "
                            "enterprise AI assistant."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0
            )
        )

        answer = (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

    except Exception as e:

        print(
            f"[RAG] Groq error: {e}"
        )

        return (
            "I was unable to generate an "
            "answer right now.",
            sources
        )

    print()
    print("[RAG] ANSWER:")
    print(answer)

    print()
    print("[RAG] SOURCES:")

    for source in sources:
        print(
            f"- {source}"
        )

    print("=" * 60)

    return answer, sources


def rag_answer(
    query,
    user_id=None,
    filename=None
):
    return generate_answer(
        query=query,
        user_id=user_id,
        filename=filename
    )


if __name__ == "__main__":

    question = input(
        "Ask a question: "
    )

    answer, sources = generate_answer(
        question
    )

    print()
    print(
        "--- AI ANSWER ---"
    )

    print(answer)

    print()
    print(
        "--- SOURCES ---"
    )

    if sources:

        for source in sources:
            print(
                f"- {source}"
            )

    else:

        print(
            "- No sources found"
        )