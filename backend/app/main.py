from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException
from contextlib import asynccontextmanager
import logging
import sys
import traceback

from app.config import settings
from app.routers import (
    auth, 
    users, 
    products, 
    categories, 
    brands,
    carts, 
    orders, 
    payments,
    addresses,
    pets,
    subscriptions,
    community,
    admin_products,
    admin_orders,
    admin_users,
    admin_reports,
    admin_marketing,
    admin_risk
)

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if settings.DEBUG:
        logger.warning(f"[AUDIT] 运行在开发模式，DEBUG={settings.DEBUG}")
    else:
        logger.info(f"[AUDIT] 运行在生产模式，DEBUG={settings.DEBUG}")
    
    logger.info(f"[AUDIT] {settings.APP_NAME} 启动成功，版本: {settings.APP_VERSION}")
    yield
    logger.info("[AUDIT] 应用关闭中...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    openapi_url="/openapi.json" if settings.DEBUG else None,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    logger.warning(f"[AUDIT] 请求验证失败: path={request.url.path}, errors={errors}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "code": 422,
            "message": "请求参数验证失败",
            "errors": errors,
            "timestamp": datetime.utcnow().isoformat() if "datetime" in dir() else None
        }
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(
        f"[AUDIT] HTTP异常: path={request.url.path}, "
        f"status_code={exc.status_code}, detail={exc.detail}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "code": exc.status_code,
            "message": str(exc.detail),
            "timestamp": None
        }
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        f"[AUDIT] 未处理的异常: path={request.url.path}, error={str(exc)}",
        exc_info=True
    )
    
    if settings.DEBUG:
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "code": 500,
                "message": str(exc),
                "traceback": traceback.format_exc(),
                "timestamp": None
            }
        )
    
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "code": 500,
            "message": "服务器内部错误",
            "timestamp": None
        }
    )


app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(products.router, prefix="/api/products", tags=["商品"])
app.include_router(categories.router, prefix="/api/categories", tags=["分类"])
app.include_router(brands.router, prefix="/api/brands", tags=["品牌"])
app.include_router(carts.router, prefix="/api/carts", tags=["购物车"])
app.include_router(orders.router, prefix="/api/orders", tags=["订单"])
app.include_router(payments.router, prefix="/api/payments", tags=["支付"])
app.include_router(addresses.router, prefix="/api/addresses", tags=["地址"])
app.include_router(pets.router, prefix="/api/pets", tags=["宠物"])
app.include_router(subscriptions.router, prefix="/api/subscriptions", tags=["订阅"])
app.include_router(community.router, prefix="/api/community", tags=["社区"])

app.include_router(admin_products.router, prefix="/api/admin/products", tags=["管理后台-商品"])
app.include_router(admin_orders.router, prefix="/api/admin/orders", tags=["管理后台-订单"])
app.include_router(admin_users.router, prefix="/api/admin/users", tags=["管理后台-用户"])
app.include_router(admin_reports.router, prefix="/api/admin/reports", tags=["管理后台-报表"])
app.include_router(admin_marketing.router, prefix="/api/admin/marketing", tags=["管理后台-营销"])
app.include_router(admin_risk.router, prefix="/api/admin/risk", tags=["管理后台-风控"])


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "debug": settings.DEBUG
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


from fastapi import status
from datetime import datetime

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)
