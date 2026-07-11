# users.py handles your authentication system.

import uuid

from typing import Optional

from fastapi import Depends, Request

from fastapi_users import BaseUserManager, FastAPIUsers, UUIDIDMixin
from fastapi_users.authentication import(
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy
)
from fastapi_users.db import SQLAlchemyUserDatabase

from app.db import get_user_db
from app.models import User

SECRET = "dWpzK1gjyjhd_-f_vKY_e8cH8Z-XOOjrgSVBzzM112gt73npPqOSEwbxTP9w0xG8Evltus7wf3U3eaqeN3tFzA"

# Manages user-related authentication operations.
class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):

     # Secret used for password reset tokens.
    reset_password_token_secret = SECRET

    # Secret used for account verification tokens.
    verification_token_secret = SECRET

    # Runs automatically after a user registers.
    async def on_after_register(self, user : User, request : Optional[Request] = None):
        print(f"User {user.id} has registered.")

    # Runs after a password reset token is requested.
    async def on_after_forgot_password(self, user : User, token : str, request : Optional[Request] = None):
        print(f"User {user.id} has forgot their password. Resest token: {token}")

    # Runs after an account verification token is requested.
    async def on_after_request_verify(self, user : User, token : str, request : Optional[Request] = None):
        print(f"Verifiacation requested for user {user.id}. Verifiacation token: {token}")

# Provides UserManager to FastAPI Users.
async def get_user_manager(user_db : SQLAlchemyUserDatabase = Depends(get_user_db)):
    yield UserManager(user_db)

# Defines how the token is sent.
# The client sends it as:
# Authorization: Bearer <token>
bearer_transport = BearerTransport(tokenUrl="auth/jwt/login")


# Defines how JWT tokens are created and verified.
def get_jwt_strategy():
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)

# Combines Bearer transport and JWT strategy
# into one authentication backend.
auth_backend = AuthenticationBackend(
    name="jwt", 
    transport=bearer_transport,
    get_strategy=get_jwt_strategy
)

# Main FastAPI Users object.
# Connects :
# UserManager
#       +
# Authentication Backend
#       ↓
# FastAPIUsers
fastapi_users = FastAPIUsers[User, uuid.UUID](get_user_manager, auth_backends = [auth_backend])

# Dependency used to get the currently
# logged-in and active user.
current_active_user = fastapi_users.current_user(active=True)


# UserManager
#     ↓
# Manages user-related behavior


# BearerTransport
#     ↓
# How the token travels


# JWTStrategy
#     ↓
# How the token is created and checked


# AuthenticationBackend
#     ↓
# Combines transport + strategy