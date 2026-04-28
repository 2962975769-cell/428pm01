from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import sys

from app.config import settings
from app.database import Base, async_engine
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
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info(f"{settings.APP_NAME} 启动成功，版本: {settings.APP_VERSION}")
    yield
    logger.info("应用关闭中...")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"未处理的异常: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误"}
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
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
