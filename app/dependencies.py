from fastapi import WebSocket, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from jose import jwt, JWTError
from typing import AsyncGenerator, Optional
import os

from database.database import AsyncSessionLocal
from models.models import User

# JWT конфиг
SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = os.getenv("JWT_ALGORITHM")


# --- Асинхронная сессия ---
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


# --- Получение текущего пользователя по токену ---
async def get_current_user(token: str, db: AsyncSession = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await db.execute(select(User).where(User.username == username))
    user: Optional[User] = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception
    return user


# --- Получение пользователя для WebSocket ---
async def get_current_user_ws(websocket: WebSocket, db: AsyncSession) -> Optional[User]:
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=1008)
        return None

    try:
        user = await get_current_user(token, db)
        return user
    except HTTPException:
        await websocket.close(code=1008)
        return None


# async def get_current_user_ws(websocket: WebSocket, db=Depends(get_db)):
#     token = websocket.query_params.get("token")
#     if token is None:
#         await websocket.close(code=1008) 
#         return
#     try:
#         return await get_current_user(token, db)
#     except HTTPException:
#         await websocket.close(code=1008)