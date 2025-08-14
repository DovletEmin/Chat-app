# Chat App (FastAPI + PostgreSQL)

![Python](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)

Простой чат на **FastAPI** с JWT-аутентификацией и хранением данных в **PostgreSQL**.  
Проект использует асинхронный SQLAlchemy (AsyncIO) и WebSocket для обмена сообщениями в реальном времени.

---

## 🚀 Основные возможности

- Регистрация новых пользователей
- Логин с JWT-аутентификацией
- WebSocket чат для обмена сообщениями
- Асинхронное подключение к PostgreSQL
- Безопасное хранение паролей с bcrypt
- Поддержка OpenAPI документации `/docs`

---

## 🛠 Технологии

- Python 3.12
- FastAPI
- SQLAlchemy (AsyncIO)
- PostgreSQL
- Alembic (миграции)
- passlib (bcrypt)
- python-dotenv
- WebSocket

---

## ⚡ Установка

1. Клонируем репозиторий:

```bash
git clone https://github.com/DovletEmin/Chat-app.git
cd Chat-app
```

2. Создаём и активируем виртуальное окружение:

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / MacOS
source venv/bin/activate
```

3. Устанавливаем зависимости:

```bash
pip install -r requirements.txt
```

4. Создаём .env файл:

```env
DATABASE_URL=postgresql+asyncpg://chat_user:chatpassword@localhost:5432/chat_db
JWT_SECRET=your_secret_key
JWT_ALGORITHM=HS256
```

5. Применяем миграции базы данных:

```bash
alembic upgrade head
```

▶️ Запуск проекта

```bash
uvicorn app.main:app --reload
```

После запуска:

- API: http://127.0.0.1:8000
- Документация OpenAPI: http://127.0.0.1:8000/docs
- WebSocket чат: ws://127.0.0.1:8000/ws/chat?token=<JWT_TOKEN>

📬 Контакты:

- Разработчик: Dovlet Eminov
- Email: dovlet.eminov26.02@gmail.com
