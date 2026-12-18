from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException,
    Depends
)

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from pydantic import BaseModel

from pathlib import Path

import shutil
import json

from src.agent.agent import graph

from src.ingestion.loader import load_text
from src.ingestion.chunker import split_document

from src.retrieval.vector_store import (
    add_documents,
    delete_documents
)

from src.auth.routes import router as auth_router
from src.auth.dependencies import get_current_user

from src.database.database import (
    create_conversation,
    get_conversations,
    get_conversation,
    update_conversation_title,
    delete_conversation,
    create_message,
    get_messages,
    create_document,
    get_documents,
    delete_document
)

from langchain_core.messages import HumanMessage


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="JARVIS - Enterprise AI Knowledge Agent",
    description=(
        "Production-style AI assistant with "
        "RAG, LangGraph, Calculator, General AI, "
        "persistent conversations, document upload "
        "and authentication."
    ),
    version="4.2.0"
)


# ============================================================
# AUTHENTICATION ROUTES
# ============================================================

app.include_router(
    auth_router
)


# ============================================================
# FRONTEND
# ============================================================

FRONTEND_FOLDER = Path(
    "frontend"
).resolve()

app.mount(
    "/static",
    StaticFiles(
        directory=str(
            FRONTEND_FOLDER
        )
    ),
    name="static"
)


@app.get(
    "/app",
    include_in_schema=False
)
def frontend_app():

    return FileResponse(
        FRONTEND_FOLDER / "index.html"
    )


# ============================================================
# DATA FOLDER
# ============================================================

DATA_FOLDER = Path(
    "data/raw"
)

DATA_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# REQUEST MODELS
# ============================================================

class ChatRequest(BaseModel):

    question: str

    conversation_id: int | None = None

    filename: str | None = None


class CreateConversationRequest(BaseModel):

    title: str = "New Chat"


class RenameConversationRequest(BaseModel):

    title: str


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "status": "online",
        "service": "JARVIS - Enterprise AI Knowledge Agent",
        "version": "4.2.0",
        "message": (
            "API is running. "
            "Open /app for the frontend."
        ),
        "features": [
            "Authentication",
            "Persistent Conversations",
            "Multiple Chats",
            "General AI",
            "RAG",
            "Calculator",
            "User-Specific RAG",
            "LangGraph",
            "Document Upload",
            "Persistent Documents",
            "Document Vector Deletion",
            "User Sessions"
        ]
    }


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": (
            "JARVIS - Enterprise AI Knowledge Agent"
        ),
        "components": {
            "api": "online",
            "agent": "online",
            "rag": "online",
            "calculator": "online",
            "general_ai": "online",
            "vector_database": "online",
            "authentication": "online",
            "conversations": "persistent",
            "user_specific_documents": "enabled",
            "document_database": "online",
            "vector_deletion": "enabled"
        }
    }


# ============================================================
# CURRENT USER
# ============================================================

@app.get("/me")
def me(
    current_user=Depends(
        get_current_user
    )
):

    return {
        "success": True,
        "user": {
            "id": current_user["id"],
            "name": current_user["name"],
            "email": current_user["email"]
        }
    }


# ============================================================
# CREATE CONVERSATION
# ============================================================

@app.post("/conversations")
def create_new_conversation(
    request: CreateConversationRequest,
    current_user=Depends(
        get_current_user
    )
):

    title = request.title.strip()

    if not title:
        title = "New Chat"

    conversation_id = create_conversation(
        user_id=current_user["id"],
        title=title
    )

    return {
        "success": True,
        "conversation": {
            "id": conversation_id,
            "title": title
        }
    }


# ============================================================
# LIST CONVERSATIONS
# ============================================================

@app.get("/conversations")
def list_conversations(
    current_user=Depends(
        get_current_user
    )
):

    conversations = get_conversations(
        current_user["id"]
    )

    return {
        "success": True,
        "conversations": [
            {
                "id": conversation["id"],
                "title": conversation["title"],
                "created_at": conversation["created_at"],
                "updated_at": conversation["updated_at"]
            }
            for conversation in conversations
        ]
    }


# ============================================================
# GET SINGLE CONVERSATION
# ============================================================

