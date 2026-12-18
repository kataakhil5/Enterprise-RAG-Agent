import sqlite3
import hashlib
import secrets
from pathlib import Path
from datetime import datetime


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

DATABASE_PATH = Path(
    "enterprise_ai.db"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    conn = sqlite3.connect(
        DATABASE_PATH
    )

    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# DATABASE INITIALIZATION
# ============================================================

def initialize_database():

    conn = get_connection()

    cursor = conn.cursor()


    # --------------------------------------------------------
    # USERS
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            name TEXT NOT NULL,

            email TEXT NOT NULL UNIQUE,

            password_hash TEXT NOT NULL,

            created_at TEXT NOT NULL
        )
        """
    )


    # --------------------------------------------------------
    # SESSIONS
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            token TEXT NOT NULL UNIQUE,

            created_at TEXT NOT NULL,

            FOREIGN KEY (
                user_id
            )
            REFERENCES users(id)
            ON DELETE CASCADE
        )
        """
    )


    # --------------------------------------------------------
    # CONVERSATIONS
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS conversations (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            title TEXT NOT NULL,

            created_at TEXT NOT NULL,

            updated_at TEXT NOT NULL,

            FOREIGN KEY (
                user_id
            )
            REFERENCES users(id)
            ON DELETE CASCADE
        )
        """
    )


    # --------------------------------------------------------
    # MESSAGES
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            conversation_id INTEGER NOT NULL,

            role TEXT NOT NULL,

            content TEXT NOT NULL,

            tool_used TEXT,

            sources TEXT,

            created_at TEXT NOT NULL,

            FOREIGN KEY (
                conversation_id
            )
            REFERENCES conversations(id)
            ON DELETE CASCADE
        )
        """
    )


    # --------------------------------------------------------
    # DOCUMENTS
    # --------------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS documents (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id INTEGER NOT NULL,

            filename TEXT NOT NULL,

            file_path TEXT NOT NULL,

            created_at TEXT NOT NULL,

            FOREIGN KEY (
                user_id
            )
            REFERENCES users(id)
            ON DELETE CASCADE
        )
        """
    )


    conn.commit()

    conn.close()


# ============================================================
# INITIALIZE DATABASE
# ============================================================

initialize_database()


# ============================================================
# PASSWORD HASHING
# ============================================================

def hash_password(
    password
):

    salt = secrets.token_bytes(
        16
    )

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        100000
    )

    return (
        salt.hex()
        + ":"
        + password_hash.hex()
    )


def verify_password(
    password,
    stored_hash
):

    try:

        salt_hex, hash_hex = (
            stored_hash.split(":")
        )

        salt = bytes.fromhex(
            salt_hex
        )

        expected_hash = bytes.fromhex(
            hash_hex
        )

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            100000
        )

        return secrets.compare_digest(
            actual_hash,
            expected_hash
        )

    except Exception:

        return False


# ============================================================
# USER FUNCTIONS
# ============================================================

def create_user(
    name,
    email,
    password
):

    password_hash = hash_password(
        password
    )

    created_at = datetime.now().isoformat()

    conn = get_connection()

    cursor = conn.cursor()

    try:

        cursor.execute(
            """
            INSERT INTO users
            (
                name,
                email,
                password_hash,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                email,
                password_hash,
                created_at
            )
        )

        user_id = cursor.lastrowid

        conn.commit()

        return user_id

    finally:

        conn.close()


def get_user_by_email(
    email
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            email,
            password_hash,
            created_at
        FROM users
        WHERE email = ?
        """,
        (email,)
    )

    row = cursor.fetchone()

    conn.close()

    if not row:
        return None

    return dict(row)


def get_user_by_id(
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            name,
            email,
            password_hash,
            created_at
        FROM users
        WHERE id = ?
        """,
        (user_id,)
    )

    row = cursor.fetchone()

    conn.close()

    if not row:
        return None

    return dict(row)


# ============================================================
# SESSION FUNCTIONS
# ============================================================

