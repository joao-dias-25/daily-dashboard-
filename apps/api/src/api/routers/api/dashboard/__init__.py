"""Caller-authenticated dashboard routes."""

from fastapi import HTTPException, params

from utils.mistral import CallerNotAuthenticatedError, caller_credentials


def require_authenticated_caller() -> None:
    """Require a caller token supplied by the authenticated apps gateway."""
    try:
        credentials = caller_credentials()
    except CallerNotAuthenticatedError as error:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error

    if credentials is None or not credentials.token.strip():
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )


dependencies: tuple[params.Depends, ...] = (params.Depends(require_authenticated_caller),)