@app.get(
    "/conversations/{conversation_id}"
)
def get_single_conversation(
    conversation_id: int,
    current_user=Depends(
        get_current_user
    )
):

    conversation = get_conversation(
        conversation_id,
        current_user["id"]
    )

    if not conversation:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    messages = get_messages(
        conversation_id
    )

    return {
        "success": True,

        "conversation": {
            "id": conversation["id"],
            "title": conversation["title"],
            "created_at": conversation["created_at"],
            "updated_at": conversation["updated_at"]
        },

        "messages": [
            {
                "id": message["id"],
                "role": message["role"],
                "content": message["content"],
                "tool_used": message["tool_used"],
                "sources": (
                    json.loads(
                        message["sources"]
                    )
                    if message["sources"]
                    else []
                ),
                "created_at": message["created_at"]
            }

            for message in messages
        ]
    }


# ============================================================
# RENAME CONVERSATION
# ============================================================

@app.put(
    "/conversations/{conversation_id}"
)
def rename_conversation(
    conversation_id: int,
    request: RenameConversationRequest,
    current_user=Depends(
        get_current_user
    )
):

    conversation = get_conversation(
        conversation_id,
        current_user["id"]
    )

    if not conversation:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    title = request.title.strip()

    if not title:

        raise HTTPException(
            status_code=400,
            detail=(
                "Conversation title "
                "cannot be empty."
            )
        )

    update_conversation_title(
        conversation_id,
        current_user["id"],
        title
    )

    return {
        "success": True,
        "message": (
            "Conversation renamed successfully."
        ),
        "conversation_id": conversation_id,
        "title": title
    }


# ============================================================
# DELETE CONVERSATION
# ============================================================

@app.delete(
    "/conversations/{conversation_id}"
)
def remove_conversation(
    conversation_id: int,
    current_user=Depends(
        get_current_user
    )
):

    conversation = get_conversation(
        conversation_id,
        current_user["id"]
    )

    if not conversation:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    delete_conversation(
        conversation_id,
        current_user["id"]
    )

    return {
        "success": True,
        "message": (
            "Conversation deleted successfully."
        )
    }


# ============================================================
# CHAT
# ============================================================

