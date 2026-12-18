import hashlib
import hmac
import secrets

from src.database.database import (
    create_user,
    get_user_by_email,
    create_session,
    get_user_by_token,
    delete_session
)


# =========================================================
# PASSWORD HASHING
# =========================================================

def hash_password(password):

    salt = secrets.token_bytes(32)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        200000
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
            200000
        )

        return hmac.compare_digest(
            actual_hash,
            expected_hash
        )

    except Exception:

        return False


# =========================================================
# REGISTER
# =========================================================

def register_user(
    name,
    email,
    password
):

    name = name.strip()

    email = email.strip().lower()

    if not name:

        return False, "Name is required."

    if not email:

        return False, "Email is required."

    if "@" not in email:

        return False, "Enter a valid email address."

    if len(password) < 8:

        return (
            False,
            "Password must contain at least 8 characters."
        )

    existing_user = get_user_by_email(
        email
    )

    if existing_user:

        return (
            False,
            "An account with this email already exists."
        )

    password_hash = hash_password(
        password
    )

    try:

        user_id = create_user(
            name=name,
            email=email,
            password_hash=password_hash
        )

        return (
            True,
            {
                "id": user_id,
                "name": name,
                "email": email
            }
        )

    except Exception:

        return (
            False,
            "Unable to create the account."
        )


# =========================================================
# LOGIN
# =========================================================

def login_user(
    email,
    password
):

    email = email.strip().lower()

    user = get_user_by_email(
        email
    )

    if not user:

        return (
            False,
            "Invalid email or password."
        )

    if not verify_password(
        password,
        user["password_hash"]
    ):

        return (
            False,
            "Invalid email or password."
        )

    token = secrets.token_urlsafe(
        48
    )

    create_session(
        user_id=user["id"],
        token=token
    )

    return (
        True,
        {
            "token": token,
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"]
            }
        }
    )


# =========================================================
# AUTHENTICATE SESSION
# =========================================================

def authenticate_token(token):

    if not token:

        return None

    return get_user_by_token(
        token
    )


# =========================================================
# LOGOUT
# =========================================================

def logout_user(token):

    if token:

        delete_session(
            token
        )