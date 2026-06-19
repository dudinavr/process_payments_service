from typing import Annotated
from fastapi import Depends

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import get_session

DBSessionDep = Annotated[AsyncSession, Depends(get_session)]