@app.post("/chat")
def chat(
    request: ChatRequest,
    current_user=Depends(
        get_current_user
    )
):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )


    # --------------------------------------------------------
    # VALIDATE SELECTED FILE
    # --------------------------------------------------------

    selected_filename = None

    if request.filename:

        selected_filename = Path(
            request.filename
        ).name

        user_documents = get_documents(
            current_user["id"]
        )

        allowed_filenames = {
            document["filename"]
            for document in user_documents
        }

        if selected_filename not in allowed_filenames:

            raise HTTPException(
                status_code=403,
                detail=(
                    "You do not have access "
                    "to this document."
                )
            )


    # --------------------------------------------------------
    # CONVERSATION
    # --------------------------------------------------------

    if request.conversation_id is None:

        conversation_id = create_conversation(
            user_id=current_user["id"],
            title=question[:50]
        )

    else:

        conversation_id = (
            request.conversation_id
        )

        conversation = get_conversation(
            conversation_id,
            current_user["id"]
        )

        if not conversation:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )


    # --------------------------------------------------------
    # PREVIOUS MESSAGES
    # --------------------------------------------------------

    previous_messages = get_messages(
        conversation_id
    )

    conversation_history = []

    for message in previous_messages:

        conversation_history.append(
            {
                "role": message["role"],
                "content": message["content"]
            }
        )


    # --------------------------------------------------------
    # LOGGING
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("[API] JARVIS CHAT REQUEST")
    print("=" * 70)

    print(
        f"[API] User ID: "
        f"{current_user['id']}"
    )

    print(
        f"[API] User: "
        f"{current_user['email']}"
    )

    print(
        f"[API] Conversation: "
        f"{conversation_id}"
    )

    print(
        f"[API] Question: "
        f"{question}"
    )

    print(
        f"[API] Selected file: "
        f"{selected_filename}"
    )


    # --------------------------------------------------------
    # RUN AGENT
    # --------------------------------------------------------

    try:

        result = graph.invoke(
            {
                "messages": [
                    HumanMessage(
                        content=question
                    )
                ],

                "question": question,

                "user_id": current_user[
                    "id"
                ],

                "filename": selected_filename,

                "conversation_history":
                    conversation_history
            }
        )

    except Exception as e:

        print(
            f"[API] Agent error: {e}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Agent execution failed: "
                f"{str(e)}"
            )
        )


    # --------------------------------------------------------
    # ANSWER
    # --------------------------------------------------------

    answer = result.get(
        "answer"
    )

    if not answer:

        messages = result.get(
            "messages",
            []
        )

        if messages:

            answer = str(
                messages[-1].content
            )

        else:

            answer = (
                "No answer returned."
            )


    # --------------------------------------------------------
    # TOOL
    # --------------------------------------------------------

    tool_used = result.get(
        "tool_used",
        "UNKNOWN"
    )


    # --------------------------------------------------------
    # SOURCES
    # --------------------------------------------------------

    sources = result.get(
        "sources",
        []
    )


    # --------------------------------------------------------
    # SAVE USER MESSAGE
    # --------------------------------------------------------

    create_message(
        conversation_id=conversation_id,
        role="user",
        content=question,
        tool_used=None,
        sources=None
    )


    # --------------------------------------------------------
    # SAVE ASSISTANT MESSAGE
    # --------------------------------------------------------

    create_message(
        conversation_id=conversation_id,
        role="assistant",
        content=answer,
        tool_used=tool_used,
        sources=json.dumps(
            sources
        )
    )


    # --------------------------------------------------------
    # UPDATE TITLE
    # --------------------------------------------------------

    conversation = get_conversation(
        conversation_id,
        current_user["id"]
    )

    if conversation:

        current_title = (
            conversation["title"]
        )

        if (
            current_title == "New Chat"
            or not current_title
        ):

            update_conversation_title(
                conversation_id,
                current_user["id"],
                question[:50]
            )


    # --------------------------------------------------------
    # LOG RESULT
    # --------------------------------------------------------

    print(
        f"[API] Tool used: "
        f"{tool_used}"
    )

    print(
        f"[API] Sources: "
        f"{sources}"
    )

    print(
        f"[API] Answer: "
        f"{answer}"
    )

    print("=" * 70)


    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    return {
        "success": True,
        "conversation_id": conversation_id,
        "question": question,
        "answer": answer,
        "tool_used": tool_used,
        "sources": sources,
        "filename": selected_filename
    }


# ============================================================
# DOCUMENT LIST
# ============================================================

@app.get("/documents")
def list_documents(
    current_user=Depends(
        get_current_user
    )
):

    documents = get_documents(
        current_user["id"]
    )

    return {
        "success": True,
        "documents": [
            {
                "id": document["id"],
                "filename": document["filename"],
                "created_at": document["created_at"]
            }

            for document in documents
        ]
    }


# ============================================================
# DOCUMENT UPLOAD
# ============================================================

@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user=Depends(
        get_current_user
    )
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )


    # --------------------------------------------------------
    # FILE TYPE
    # --------------------------------------------------------

    allowed_extensions = {
        ".pdf",
        ".txt"
    }

    extension = Path(
        file.filename
    ).suffix.lower()

    if extension not in allowed_extensions:

        raise HTTPException(
            status_code=400,
            detail=(
                "Only PDF and TXT files "
                "are supported."
            )
        )


    # --------------------------------------------------------
    # SAFE FILENAME
    # --------------------------------------------------------

    safe_filename = Path(
        file.filename
    ).name


    # --------------------------------------------------------
    # USER FOLDER
    # --------------------------------------------------------

    user_folder = (
        DATA_FOLDER
        / str(
            current_user["id"]
        )
    )

    user_folder.mkdir(
        parents=True,
        exist_ok=True
    )


    file_path = (
        user_folder
        / safe_filename
    )


    # --------------------------------------------------------
    # SAVE FILE
    # --------------------------------------------------------

    try:

        with file_path.open(
            "wb"
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )


        # ----------------------------------------------------
        # LOAD DOCUMENT
        # ----------------------------------------------------

        documents = load_text(
            str(file_path)
        )


        total_chunks = 0


        # ----------------------------------------------------
        # CREATE VECTORS
        # ----------------------------------------------------

        for document in documents:

            chunks = split_document(
                document["text"]
            )


            add_documents(
                chunks=chunks,

                source=document[
                    "source"
                ],

                page=document[
                    "page"
                ],

                user_id=current_user[
                    "id"
                ]
            )


            total_chunks += len(
                chunks
            )


        # ----------------------------------------------------
        # SAVE DOCUMENT RECORD
        # ----------------------------------------------------

        document_id = create_document(
            user_id=current_user["id"],
            filename=safe_filename,
            file_path=str(file_path)
        )


        print()
        print("=" * 60)

        print(
            "[UPLOAD] Document uploaded"
        )

        print(
            f"[UPLOAD] Document ID: "
            f"{document_id}"
        )

        print(
            f"[UPLOAD] User ID: "
            f"{current_user['id']}"
        )

        print(
            f"[UPLOAD] Filename: "
            f"{safe_filename}"
        )

        print(
            f"[UPLOAD] Chunks: "
            f"{total_chunks}"
        )

        print("=" * 60)


        return {
            "success": True,

            "document_id":
                document_id,

            "filename":
                safe_filename,

            "chunks_added":
                total_chunks,

            "message": (
                "Document uploaded and "
                "indexed successfully."
            )
        }


    except Exception as e:

        print(
            f"[API] Upload error: {e}"
        )

        # ----------------------------------------------------
        # CLEAN UP FILE IF UPLOAD/INDEXING FAILS
        # ----------------------------------------------------

        try:

            if file_path.exists():

                file_path.unlink()

        except Exception as cleanup_error:

            print(
                f"[API] Upload cleanup error: "
                f"{cleanup_error}"
            )

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


    finally:

        await file.close()


# ============================================================
# DELETE DOCUMENT
# ============================================================

@app.delete(
    "/documents/{document_id}"
)
def remove_document(
    document_id: int,
    current_user=Depends(
        get_current_user
    )
):

    # --------------------------------------------------------
    # FIND DOCUMENT
    # --------------------------------------------------------

    documents = get_documents(
        current_user["id"]
    )

    document = next(
        (
            item
            for item in documents
            if item["id"] == document_id
        ),
        None
    )


    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )


    filename = document["filename"]

    user_id = current_user["id"]


    # --------------------------------------------------------
    # DELETE CHROMA VECTORS FIRST
    # --------------------------------------------------------
    #
    # We do this BEFORE deleting the database record
    # or physical file.
    #
    # If vector deletion fails, the document remains
    # intact and can be retried.
    #
    # --------------------------------------------------------

    try:

        deleted_vectors = delete_documents(
            source=filename,
            user_id=user_id
        )

        print(
            f"[DOCUMENT] Deleted "
            f"{deleted_vectors} Chroma vectors."
        )

    except Exception as e:

        print(
            f"[DOCUMENT] Chroma deletion failed: "
            f"{e}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Could not delete the document "
                "from the vector database. "
                "The document was not deleted."
            )
        )


    # --------------------------------------------------------
    # DELETE DATABASE RECORD
    # --------------------------------------------------------

    deleted = delete_document(
        document_id=document_id,
        user_id=user_id
    )


    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )


    # --------------------------------------------------------
    # DELETE PHYSICAL FILE
    # --------------------------------------------------------

    try:

        document_path = Path(
            document["file_path"]
        )

        if document_path.exists():

            document_path.unlink()

    except Exception as e:

        print(
            f"[API] Could not delete "
            f"physical file: {e}"
        )


    # --------------------------------------------------------
    # LOGGING
    # --------------------------------------------------------

    print()
    print("=" * 60)

    print(
        "[DOCUMENT] Document deleted"
    )

    print(
        f"[DOCUMENT] ID: "
        f"{document_id}"
    )

    print(
        f"[DOCUMENT] User ID: "
        f"{user_id}"
    )

    print(
        f"[DOCUMENT] Filename: "
        f"{filename}"
    )

    print(
        f"[DOCUMENT] Chroma vectors deleted: "
        f"{deleted_vectors}"
    )

    print("=" * 60)


    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    return {
        "success": True,
        "document_id": document_id,
        "filename": filename,
        "deleted_vectors": deleted_vectors,
        "message": (
            "Document and its vector data "
            "deleted successfully."
        )
    }