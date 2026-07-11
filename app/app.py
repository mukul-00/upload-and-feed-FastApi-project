# this app.py -> Runs and connects the whole application

from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.db import create_db_and_table
from app.users import auth_backend, fastapi_users
from app.schemas import UserCreate, UserRead, UserUpdate
from app.posts import router as posts_router

from app.posts import router


UPLOAD_DIR = "uploads"

# Create uploads folder if it does not exist
os.makedirs(UPLOAD_DIR, exist_ok=True)


# Create database tables when app starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_table()
    yield

# Create the main FastAPI application.
app = FastAPI(lifespan=lifespan)


app.include_router(router)

# =========== Authentication routes ==========================

# Login and logout routes.
# Example:
# /auth/jwt/login
# /auth/jwt/logout
app.include_router(fastapi_users.get_auth_router(auth_backend), prefix="/auth/jwt", tags=["auth"])

# Uses: UserCreate -> data received from client
#       UserRead   -> data returned to client
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate), prefix="/auth", tags=["auth"])

app.include_router(fastapi_users.get_reset_password_router(), prefix="/auth", tags=["auth"])

app.include_router(fastapi_users.get_verify_router(UserRead), prefix="/auth", tags=["auth"])

app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate), prefix="/users", tags=["users"])


# Connect all post routes to the main application.
# Example:
# /upload
# /feed
# /post/{post_id}
app.include_router(posts_router)


# Allow browser to access uploaded files
app.mount(
    "/uploads",
    StaticFiles(directory=UPLOAD_DIR),
    name="uploads"
)

# app.py
#    │
#    ├── Create FastAPI app
#    │
#    ├── Run startup code
#    │
#    ├── Connect authentication routes
#    │
#    ├── Connect post routes
#    │
#    └── Make uploaded files accessible