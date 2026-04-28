from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, text
import logging

from app.database import get_async_db
from app.models import Order, OrderStatus, User, Product, OrderItem, PointTransaction
from app.schemas.common import ResponseModel
from app.core.dependencies import get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/sales/dashboard", response_model=ResponseModel[dict])
async def get_sales_dashboard(
    period: Optional[str] = "week",
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime, timedelta
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    if period == "day":
        start_date = today - timedelta(days=1)
        date_format = "%Y-%m-%d %H:00"
    elif period == "week":
        start_date = today - timedelta(days=7)
        date_format = "%Y-%m-%d"
    elif period == "month":
        start_date = today - timedelta(days=30)
        date_format = "%Y-%m-%d"
    elif period == "year":
        start_date = today - timedelta(days=365)
        date_format = "%Y-%m"
    else:
        start_date = today - timedelta(days=7)
        date_format = "%Y-%m-%d"
    
    total_revenue_result = await db.execute(
        select(func.sum(Order.total_amount)).where(
            Order.created_at >= start_date,
            Order.status.in_([
                OrderStatus.PAID, OrderStatus.PROCESSING, 
                OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.COMPLETED
            ])
        )
    )
    total_revenue = total_revenue_result.scalar() or 0
    
    total_orders_result = await db.execute(
        select(func.count()).select_from(Order).where(
            Order.created_at >= start_date
        )
    )
    total_orders = total_orders_result.scalar() or 0
    
    paid_orders_result = await db.execute(
        select(func.count()).select_from(Order).where(
            Order.created_at >= start_date,
            Order.status.in_([
                OrderStatus.PAID, OrderStatus.PROCESSING, 
                OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.COMPLETED
            ])
        )
    )
    paid_orders = paid_orders_result.scalar() or 0
    
    new_users_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.created_at >= start_date
        )
    )
    new_users = new_users_result.scalar() or 0
    
    avg_order_value = total_revenue / paid_orders if paid_orders > 0 else 0
    conversion_rate = paid_orders / total_orders * 100 if total_orders > 0 else 0
    
    top_products_result = await db.execute(
        select(
            OrderItem.product_id,
            OrderItem.product_name,
            func.sum(OrderItem.quantity).label('total_quantity'),
            func.sum(OrderItem.total_price).label('total_amount')
        ).join(Order).where(
            Order.created_at >= start_date,
            Order.status.in_([
                OrderStatus.PAID, OrderStatus.PROCESSING, 
                OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.COMPLETED
            ])
        ).group_by(OrderItem.product_id, OrderItem.product_name
        ).order_by(desc('total_quantity')
        ).limit(10)
    )
    top_products = [
        {
            "product_id": row.product_id,
            "product_name": row.product_name,
            "total_quantity": row.total_quantity,
            "total_amount": float(row.total_amount) if row.total_amount else 0
        }
        for row in top_products_result.all()
    ]
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "summary": {
                "total_revenue": float(total_revenue),
                "total_orders": total_orders,
                "paid_orders": paid_orders,
                "new_users": new_users,
                "avg_order_value": float(avg_order_value),
                "conversion_rate": conversion_rate
            },
            "top_products": top_products
        }
    )

@router.get("/sales/trend", response_model=ResponseModel[dict])
async def get_sales_trend(
    period: Optional[str] = "week",
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime, timedelta
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    if period == "day":
        start_date = today - timedelta(days=1)
    elif period == "week":
        start_date = today - timedelta(days=7)
    elif period == "month":
        start_date = today - timedelta(days=30)
    elif period == "year":
        start_date = today - timedelta(days=365)
    else:
        start_date = today - timedelta(days=7)
    
    daily_sales = []
    current = start_date
    
    while current <= today:
        next_day = current + timedelta(days=1)
        
        day_result = await db.execute(
            select(
                func.count(Order.id).label('order_count'),
                func.sum(Order.total_amount).label('total_amount')
            ).where(
                Order.created_at >= current,
                Order.created_at < next_day,
                Order.status.in_([
                    OrderStatus.PAID, OrderStatus.PROCESSING, 
                    OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.COMPLETED
                ])
            )
        )
        day_data = day_result.one()
        
        daily_sales.append({
            "date": current.strftime("%Y-%m-%d"),
            "order_count": day_data.order_count or 0,
            "total_amount": float(day_data.total_amount) if day_data.total_amount else 0
        })
        
        current = next_day
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "period": period,
            "data": daily_sales
        }
    )

