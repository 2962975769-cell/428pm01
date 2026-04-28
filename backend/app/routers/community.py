from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_, func, desc
import logging

from app.database import get_async_db
from app.models import Post, Comment, Like, Follow, User
from app.schemas.community import (
    PostResponse,
    PostCreate,
    PostUpdate,
    CommentResponse,
    CommentCreate
)
from app.schemas.common import ResponseModel, SuccessResponse, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_active_user, get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/posts", response_model=PaginatedResponse[PostResponse])
async def get_posts(
    category: Optional[str] = None,
    tag: Optional[str] = None,
    featured: Optional[bool] = None,
    pagination: PaginationParams = Depends(),
    current_user: Optional[User] = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(Post).where(Post.is_published == True)
    
    if category:
        query = query.where(Post.category == category)
    
    if tag:
        query = query.where(Post.tags.contains([tag]))
    
    if featured:
        query = query.where(Post.is_featured == True)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(Post.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query.options(
        selectinload(Post.user)
    ))
    posts = result.scalars().unique().all()
    
    post_responses = []
    for post in posts:
        post_dict = PostResponse.model_validate(post).model_dump()
        if post.user:
            post_dict["author"] = {
                "id": post.user.id,
                "username": post.user.username,
                "nickname": post.user.nickname,
                "avatar": post.user.avatar
            }
        post_responses.append(PostResponse(**post_dict))
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=post_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.get("/posts/{post_id}", response_model=ResponseModel[PostResponse])
async def get_post(
    post_id: int,
    current_user: Optional[User] = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Post).options(
            selectinload(Post.user),
            selectinload(Post.comments).options(
                selectinload(Comment.user)
            )
        ).where(Post.id == post_id)
    )
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="帖子不存在"
        )
    
    if not post.is_published:
        if not current_user or current_user.id != post.user_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="帖子不存在"
            )
    
    post.view_count += 1
    await db.commit()
    await db.refresh(post)
    
    post_dict = PostResponse.model_validate(post).model_dump()
    if post.user:
        post_dict["author"] = {
            "id": post.user.id,
            "username": post.user.username,
            "nickname": post.user.nickname,
            "avatar": post.user.avatar
        }
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=PostResponse(**post_dict)
    )

@router.post("/posts", response_model=ResponseModel[PostResponse])
async def create_post(
    post_data: PostCreate,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    post = Post(
        user_id=current_user.id,
        pet_id=post_data.pet_id,
        title=post_data.title,
        content=post_data.content,
        images=post_data.images or [],
        videos=post_data.videos or [],
        tags=post_data.tags or [],
        category=post_data.category,
        is_published=post_data.is_published,
        language=post_data.language or "zh-CN"
    )
    db.add(post)
    await db.commit()
    await db.refresh(post)
    
    post_dict = PostResponse.model_validate(post).model_dump()
    post_dict["author"] = {
        "id": current_user.id,
        "username": current_user.username,
        "nickname": current_user.nickname,
        "avatar": current_user.avatar
    }
    
    return ResponseModel(
        success=True,
        code=200,
        message="帖子创建成功",
        data=PostResponse(**post_dict)
    )

@router.put("/posts/{post_id}", response_model=ResponseModel[PostResponse])
async def update_post(
    post_id: int,
    post_data: PostUpdate,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Post).where(
            Post.id == post_id,
            Post.user_id == current_user.id
        )
    )
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="帖子不存在"
        )
    
    update_data = post_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(post, key, value)
    
    await db.commit()
    await db.refresh(post)
    
    post_dict = PostResponse.model_validate(post).model_dump()
    post_dict["author"] = {
        "id": current_user.id,
        "username": current_user.username,
        "nickname": current_user.nickname,
        "avatar": current_user.avatar
    }
    
    return ResponseModel(
        success=True,
        code=200,
        message="帖子更新成功",
        data=PostResponse(**post_dict)
    )

@router.delete("/posts/{post_id}", response_model=ResponseModel[SuccessResponse])
async def delete_post(
    post_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Post).where(
            Post.id == post_id,
            Post.user_id == current_user.id
        )
    )
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="帖子不存在"
        )
    
    await db.delete(post)
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="帖子删除成功",
        data=SuccessResponse()
    )

