from fastapi import Header, HTTPException

from src.auth.auth import authenticate_token


def get_current_user(authorization: str | None = Header(default=None)):

    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid authorization format."
        )

    token = authorization.replace(
        "Bearer ",
        "",
        1
    ).strip()

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Authentication token is missing."
        )

    user = authenticate_token(token)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session."
        )

    return user
    