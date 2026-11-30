"""Things routes ask FastAPI to provide: a database session, an admin check."""

from __future__ import annotations

import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from ..config import settings
from ..db import get_session

SessionDep = Annotated[Session, Depends(get_session)]


def require_admin(x_admin_token: Annotated[str | None, Header()] = None) -> None:
    """Allow the request only with the right X-Admin-Token header.

    Good enough while you are the only editor. Replace with real accounts (and
    per-user tokens) before anyone else gets write access.
    """
    if x_admin_token is None or not secrets.compare_digest(x_admin_token, settings.admin_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or wrong X-Admin-Token header",
        )


AdminOnly = Depends(require_admin)