@router.post("/posts/{post_id}/like", response_model=ResponseModel[SuccessResponse])
async def like_post(
    post_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    post_result = await db.execute(
        select(Post).where(Post.id == post_id)
    )
    post = post_result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="帖子不存在"
        )
    
    existing_like = await db.execute(
        select(Like).where(
            Like.post_id == post_id,
            Like.user_id == current_user.id
        )
    )
    if existing_like.scalar_one_or_none():
        return ResponseModel(
            success=True,
            code=200,
            message="已点赞",
            data=SuccessResponse()
        )
    
    like = Like(
        post_id=post_id,
        user_id=current_user.id,
        target_type="post",
        target_id=post_id
    )
    db.add(like)
    
    post.like_count += 1
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="点赞成功",
        data=SuccessResponse()
    )

@router.delete("/posts/{post_id}/like", response_model=ResponseModel[SuccessResponse])
async def unlike_post(
    post_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    like_result = await db.execute(
        select(Like).where(
            Like.post_id == post_id,
            Like.user_id == current_user.id
        )
    )
    like = like_result.scalar_one_or_none()
    
    if not like:
        return ResponseModel(
            success=True,
            code=200,
            message="未点赞",
            data=SuccessResponse()
        )
    
    await db.delete(like)
    
    post_result = await db.execute(
        select(Post).where(Post.id == post_id)
    )
    post = post_result.scalar_one_or_none()
    if post:
        post.like_count = max(0, post.like_count - 1)
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="取消点赞成功",
        data=SuccessResponse()
    )

@router.post("/posts/{post_id}/comments", response_model=ResponseModel[CommentResponse])
async def create_comment(
    post_id: int,
    comment_data: CommentCreate,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    post_result = await db.execute(
        select(Post).where(Post.id == post_id)
    )
    post = post_result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="帖子不存在"
        )
    
    if comment_data.parent_id:
        parent_result = await db.execute(
            select(Comment).where(Comment.id == comment_data.parent_id)
        )
        parent = parent_result.scalar_one_or_none()
        if not parent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="父评论不存在"
            )
    
    comment = Comment(
        post_id=post_id,
        user_id=current_user.id,
        parent_id=comment_data.parent_id,
        content=comment_data.content,
        images=comment_data.images or []
    )
    db.add(comment)
    
    post.comment_count += 1
    await db.commit()
    await db.refresh(comment)
    
    comment_dict = CommentResponse.model_validate(comment).model_dump()
    comment_dict["author"] = {
        "id": current_user.id,
        "username": current_user.username,
        "nickname": current_user.nickname,
        "avatar": current_user.avatar
    }
    
    return ResponseModel(
        success=True,
        code=200,
        message="评论创建成功",
        data=CommentResponse(**comment_dict)
    )

@router.delete("/comments/{comment_id}", response_model=ResponseModel[SuccessResponse])
async def delete_comment(
    comment_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Comment).where(
            Comment.id == comment_id,
            Comment.user_id == current_user.id
        )
    )
    comment = result.scalar_one_or_none()
    
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评论不存在"
        )
    
    post_result = await db.execute(
        select(Post).where(Post.id == comment.post_id)
    )
    post = post_result.scalar_one_or_none()
    if post:
        post.comment_count = max(0, post.comment_count - 1)
    
    await db.delete(comment)
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="评论删除成功",
        data=SuccessResponse()
    )

@router.get("/me/posts", response_model=PaginatedResponse[PostResponse])
async def get_my_posts(
    pagination: PaginationParams = Depends(),
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(Post).where(Post.user_id == current_user.id)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(Post.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    posts = result.scalars().all()
    
    post_responses = []
    for post in posts:
        post_dict = PostResponse.model_validate(post).model_dump()
        post_dict["author"] = {
            "id": current_user.id,
            "username": current_user.username,
            "nickname": current_user.nickname,
            "avatar": current_user.avatar
        }
        post_responses.append(PostResponse(**post_dict))
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=post_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )
