from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.products import router as products_router
from app.routers.categories import router as categories_router
from app.routers.brands import router as brands_router
from app.routers.carts import router as carts_router
from app.routers.orders import router as orders_router
from app.routers.payments import router as payments_router
from app.routers.addresses import router as addresses_router
from app.routers.pets import router as pets_router
from app.routers.subscriptions import router as subscriptions_router
from app.routers.community import router as community_router

from app.routers.admin_products import router as admin_products_router
from app.routers.admin_orders import router as admin_orders_router
from app.routers.admin_users import router as admin_users_router
from app.routers.admin_reports import router as admin_reports_router
from app.routers.admin_marketing import router as admin_marketing_router
from app.routers.admin_risk import router as admin_risk_router

router = auth_router
