# defines your database table structure and the relationships between tables.
import uuid

from datetime import datetime

from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    ForeignKey
)

from sqlalchemy.dialects.postgresql import UUID

from sqlalchemy.orm import relationship

from fastapi_users.db import SQLAlchemyBaseUserTableUUID

from app.db import Base


# User database model.
#
# SQLAlchemyBaseUserTableUUID already provides:
# id
# email
# hashed_password
# is_active
# is_superuser
# is_verified
#
# So we do not need to create these columns manually.
class User(SQLAlchemyBaseUserTableUUID, Base):

    # One user can have many posts.
    #
    # Example:
    #
    # user.posts
    #      ↓
    # [Post1, Post2, Post3]
    posts = relationship("Post",back_populates="user")


class Post(Base):

    __tablename__ = "post"

    # Database table name


    id = Column(
        # Stores UUID objects like:
        # f3fcbad0-6f69-4d2d-9259-89916fa18b17
        UUID(as_uuid=True),

        # Unique identifier for every post.
        primary_key=True,

        # Automatically creates a new UUID whenever a new Post is created.
        default=uuid.uuid4
    )

    user_id = Column(
        UUID(as_uuid=True),

        ForeignKey("user.id"),

        nullable=False
    )

    # Stores the post caption.
    caption = Column(Text)

   # Stores the URL used to access the file. /uploads/cat.jpg
    url = Column(
        String,
        nullable=False
    )

    # Stores whether the uploaded file is an image or video.
    file_type = Column(
        String,
        nullable=False
    )

    # Stores the actual file name.
    # Example: dog.jpg
    file_name = Column(
        String,
        nullable=False
    )

    # Stores when the post was created.
    create_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    # Important:
    # default=datetime.utcnow
    # NOT: default=datetime.utcnow()
    #
    # We give SQLAlchemy the function.
    # SQLAlchemy calls it whenever a new post is created.


    # Gives access to the User object that owns this post.
    # Example: post.user or post.user.email
    user = relationship("User", back_populates="posts")