@router.get("/products/analysis", response_model=ResponseModel[dict])
async def get_product_analysis(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from app.models import ProductCategory, ProductBrand
    
    total_products_result = await db.execute(
        select(func.count()).select_from(Product)
    )
    total_products = total_products_result.scalar() or 0
    
    active_products_result = await db.execute(
        select(func.count()).select_from(Product).where(
            Product.status == "active"
        )
    )
    active_products = active_products_result.scalar() or 0
    
    out_of_stock_result = await db.execute(
        select(func.count()).select_from(Product).where(
            Product.stock_quantity == 0
        )
    )
    out_of_stock = out_of_stock_result.scalar() or 0
    
    low_stock_result = await db.execute(
        select(func.count()).select_from(Product).where(
            Product.stock_quantity <= Product.low_stock_threshold,
            Product.stock_quantity > 0
        )
    )
    low_stock = low_stock_result.scalar() or 0
    
    categories_count_result = await db.execute(
        select(func.count()).select_from(ProductCategory)
    )
    categories_count = categories_count_result.scalar() or 0
    
    brands_count_result = await db.execute(
        select(func.count()).select_from(ProductBrand)
    )
    brands_count = brands_count_result.scalar() or 0
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "total_products": total_products,
            "active_products": active_products,
            "out_of_stock": out_of_stock,
            "low_stock": low_stock,
            "categories_count": categories_count,
            "brands_count": brands_count
        }
    )

@router.get("/users/analysis", response_model=ResponseModel[dict])
async def get_user_analysis(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime, timedelta
    from app.models import MembershipLevel
    
    total_users_result = await db.execute(
        select(func.count()).select_from(User)
    )
    total_users = total_users_result.scalar() or 0
    
    active_users_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.status == "active"
        )
    )
    active_users = active_users_result.scalar() or 0
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    last_7_days = today - timedelta(days=7)
    
    recent_active_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.last_login_at >= last_7_days
        )
    )
    recent_active = recent_active_result.scalar() or 0
    
    members_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.membership_level_id != None
        )
    )
    members = members_result.scalar() or 0
    
    mfa_enabled_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.mfa_enabled == True
        )
    )
    mfa_enabled = mfa_enabled_result.scalar() or 0
    
    total_points_result = await db.execute(
        select(func.sum(User.points_balance)).select_from(User)
    )
    total_points = total_points_result.scalar() or 0
    
    membership_distribution = []
    levels_result = await db.execute(
        select(MembershipLevel).order_by(MembershipLevel.level.asc())
    )
    levels = levels_result.scalars().all()
    
    for level in levels:
        count_result = await db.execute(
            select(func.count()).select_from(User).where(
                User.membership_level_id == level.id
            )
        )
        count = count_result.scalar() or 0
        membership_distribution.append({
            "level_id": level.id,
            "level_name": level.name,
            "level": level.level,
            "count": count
        })
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "total_users": total_users,
            "active_users": active_users,
            "recent_active": recent_active,
            "members": members,
            "mfa_enabled": mfa_enabled,
            "total_points": total_points,
            "membership_distribution": membership_distribution
        }
    )

@router.get("/orders/status-distribution", response_model=ResponseModel[dict])
async def get_order_status_distribution(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    statuses = [
        OrderStatus.PENDING_PAYMENT,
        OrderStatus.PAID,
        OrderStatus.PROCESSING,
        OrderStatus.SHIPPED,
        OrderStatus.DELIVERED,
        OrderStatus.COMPLETED,
        OrderStatus.CANCELLED,
        OrderStatus.REFUNDED,
        OrderStatus.AFTER_SALES
    ]
    
    distribution = []
    
    for status in statuses:
        count_result = await db.execute(
            select(func.count()).select_from(Order).where(
                Order.status == status
            )
        )
        count = count_result.scalar() or 0
        
        amount_result = await db.execute(
            select(func.sum(Order.total_amount)).where(
                Order.status == status
            )
        )
        amount = amount_result.scalar() or 0
        
        distribution.append({
            "status": status,
            "count": count,
            "total_amount": float(amount)
        })
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "distribution": distribution
        }
    )
