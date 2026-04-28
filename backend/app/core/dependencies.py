from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_async_db
from app.models import User, UserRole, UserStatus, AdminUser
from app.core.security import decode_token
from app.config import settings

import logging

logger = logging.getLogger(__name__)

security = HTTPBearer(auto_error=False)

ACCESS_TOKEN_COOKIE_KEY = "access_token"


async def extract_token_from_request(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[str]:
    if credentials:
        return credentials.credentials
    
    token = request.cookies.get(ACCESS_TOKEN_COOKIE_KEY)
    if token:
        return token
    
    return None


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_async_db)
) -> Optional[User]:
    token = await extract_token_from_request(request, credentials)
    
    if token is None:
        return None
    
    payload = decode_token(token)
    
    if payload is None:
        logger.warning("[AUDIT] Token解码失败")
        return None
    
    if payload.get("type") != "access":
        logger.warning(f"[AUDIT] Token类型错误: type={payload.get('type')}")
        return None
    
    user_id = payload.get("sub")
    if user_id is None:
        return None
    
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return None
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    return user


async def get_current_active_user(
    current_user: Optional[User] = Depends(get_current_user)
) -> User:
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供有效的认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if current_user.status != UserStatus.ACTIVE:
        logger.warning(f"[AUDIT] 用户账户非活跃状态: user_id={current_user.id}, status={current_user.status}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户账户已被禁用或暂停"
        )
    
    return current_user


async def get_current_admin_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_async_db)
) -> AdminUser:
    token = await extract_token_from_request(request, credentials)
    
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供有效的认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    payload = decode_token(token)
    
    if payload is None or payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    admin_id = payload.get("sub")
    if admin_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        admin_id = int(admin_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    result = await db.execute(select(AdminUser).where(AdminUser.id == admin_id))
    admin = result.scalar_one_or_none()
    
    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="管理员用户不存在",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return admin


def require_permission(*permissions: str):
    async def permission_checker(
        current_admin: AdminUser = Depends(get_current_admin_user)
    ):
        if current_admin.is_super_admin:
            return current_admin
        
        if not current_admin.role:
            logger.warning(f"[AUDIT] 管理员没有角色: admin_id={current_admin.id}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="没有访问权限"
            )
        
        admin_permissions = current_admin.role.permissions or []
        for permission in permissions:
            if permission in admin_permissions:
                return current_admin
        
        logger.warning(
            f"[AUDIT] 权限不足: admin_id={current_admin.id}, "
            f"required={permissions}, actual={admin_permissions}"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有访问权限"
        )
    
    return permission_checker