def create_session(
    user_id
):

    token = secrets.token_urlsafe(
        32
    )

    created_at = datetime.now().isoformat()

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO sessions
        (
            user_id,
            token,
            created_at
        )
        VALUES (?, ?, ?)
        """,
        (
            user_id,
            token,
            created_at
        )
    )

    conn.commit()

    conn.close()

    return token


def get_user_by_token(
    token
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            users.id,
            users.name,
            users.email,
            users.password_hash,
            users.created_at
        FROM users
        INNER JOIN sessions
            ON users.id = sessions.user_id
        WHERE sessions.token = ?
        """,
        (token,)
    )

    row = cursor.fetchone()

    conn.close()

    if not row:
        return None

    return dict(row)


def delete_session(
    token
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM sessions
        WHERE token = ?
        """,
        (token,)
    )

    conn.commit()

    conn.close()


# ============================================================
# CONVERSATION FUNCTIONS
# ============================================================

def create_conversation(
    user_id,
    title="New Chat"
):

    now = datetime.now().isoformat()

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO conversations
        (
            user_id,
            title,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            user_id,
            title,
            now,
            now
        )
    )

    conversation_id = cursor.lastrowid

    conn.commit()

    conn.close()

    return conversation_id


def get_conversations(
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            user_id,
            title,
            created_at,
            updated_at
        FROM conversations
        WHERE user_id = ?
        ORDER BY updated_at DESC
        """,
        (user_id,)
    )

    rows = cursor.fetchall()

    conn.close()

    return [
        dict(row)
        for row in rows
    ]


def get_conversation(
    conversation_id,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            user_id,
            title,
            created_at,
            updated_at
        FROM conversations
        WHERE id = ?
        AND user_id = ?
        """,
        (
            conversation_id,
            user_id
        )
    )

    row = cursor.fetchone()

    conn.close()

    if not row:
        return None

    return dict(row)


def update_conversation_title(
    conversation_id,
    user_id,
    title
):

    now = datetime.now().isoformat()

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE conversations
        SET
            title = ?,
            updated_at = ?
        WHERE id = ?
        AND user_id = ?
        """,
        (
            title,
            now,
            conversation_id,
            user_id
        )
    )

    conn.commit()

    conn.close()


def delete_conversation(
    conversation_id,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM conversations
        WHERE id = ?
        AND user_id = ?
        """,
        (
            conversation_id,
            user_id
        )
    )

    conn.commit()

    conn.close()


# ============================================================
# MESSAGE FUNCTIONS
# ============================================================

def create_message(
    conversation_id,
    role,
    content,
    tool_used=None,
    sources=None
):

    created_at = datetime.now().isoformat()

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO messages
        (
            conversation_id,
            role,
            content,
            tool_used,
            sources,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            conversation_id,
            role,
            content,
            tool_used,
            sources,
            created_at
        )
    )

    message_id = cursor.lastrowid


    cursor.execute(
        """
        UPDATE conversations
        SET updated_at = ?
        WHERE id = ?
        """,
        (
            created_at,
            conversation_id
        )
    )


    conn.commit()

    conn.close()

    return message_id


def get_messages(
    conversation_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            conversation_id,
            role,
            content,
            tool_used,
            sources,
            created_at
        FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
        """,
        (conversation_id,)
    )

    rows = cursor.fetchall()

    conn.close()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# DOCUMENT FUNCTIONS
# ============================================================

def create_document(
    user_id,
    filename,
    file_path
):

    created_at = datetime.now().isoformat()

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO documents
        (
            user_id,
            filename,
            file_path,
            created_at
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            user_id,
            filename,
            file_path,
            created_at
        )
    )

    document_id = cursor.lastrowid

    conn.commit()

    conn.close()

    return document_id


def get_documents(
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            user_id,
            filename,
            file_path,
            created_at
        FROM documents
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    rows = cursor.fetchall()

    conn.close()

    return [
        dict(row)
        for row in rows
    ]


def get_document(
    document_id,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            id,
            user_id,
            filename,
            file_path,
            created_at
        FROM documents
        WHERE id = ?
        AND user_id = ?
        """,
        (
            document_id,
            user_id
        )
    )

    row = cursor.fetchone()

    conn.close()

    if not row:
        return None

    return dict(row)


def delete_document(
    document_id,
    user_id
):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM documents
        WHERE id = ?
        AND user_id = ?
        """,
        (
            document_id,
            user_id
        )
    )

    deleted = (
        cursor.rowcount > 0
    )

    conn.commit()

    conn.close()

    return deleted