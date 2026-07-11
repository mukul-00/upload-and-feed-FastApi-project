# Defines the shape of data entering and leaving the API 
# API data structure
import uuid

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from fastapi_users import schemas


# Response format for a Post.
#
# This describes what post data should look like
# when returned by the API.
class PostResponse(BaseModel):

    id: UUID

    caption: str | None

    url: str

    file_type: str

    file_name: str

    create_at: datetime


    # Allows Pydantic to read data
    # directly from SQLAlchemy objects.
    model_config = ConfigDict(
        from_attributes=True
    )


# Defines user data returned in API responses.
#
# BaseUser already contains fields like:
#
# id
# email
# is_active
# is_superuser
# is_verified
class UserRead(schemas.BaseUser[uuid.UUID]):
    pass

# why we write uuid.UUIS -> bcz it tells that id : UUID not INT

# Data accepted when creating/registering a user.
#
# Includes fields such as:
#
# email
# password
class UserCreate(schemas.BaseUserCreate):
    pass


# Data accepted when updating a user.
class UserUpdate(schemas.BaseUserUpdate):
    pass