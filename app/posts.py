import os
import shutil
import uuid

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile
)

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db import get_async_session
from app.models import Post, User
from app.users import current_active_user




UPLOAD_DIR = "uploads"


router = APIRouter(tags=["posts"])


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    caption: str = Form(""),
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    try:
        file_path = os.path.join(
            UPLOAD_DIR,
            file.filename
        )

        # Save file in uploads folder
        with open(file_path, "wb") as saved_file:
            shutil.copyfileobj(
                file.file,
                saved_file
            )

        # Check whether uploaded file is a video or image
        file_type = (
            "video"
            if file.content_type.startswith("video/")
            else "image"
        )

        # Create new post
        post = Post(
            user_id=user.id,
            caption=caption,
            url=f"/uploads/{file.filename}",
            file_type=file_type,
            file_name=file.filename
        )


        # Save post in database
        session.add(post)

        await session.commit()

        await session.refresh(post)

        return post

    except Exception as e:
        await session.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        file.file.close()


@router.get("/feed")
async def get_feed(
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user),
):
    # Get all posts (newest first)
    result = await session.execute(
        select(Post).order_by(Post.create_at.desc())
    )

    posts = result.scalars().all()

    # Get only the user IDs that appear in the feed.
    user_ids = {post.user_id for post in posts}

    # Get only those users.
    result = await session.execute(
        select(User).where(User.id.in_(user_ids))
    )

    users = result.scalars().all()

    # Map:
    # user_id -> email
    user_dict = {
        user.id: user.email
        for user in users
    }

    feed = []

    for post in posts:

        feed.append({
            "id": str(post.id),
            "user_id": str(post.user_id),
            "caption": post.caption,
            "url": post.url,
            "file_type": post.file_type,
            "file_name": post.file_name,
            "create_at": post.create_at.isoformat(),
            "is_owner": post.user_id == user.id,
            "email": user_dict.get(post.user_id, "Unknown")
        })

    return {"posts": feed}


@router.delete("/post/{post_id}")
async def delete_post(
    post_id: str,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user)
):
    try:
        # Convert post ID from string to UUID
        post_uuid = uuid.UUID(post_id)


        # Find the post in database
        result = await session.execute(
            select(Post).where(
                Post.id == post_uuid
            )
        )


        # Get Post object, or None if not found
        post = result.scalar_one_or_none()


        # Return error if post does not exist
        if not post:
            raise HTTPException(
                status_code=404,
                detail="Post not found"
            )


        # Only the owner can delete the post
        if post.user_id != user.id:
            raise HTTPException(
                status_code=403,
                detail="You don't have permission to delete this post"
            )


        # Create path of the uploaded file
        file_path = os.path.join(
            UPLOAD_DIR,
            post.file_name
        )


        # Delete image or video from uploads folder
        if os.path.exists(file_path):
            os.remove(file_path)


        # Delete post from database
        await session.delete(post)

        await session.commit()


        return {
            "success": True,
            "message": "Post deleted successfully"
        }


    # Runs when post_id is not a valid UUID
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid post ID"
        )