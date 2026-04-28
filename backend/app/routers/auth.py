from typing import Optional
from datetime import timedelta
from fastapi import (
    APIRouter, 
    Depends, 
    HTTPException, 
    status, 
    BackgroundTasks,
    Request,
    Response
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
import logging
import re

from app.database import get_async_db
from app.models import User, UserRole, UserStatus
from app.schemas.user import (
    UserRegister,
    UserLogin,
    UserResponse,
    UserLoginResponse,
    MFAVerifyRequest,
    MFASetupResponse,
    PasswordChangeRequest,
    PasswordResetRequest,
)
from app.schemas.common import ResponseModel, SuccessResponse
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
)
from app.core.redis_service import (
    verification_code_service,
    rate_limit_service,
    redis_service
)
from app.core.dependencies import get_current_user, get_current_active_user
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer(auto_error=False)

ACCESS_TOKEN_COOKIE_KEY = "access_token"
REFRESH_TOKEN_COOKIE_KEY = "refresh_token"


def get_password_strength(password: str) -> dict:
    score = 0
    issues = []
    
    if len(password) >= 8:
        score += 1
    else:
        issues.append("密码长度至少8个字符")
    
    if re.search(r'[A-Z]', password):
        score += 1
    else:
        issues.append("密码需要包含大写字母")
    
    if re.search(r'[a-z]', password):
        score += 1
    else:
        issues.append("密码需要包含小写字母")
    
    if re.search(r'\d', password):
        score += 1
    else:
        issues.append("密码需要包含数字")
    
    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        score += 1
    else:
        issues.append("密码需要包含特殊字符")
    
    if score >= 5:
        strength = "strong"
    elif score >= 3:
        strength = "medium"
    else:
        strength = "weak"
    
    return {
        "score": score,
        "strength": strength,
        "issues": issues
    }


def validate_password_strength(password: str) -> bool:
    strength = get_password_strength(password)
    if strength["strength"] == "weak":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"密码强度不足: {'; '.join(strength['issues'])}"
        )
    return True


async def send_email_verification(email: str, token: str):
    logger.info(f"[AUDIT] 发送邮件验证: email={email}, token_length={len(token)}")


async def send_sms_verification(phone: str, code: str):
    logger.info(f"[AUDIT] 发送短信验证码: phone={phone}, code={code}")


async def send_password_reset_email(email: str, token: str):
    logger.info(f"[AUDIT] 发送密码重置邮件: email={email}, token_length={len(token)}")


def set_token_cookies(
    response: Response,
    access_token: str,
    refresh_token: str
) -> Response:
    access_expires = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    refresh_expires = settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    
    cookie_params = {
        "httponly": settings.COOKIE_HTTPONLY,
        "secure": settings.COOKIE_SECURE if not settings.DEBUG else False,
        "samesite": settings.COOKIE_SAMESITE,
        "path": "/",
    }
    
    if settings.COOKIE_DOMAIN:
        cookie_params["domain"] = settings.COOKIE_DOMAIN
    
    response.set_cookie(
        key=ACCESS_TOKEN_COOKIE_KEY,
        value=access_token,
        max_age=access_expires,
        **cookie_params
    )
    
    response.set_cookie(
        key=REFRESH_TOKEN_COOKIE_KEY,
        value=refresh_token,
        max_age=refresh_expires,
        **cookie_params
    )
    
    return response


def clear_token_cookies(response: Response) -> Response:
    cookie_params = {
        "httponly": settings.COOKIE_HTTPONLY,
        "secure": settings.COOKIE_SECURE if not settings.DEBUG else False,
        "samesite": settings.COOKIE_SAMESITE,
        "path": "/",
    }
    
    if settings.COOKIE_DOMAIN:
        cookie_params["domain"] = settings.COOKIE_DOMAIN
    
    response.delete_cookie(key=ACCESS_TOKEN_COOKIE_KEY, **cookie_params)
    response.delete_cookie(key=REFRESH_TOKEN_COOKIE_KEY, **cookie_params)
    
    return response


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


