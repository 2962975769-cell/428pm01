from typing import Optional
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
import logging

from app.database import get_async_db
from app.models import User, UserRole, UserStatus
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserRegister,
    UserResponse,
    UserLoginResponse,
    MFAVerifyRequest,
    MFASetupResponse,
    PasswordChangeRequest,
    PasswordResetRequest
)
from app.schemas.common import ResponseModel, SuccessResponse, ErrorResponse
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_mfa_secret,
    verify_mfa_token,
    generate_email_verification_token,
    verify_email_verification_token,
    generate_sms_verification_code
)
from app.core.dependencies import get_current_user, get_current_active_user
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer(auto_error=False)

async def send_email_verification(email: str, token: str):
    logger.info(f"发送邮件验证: {email}, token: {token}")

async def send_sms_verification(phone: str, code: str):
    logger.info(f"发送短信验证码: {phone}, code: {code}")

@router.post("/register", response_model=ResponseModel[UserResponse])
async def register(
    user_data: UserRegister,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db)
):
    try:
        existing_user = await db.execute(
            select(User).where(
                or_(User.username == user_data.username,
                User.email == user_data.email
            )
        )
        if existing_user.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名或邮箱已存在"
            )
        
        user = User(
            username=user_data.username,
            email=user_data.email,
            phone=user_data.phone,
            password_hash=get_password_hash(user_data.password),
            nickname=user_data.nickname,
            gender=user_data.gender,
            birthday=user_data.birthday,
            preferred_language=user_data.preferred_language,
            role=UserRole.USER,
            status=UserStatus.PENDING_VERIFICATION
        )
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        verification_token = generate_email_verification_token(user.email)
        background_tasks.add_task(send_email_verification, user.email, verification_token)
        
        return ResponseModel(
            success=True,
            code=200,
            message="注册成功，请验证邮箱",
            data=UserResponse.model_validate(user)
        )
        
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名或邮箱已存在"
        )
    except Exception as e:
        await db.rollback()
        logger.error(f"注册失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败"
        )

@router.post("/login", response_model=ResponseModel[UserLoginResponse])
async def login(
    login_data: UserLogin,
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(User).where(
            or_(User.username == login_data.username,
                User.email == login_data.username)
        )
    )
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    if user.status == UserStatus.SUSPENDED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账户已被暂停"
        )
    
    if user.mfa_enabled:
        if not login_data.mfa_code:
            return ResponseModel(
                success=True,
                code=200,
                message="需要多因子认证",
                data=UserLoginResponse(
                    access_token="",
                    refresh_token="",
                    user=UserResponse.model_validate(user),
                    mfa_required=True
                )
            )
        
        if not verify_mfa_token(user.mfa_secret, login_data.mfa_code):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="多因子认证码错误"
            )
    
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    
    user.last_login_at = __import__('datetime').datetime.utcnow()
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="登录成功",
        data=UserLoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user=UserResponse.model_validate(user),
            mfa_required=False
        )
    )

@router.post("/refresh-token", response_model=ResponseModel[dict])
async def refresh_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_async_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供有效的刷新令牌"
        )
    
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )
    
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌"
        )
    
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if user is None or user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已禁用"
        )
    
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    
    return ResponseModel(
        success=True,
        code=200,
        message="令牌刷新成功",
        data={
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    )

@router.post("/logout", response_model=ResponseModel[SuccessResponse])
async def logout(
    current_user: User = Depends(get_current_active_user)
):
    return ResponseModel(
        success=True,
        code=200,
        message="登出成功",
        data=SuccessResponse()
    )

@router.get("/verify-email/{token}")
async def verify_email(
    token: str,
    db: AsyncSession = Depends(get_async_db)
):
    email = verify_email_verification_token(token)
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证链接无效或已过期"
        )
    
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户不存在"
        )
    
    user.email_verified = True
    if user.status == UserStatus.PENDING_VERIFICATION:
        user.status = UserStatus.ACTIVE
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="邮箱验证成功"
    )

@router.post("/send-verification-code")
async def send_verification_code(
    phone: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db)
):
    code = generate_sms_verification_code()
    background_tasks.add_task(send_sms_verification, phone, code)
    
    return ResponseModel(
        success=True,
        code=200,
        message="验证码已发送"
    )

@router.post("/mfa/setup", response_model=ResponseModel[MFASetupResponse])
async def setup_mfa(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    if current_user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="多因子认证已启用"
        )
    
    secret = generate_mfa_secret()
    current_user.mfa_secret = secret
    await db.commit()
    
    qr_code_url = f"otpauth://totp/{settings.APP_NAME}:{current_user.email}?secret={secret}&issuer={settings.APP_NAME}"
    
    backup_codes = [generate_sms_verification_code(8) for _ in range(5)]
    
    return ResponseModel(
        success=True,
        code=200,
        message="多因子认证设置成功",
        data=MFASetupResponse(
            secret=secret,
            qr_code_url=qr_code_url,
            backup_codes=backup_codes
        )
    )

@router.post("/mfa/verify", response_model=ResponseModel[SuccessResponse])
async def verify_mfa(
    request: MFAVerifyRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    if not current_user.mfa_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="多因子认证未设置"
        )
    
    if verify_mfa_token(current_user.mfa_secret, request.mfa_code):
        if not current_user.mfa_enabled:
            current_user.mfa_enabled = True
            await db.commit()
        
        return ResponseModel(
            success=True,
            code=200,
            message="多因子认证验证成功",
            data=SuccessResponse()
        )
    
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="多因子认证码错误"
    )

@router.post("/mfa/disable", response_model=ResponseModel[SuccessResponse])
async def disable_mfa(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    if not current_user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="多因子认证未启用"
        )
    
    current_user.mfa_enabled = False
    current_user.mfa_secret = None
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="多因子认证已禁用",
        data=SuccessResponse()
    )

@router.post("/change-password", response_model=ResponseModel[SuccessResponse])
async def change_password(
    request: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    if not verify_password(request.old_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="原密码错误"
        )
    
    current_user.password_hash = get_password_hash(request.new_password)
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="密码修改成功",
        data=SuccessResponse()
    )

@router.post("/reset-password", response_model=ResponseModel[SuccessResponse])
async def reset_password(
    request: PasswordResetRequest,
    db: AsyncSession = Depends(get_async_db)
):
    if not request.email and not request.phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请提供邮箱或手机号"
        )
    
    query = select(User)
    if request.email:
        query = query.where(User.email == request.email)
    elif request.phone:
        query = query.where(User.phone == request.phone)
    
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户不存在"
        )
    
    user.password_hash = get_password_hash(request.new_password)
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="密码重置成功",
        data=SuccessResponse()
    )

@router.get("/me", response_model=ResponseModel[UserResponse])
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=UserResponse.model_validate(current_user)
    )
