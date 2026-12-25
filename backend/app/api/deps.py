"""Dependencies shared by the routes."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.database import get_db


def get_current_user_id() -> str:
    """StyleAI has a single user. Replace this function to add accounts.

    The value matches items saved by earlier versions.
    """
    return "test-user"


Db = Annotated[Session, Depends(get_db)]
UserId = Annotated[str, Depends(get_current_user_id)]