@router.post("/register", response_model=ResponseModel[UserResponse])
async def register(
    request: Request,
    user_data: UserRegister,
    background_tasks: BackgroundTasks,
    response: Response,
    db: AsyncSession = Depends(get_async_db)
):
    client_ip = get_client_ip(request)
    logger.info(f"[AUDIT] 用户注册尝试: username={user_data.username}, email={user_data.email}, ip={client_ip}")
    
    allowed, remaining, reset = await rate_limit_service.check_rate_limit(
        f"register:{client_ip}",
        limit=5,
        window=300
    )
    
    if not allowed:
        logger.warning(f"[AUDIT] 注册速率限制: ip={client_ip}, remaining={remaining}")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"注册请求过于频繁，请 {reset} 秒后重试"
        )
    
    validate_password_strength(user_data.password)
    
    if user_data.phone:
        if user_data.verification_code:
            verified = await verification_code_service.verify_sms_code(
                user_data.phone, 
                user_data.verification_code
            )
            if not verified:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="短信验证码错误或已过期"
                )
        else:
            logger.warning(f"[AUDIT] 注册缺少验证码: phone={user_data.phone}")
    
    try:
        existing_user = await db.execute(
            select(User).where(
                or_(
                    User.username == user_data.username,
                    User.email == user_data.email
                )
            )
        )
        if existing_user.scalar_one_or_none():
            logger.warning(f"[AUDIT] 用户名或邮箱已存在: username={user_data.username}, email={user_data.email}")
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
        
        logger.info(f"[AUDIT] 用户注册成功: user_id={user.id}, username={user.username}, ip={client_ip}")
        
        return ResponseModel(
            success=True,
            code=200,
            message="注册成功，请验证邮箱",
            data=UserResponse.model_validate(user)
        )
        
    except IntegrityError:
        await db.rollback()
        logger.warning(f"[AUDIT] 注册完整性错误: username={user_data.username}, email={user_data.email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名或邮箱已存在"
        )
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"[AUDIT] 注册失败: error={str(e)}, username={user_data.username}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败，请稍后重试"
        )


@router.post("/login", response_model=ResponseModel[UserLoginResponse])
async def login(
    request: Request,
    login_data: UserLogin,
    response: Response,
    db: AsyncSession = Depends(get_async_db)
):
    client_ip = get_client_ip(request)
    identifier = login_data.username
    logger.info(f"[AUDIT] 登录尝试: identifier={identifier}, ip={client_ip}")
    
    allowed, remaining, reset = await rate_limit_service.check_login_rate_limit(identifier)
    
    if not allowed:
        logger.warning(f"[AUDIT] 登录速率限制: identifier={identifier}, ip={client_ip}, reset={reset}")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"登录尝试次数过多，请 {reset} 秒后重试"
        )
    
    result = await db.execute(
        select(User).where(
            or_(
                User.username == login_data.username,
                User.email == login_data.username
            )
        )
    )
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        logger.warning(f"[AUDIT] 登录凭据无效: identifier={identifier}, ip={client_ip}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    if user.status == UserStatus.SUSPENDED:
        logger.warning(f"[AUDIT] 登录被拒绝 - 账户已暂停: user_id={user.id}, ip={client_ip}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="账户已被暂停"
        )
    
    if user.mfa_enabled:
        if not login_data.mfa_code:
            logger.info(f"[AUDIT] 登录需要MFA验证: user_id={user.id}, ip={client_ip}")
            return ResponseModel(
                success=True,
                code=200,
                message="需要多因子认证",
                data=UserLoginResponse(
                    access_token="",
                    refresh_token="",
                    token_type="bearer",
                    user=UserResponse.model_validate(user),
                    mfa_required=True
                )
            )
        
        if not verify_mfa_token(user.mfa_secret, login_data.mfa_code):
            logger.warning(f"[AUDIT] MFA验证失败: user_id={user.id}, ip={client_ip}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="多因子认证码错误"
            )
    
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    
    from datetime import datetime
    user.last_login_at = datetime.utcnow()
    await db.commit()
    
    set_token_cookies(response, access_token, refresh_token)
    
    logger.info(f"[AUDIT] 登录成功: user_id={user.id}, username={user.username}, ip={client_ip}")
    
    return ResponseModel(
        success=True,
        code=200,
        message="登录成功",
        data=UserLoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=UserResponse.model_validate(user),
            mfa_required=False
        )
    )


