from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from typing import Optional
from typing import AsyncGenerator
from sqlalchemy.future import select
import os
import asyncio

from database.database import Base, engine, AsyncSessionLocal
from models.models import User
from .schemas import UserCreate, UserOut, Token
from .dependencies import get_current_user_ws
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Создаем задачу после старта сервера
@app.on_event("startup")
async def on_startup():
    asyncio.create_task(init_models())

# --- Конфиг для паролей ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- Хранение активных WebSocket подключений ---
active_connections: dict[str, WebSocket] = {}

# --- JWT настройки ---
SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = os.getenv("JWT_ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# --- Создание асинхронной сессии ---
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

# --- Работа с паролями ---
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# --- Создание JWT токена ---
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# --- Регистрация пользователя ---
@app.post("/register", response_model=UserOut)
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        User.__table__.select().where(User.username == user.username)
    )
    db_user = result.scalar_one_or_none()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = get_password_hash(user.password)
    new_user = User(username=user.username, hashed_password=hashed_password)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

# --- Логин пользователя ---
@app.post("/login", response_model=Token)
async def login(user: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == user.username))
    db_user = result.scalar_one_or_none()  # <- это возвращает объект User или None

    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(data={"sub": db_user.username})
    return {"access_token": token, "token_type": "bearer"}

# --- WebSocket для чата ---
@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    async with AsyncSessionLocal() as db:
        user = await get_current_user_ws(websocket, db)
        if not user:
            return

        await websocket.accept()
        active_connections[user.username] = websocket

        try:
            while True:
                data = await websocket.receive_text()
                # Отправляем всем подключенным пользователям
                for connection in active_connections.values():
                    await connection.send_text(f"{user.username}: {data}")
        except WebSocketDisconnect:
            active_connections.pop(user.username, None)