@router.post("/refresh-token", response_model=ResponseModel[dict])
async def refresh_token(
    request: Request,
    response: Response,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_async_db)
):
    client_ip = get_client_ip(request)
    
    token = None
    if credentials:
        token = credentials.credentials
    else:
        token = request.cookies.get(REFRESH_TOKEN_COOKIE_KEY)
    
    if not token:
        logger.warning(f"[AUDIT] 刷新令牌缺失: ip={client_ip}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供有效的刷新令牌"
        )
    
    payload = decode_token(token)
    
    if payload is None or payload.get("type") != "refresh":
        logger.warning(f"[AUDIT] 刷新令牌无效: ip={client_ip}")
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
        logger.warning(f"[AUDIT] 刷新令牌用户无效: user_id={user_id}, ip={client_ip}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已禁用"
        )
    
    access_token = create_access_token(user.id)
    new_refresh_token = create_refresh_token(user.id)
    
    set_token_cookies(response, access_token, new_refresh_token)
    
    logger.info(f"[AUDIT] 令牌刷新成功: user_id={user.id}, ip={client_ip}")
    
    return ResponseModel(
        success=True,
        code=200,
        message="令牌刷新成功",
        data={
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }
    )


@router.post("/logout", response_model=ResponseModel[SuccessResponse])
async def logout(
    request: Request,
    response: Response,
    current_user: User = Depends(get_current_active_user)
):
    client_ip = get_client_ip(request)
    
    clear_token_cookies(response)
    
    logger.info(f"[AUDIT] 用户登出: user_id={current_user.id}, username={current_user.username}, ip={client_ip}")
    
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
    
    logger.info(f"[AUDIT] 邮箱验证成功: user_id={user.id}, email={email}")
    
    return ResponseModel(
        success=True,
        code=200,
        message="邮箱验证成功"
    )


@router.post("/send-verification-code")
async def send_verification_code(
    request: Request,
    phone: str,
    background_tasks: BackgroundTasks,
):
    client_ip = get_client_ip(request)
    logger.info(f"[AUDIT] 发送验证码请求: phone={phone}, ip={client_ip}")
    
    if not re.match(r'^1[3-9]\d{9}$', phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="手机号格式错误"
        )
    
    allowed, remaining, reset = await rate_limit_service.check_sms_rate_limit(phone)
    
    if not allowed:
        logger.warning(f"[AUDIT] 短信发送速率限制: phone={phone}, ip={client_ip}")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"验证码发送过于频繁，请 {reset} 秒后重试"
        )
    
    code = await verification_code_service.create_sms_code(phone)
    
    background_tasks.add_task(send_sms_verification, phone, code)
    
    logger.info(f"[AUDIT] 验证码已生成: phone={phone}, ip={client_ip}")
    
    return ResponseModel(
        success=True,
        code=200,
        message="验证码已发送",
        data={"expires_in": 300} if settings.DEBUG else None
    )


@router.post("/mfa/setup", response_model=ResponseModel[MFASetupResponse])
async def setup_mfa(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    client_ip = get_client_ip(request)
    
    if current_user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="多因子认证已启用"
        )
    
    secret = generate_mfa_secret()
    current_user.mfa_secret = secret
    await db.commit()
    
    qr_code_url = f"otpauth://totp/{settings.APP_NAME}:{current_user.email}?secret={secret}&issuer={settings.APP_NAME}"
    
    backup_codes = []
    for _ in range(5):
        code = await verification_code_service.generate_code(8)
        backup_codes.append(code)
    
    logger.info(f"[AUDIT] MFA设置: user_id={current_user.id}, ip={client_ip}")
    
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
    request: Request,
    request_data: MFAVerifyRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    client_ip = get_client_ip(request)
    
    if not current_user.mfa_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="多因子认证未设置"
        )
    
    if verify_mfa_token(current_user.mfa_secret, request_data.mfa_code):
        if not current_user.mfa_enabled:
            current_user.mfa_enabled = True
            await db.commit()
            logger.info(f"[AUDIT] MFA启用: user_id={current_user.id}, ip={client_ip}")
        
        return ResponseModel(
            success=True,
            code=200,
            message="多因子认证验证成功",
            data=SuccessResponse()
        )
    
    logger.warning(f"[AUDIT] MFA验证失败: user_id={current_user.id}, ip={client_ip}")
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="多因子认证码错误"
    )


@router.post("/mfa/disable", response_model=ResponseModel[SuccessResponse])
async def disable_mfa(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    client_ip = get_client_ip(request)
    
    if not current_user.mfa_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="多因子认证未启用"
        )
    
    current_user.mfa_enabled = False
    current_user.mfa_secret = None
    await db.commit()
    
    logger.info(f"[AUDIT] MFA禁用: user_id={current_user.id}, ip={client_ip}")
    
    return ResponseModel(
        success=True,
        code=200,
        message="多因子认证已禁用",
        data=SuccessResponse()
    )


@router.post("/change-password", response_model=ResponseModel[SuccessResponse])
async def change_password(
    request: Request,
    request_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    client_ip = get_client_ip(request)
    
    if not verify_password(request_data.old_password, current_user.password_hash):
        logger.warning(f"[AUDIT] 修改密码-原密码错误: user_id={current_user.id}, ip={client_ip}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="原密码错误"
        )
    
    validate_password_strength(request_data.new_password)
    
    current_user.password_hash = get_password_hash(request_data.new_password)
    await db.commit()
    
    logger.info(f"[AUDIT] 密码修改成功: user_id={current_user.id}, ip={client_ip}")
    
    return ResponseModel(
        success=True,
        code=200,
        message="密码修改成功",
        data=SuccessResponse()
    )


@router.post("/request-password-reset")
async def request_password_reset(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db),
    email: Optional[str] = None,
    phone: Optional[str] = None
):
    client_ip = get_client_ip(request)
    
    if not email and not phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请提供邮箱或手机号"
        )
    
    identifier = email or phone
    allowed, remaining, reset = await rate_limit_service.check_password_reset_rate_limit(identifier)
    
    if not allowed:
        logger.warning(f"[AUDIT] 密码重置速率限制: identifier={identifier}, ip={client_ip}")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"密码重置请求过于频繁，请 {reset} 秒后重试"
        )
    
    query = select(User)
    if email:
        query = query.where(User.email == email)
    elif phone:
        query = query.where(User.phone == phone)
    
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        logger.info(f"[AUDIT] 密码重置用户不存在: identifier={identifier}, ip={client_ip}")
        return ResponseModel(
            success=True,
            code=200,
            message="如果该邮箱或手机号已注册，您将收到重置链接"
        )
    
    if phone:
        code = await verification_code_service.create_sms_code(phone, expire_minutes=10)
        background_tasks.add_task(send_sms_verification, phone, code)
        logger.info(f"[AUDIT] 密码重置短信验证码已发送: phone={phone}, user_id={user.id}, ip={client_ip}")
    else:
        token = await verification_code_service.create_password_reset_token(user.id)
        background_tasks.add_task(send_password_reset_email, user.email, token)
        logger.info(f"[AUDIT] 密码重置邮件已发送: email={email}, user_id={user.id}, ip={client_ip}")
    
    return ResponseModel(
        success=True,
        code=200,
        message="如果该邮箱或手机号已注册，您将收到重置链接"
    )


@router.post("/reset-password", response_model=ResponseModel[SuccessResponse])
async def reset_password(
    request: Request,
    request_data: PasswordResetRequest,
    db: AsyncSession = Depends(get_async_db)
):
    client_ip = get_client_ip(request)
    
    if not request_data.email and not request_data.phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请提供邮箱或手机号"
        )
    
    validate_password_strength(request_data.new_password)
    
    query = select(User)
    if request_data.email:
        query = query.where(User.email == request_data.email)
    elif request_data.phone:
        query = query.where(User.phone == request_data.phone)
    
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户不存在"
        )
    
    if request_data.phone:
        verified = await verification_code_service.verify_sms_code(
            request_data.phone,
            request_data.verification_code
        )
        if not verified:
            logger.warning(f"[AUDIT] 密码重置-短信验证码错误: phone={request_data.phone}, ip={client_ip}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码错误或已过期"
            )
    else:
        user_id = await verification_code_service.verify_password_reset_token(
            request_data.verification_code
        )
        if user_id is None or user_id != user.id:
            logger.warning(f"[AUDIT] 密码重置-Token无效: email={request_data.email}, ip={client_ip}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="重置链接无效或已过期"
            )
        
        await verification_code_service.mark_password_reset_token_used(
            request_data.verification_code
        )
    
    user.password_hash = get_password_hash(request_data.new_password)
    await db.commit()
    
    logger.info(f"[AUDIT] 密码重置成功: user_id={user.id}, ip={client_ip}")
    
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
