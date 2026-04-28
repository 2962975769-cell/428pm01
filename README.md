# 宠物用品售卖系统 (Pet Shop)

一个功能完整的全栈宠物用品电商平台，采用前后端分离架构，提供专业的宠物用品购物体验。

## ✨ 功能特性

### 🐾 用户子系统
- **多因子认证**：支持用户名密码 + TOTP动态验证码双重认证
- **智能检索**：支持类目、品牌、价格区间、宠物画像多维度筛选
- **个性化推荐**：基于用户行为分析的商品推荐算法
- **购物车**：支持添加、修改、删除、批量结算
- **支付系统**：集成支付宝、微信支付、积分支付等多种支付方式
- **订单管理**：全生命周期订单状态追踪、物流查询、售后退换货
- **用户中心**：
  - 地址簿管理（多地址、默认地址）
  - 积分清算体系
  - 会员等级权益
  - 宠物档案绑定
- **订阅服务**：定期购订阅，自动周期配送
- **社区互动**：帖子发布、评论、点赞、关注
- **多语言支持**：国际化适配，支持中英文切换

### 🔧 后台管理子系统
- **商品SKU管理**：全生命周期CRUD、库存预警机制
- **订单履约**：订单处理、发货管理、争议处理工作流
- **风控监控**：用户行为风险监控、黑名单管理
- **BI数据报表**：多维度销售分析、商品分析、用户分析
- **营销配置**：优惠券管理、促销活动、折扣码

## 🛠 技术栈

### 后端
- **框架**: FastAPI (Python 3.10+)
- **ORM**: SQLAlchemy 2.0
- **数据库**: PostgreSQL
- **缓存**: Redis
- **异步任务**: Celery
- **认证**: JWT + TOTP (多因子认证)
- **密码安全**: Passlib (bcrypt)
- **数据验证**: Pydantic

### 前端
- **框架**: React 18 + TypeScript
- **构建工具**: Vite 5
- **样式**: Tailwind CSS 3
- **路由**: React Router 6
- **状态管理**: Zustand
- **数据获取**: React Query
- **表单处理**: React Hook Form + Yup
- **HTTP客户端**: Axios
- **动画**: Framer Motion
- **图表**: Recharts
- **图标**: Lucide React

## 📁 项目结构

```
428pm01/
├── backend/                          # 后端项目
│   ├── app/
│   │   ├── models/                  # 数据库模型
│   │   │   ├── user.py              # 用户模型
│   │   │   ├── pet.py               # 宠物模型
│   │   │   ├── product.py           # 商品模型
│   │   │   ├── cart.py              # 购物车模型
│   │   │   ├── order.py             # 订单模型
│   │   │   ├── payment.py           # 支付模型
│   │   │   ├── address.py           # 地址模型
│   │   │   ├── subscription.py      # 订阅模型
│   │   │   ├── community.py         # 社区模型
│   │   │   ├── point.py             # 积分/会员模型
│   │   │   ├── admin.py             # 管理员模型
│   │   │   ├── risk.py              # 风控模型
│   │   │   ├── marketing.py         # 营销模型
│   │   │   └── recommendation.py    # 推荐模型
│   │   ├── schemas/                 # Pydantic Schema
│   │   ├── routers/                 # API路由
│   │   │   ├── auth.py              # 认证路由
│   │   │   ├── products.py          # 商品路由
│   │   │   ├── carts.py             # 购物车路由
│   │   │   ├── orders.py            # 订单路由
│   │   │   ├── payments.py          # 支付路由
│   │   │   ├── users.py             # 用户路由
│   │   │   ├── community.py         # 社区路由
│   │   │   ├── subscriptions.py     # 订阅路由
│   │   │   ├── admin_products.py    # 管理后台-商品
│   │   │   ├── admin_orders.py      # 管理后台-订单
│   │   │   ├── admin_users.py       # 管理后台-用户
│   │   │   ├── admin_reports.py     # 管理后台-报表
│   │   │   ├── admin_marketing.py   # 管理后台-营销
│   │   │   └── admin_risk.py        # 管理后台-风控
│   │   ├── core/                    # 核心模块
│   │   │   ├── security.py          # 安全工具
│   │   │   └── dependencies.py      # 依赖注入
│   │   ├── config.py                # 配置文件
│   │   ├── database.py              # 数据库连接
│   │   └── main.py                  # FastAPI入口
│   ├── requirements.txt             # Python依赖
│   └── .env.example                 # 环境变量示例
│
├── frontend/                         # 前端项目
│   ├── src/
│   │   ├── api/                     # API服务
│   │   │   ├── index.ts             # Axios实例
│   │   │   ├── auth.ts              # 认证API
│   │   │   ├── products.ts          # 商品API
│   │   │   ├── cart.ts              # 购物车API
│   │   │   └── orders.ts            # 订单API
│   │   ├── components/              # 可复用组件
│   │   ├── layouts/                 # 布局组件
│   │   │   ├── MainLayout.tsx       # 主站布局
│   │   │   ├── AuthLayout.tsx       # 认证布局
│   │   │   └── AdminLayout.tsx      # 管理后台布局
│   │   ├── pages/                   # 页面组件
│   │   │   ├── Home.tsx             # 首页
│   │   │   ├── NotFound.tsx         # 404页面
│   │   │   ├── auth/                # 认证页面
│   │   │   │   └── Login.tsx        # 登录页
│   │   │   └── products/            # 商品页面
│   │   │       └── List.tsx         # 商品列表页
│   │   ├── store/                   # 状态管理
│   │   │   └── index.ts             # Zustand Store
│   │   ├── types/                   # 类型定义
│   │   │   └── index.ts             # TypeScript类型
│   │   ├── utils/                   # 工具函数
│   │   │   └── format.ts            # 格式化工具
│   │   ├── App.tsx                  # 应用入口
│   │   ├── main.tsx                 # React入口
│   │   └── index.css                # 全局样式
│   ├── package.json                 # 依赖配置
│   ├── tsconfig.json                # TypeScript配置
│   ├── vite.config.ts               # Vite配置
│   ├── tailwind.config.js           # Tailwind配置
│   └── .env.example                 # 环境变量示例
│
├── README.md                         # 项目说明
└── LICENSE                           # 许可证
```

## 🚀 快速开始

### 环境要求
- Python 3.10+
- Node.js 18+
- PostgreSQL 13+
- Redis 6+

### 1. 克隆项目
```bash
cd 428pm01
```

### 2. 后端配置

#### 安装依赖
```bash
cd backend
pip install -r requirements.txt
```

#### 配置环境变量
```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

编辑 `.env` 文件，配置数据库连接等：
```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/pet_shop
SYNC_DATABASE_URL=postgresql://postgres:password@localhost:5432/pet_shop
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=your-super-secret-key
```

#### 创建数据库
```sql
-- 在PostgreSQL中创建数据库
CREATE DATABASE pet_shop;
```

#### 启动后端服务
```bash
# 开发模式
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或使用Python
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端API文档将在以下地址可用：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

### 3. 前端配置

#### 安装依赖
```bash
cd ../frontend
npm install
```

#### 配置环境变量
```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

编辑 `.env` 文件：
```env
VITE_API_URL=http://localhost:8000
VITE_API_PREFIX=/api/v1
```

#### 启动前端开发服务器
```bash
npm run dev
```

前端将在 http://localhost:5173 运行

### 4. 访问应用
- 用户前台: http://localhost:5173
- API文档: http://localhost:8000/docs

## 🔐 默认管理员账号

创建管理员账号（在第一次启动后）：

```python
# 在Python交互式环境中
from app.models.user import User, UserRole, UserStatus
from app.core.security import get_password_hash
from app.database import get_sync_db

db = next(get_sync_db())

admin = User(
    username="admin",
    email="admin@petshop.com",
    hashed_password=get_password_hash("Admin@123456"),
    role=UserRole.ADMIN,
    status=UserStatus.ACTIVE,
    is_verified=True
)
db.add(admin)
db.commit()
```

默认管理员账号：
- 邮箱: admin@petshop.com
- 密码: Admin@123456

## 📊 数据库模型概览

| 模型 | 说明 | 主要字段 |
|------|------|----------|
| User | 用户 | username, email, password, role, status, mfa_enabled |
| Pet | 宠物档案 | name, type, breed, birth_date, gender, weight |
| Product | 商品 | name, category, brand, base_price, sale_price, stock |
| ProductSKU | 商品SKU | sku_code, attributes, price, inventory |
| Cart | 购物车 | user_id, items, total_price |
| Order | 订单 | order_no, user_id, status, total_amount, shipping_address |
| Payment | 支付 | payment_no, order_id, method, amount, status |
| Subscription | 订阅计划 | user_id, plan, frequency, next_delivery |
| Post | 社区帖子 | user_id, title, content, images, likes_count |
| Point | 用户积分 | user_id, total_points, available_points |
| MembershipLevel | 会员等级 | name, min_points, benefits, discount_rate |
| AdminUser | 管理员 | username, email, password, role, permissions |
| RiskLog | 风险日志 | user_id, risk_type, risk_level, description, status |
| Promotion | 促销活动 | name, type, discount_value, start_time, end_time |
| Coupon | 优惠券 | code, type, value, min_amount, total_quantity |
| UserBehavior | 用户行为 | user_id, product_id, behavior_type, duration |

## 🔧 API 端点概览

### 认证相关 (Auth)
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录（支持MFA）
- `POST /api/v1/auth/logout` - 用户登出
- `POST /api/v1/auth/refresh` - 刷新Token
- `POST /api/v1/auth/forgot-password` - 忘记密码
- `POST /api/v1/auth/reset-password` - 重置密码
- `POST /api/v1/auth/mfa/setup` - 设置MFA
- `POST /api/v1/auth/mfa/verify` - 验证MFA

### 商品相关 (Products)
- `GET /api/v1/products` - 商品列表（支持筛选、搜索、排序）
- `GET /api/v1/products/{id}` - 商品详情
- `GET /api/v1/products/search` - 搜索商品
- `GET /api/v1/products/recommendations` - 个性化推荐
- `GET /api/v1/products/hot` - 热销商品
- `GET /api/v1/products/new` - 新品上市
- `GET /api/v1/categories` - 商品分类
- `GET /api/v1/brands` - 品牌列表

### 购物车 (Carts)
- `GET /api/v1/carts` - 获取购物车
- `POST /api/v1/carts/items` - 添加商品到购物车
- `PUT /api/v1/carts/items/{item_id}` - 更新购物车商品
- `DELETE /api/v1/carts/items/{item_id}` - 删除购物车商品
- `DELETE /api/v1/carts/clear` - 清空购物车

### 订单 (Orders)
- `GET /api/v1/orders` - 订单列表
- `POST /api/v1/orders` - 创建订单
- `GET /api/v1/orders/{id}` - 订单详情
- `PUT /api/v1/orders/{id}/cancel` - 取消订单
- `PUT /api/v1/orders/{id}/confirm` - 确认收货
- `POST /api/v1/orders/{id}/after-sales` - 申请售后
- `GET /api/v1/orders/{id}/logistics` - 物流信息

### 支付 (Payments)
- `POST /api/v1/payments/create` - 创建支付
- `GET /api/v1/payments/{id}` - 支付详情
- `POST /api/v1/payments/alipay/notify` - 支付宝回调
- `POST /api/v1/payments/wechat/notify` - 微信支付回调
- `POST /api/v1/payments/point` - 积分支付

### 用户中心 (Users)
- `GET /api/v1/users/me` - 当前用户信息
- `PUT /api/v1/users/me` - 更新用户信息
- `PUT /api/v1/users/password` - 修改密码
- `GET /api/v1/users/points` - 用户积分
- `GET /api/v1/users/membership` - 会员信息

### 地址管理 (Addresses)
- `GET /api/v1/addresses` - 地址列表
- `POST /api/v1/addresses` - 创建地址
- `GET /api/v1/addresses/{id}` - 地址详情
- `PUT /api/v1/addresses/{id}` - 更新地址
- `DELETE /api/v1/addresses/{id}` - 删除地址
- `PUT /api/v1/addresses/{id}/default` - 设为默认地址

### 宠物档案 (Pets)
- `GET /api/v1/pets` - 宠物列表
- `POST /api/v1/pets` - 创建宠物档案
- `GET /api/v1/pets/{id}` - 宠物详情
- `PUT /api/v1/pets/{id}` - 更新宠物档案
- `DELETE /api/v1/pets/{id}` - 删除宠物档案

### 订阅服务 (Subscriptions)
- `GET /api/v1/subscriptions/plans` - 订阅计划列表
- `GET /api/v1/subscriptions` - 用户订阅列表
- `POST /api/v1/subscriptions` - 创建订阅
- `PUT /api/v1/subscriptions/{id}` - 更新订阅
- `PUT /api/v1/subscriptions/{id}/pause` - 暂停订阅
- `PUT /api/v1/subscriptions/{id}/resume` - 恢复订阅
- `DELETE /api/v1/subscriptions/{id}` - 取消订阅

### 社区 (Community)
- `GET /api/v1/community/posts` - 帖子列表
- `POST /api/v1/community/posts` - 创建帖子
- `GET /api/v1/community/posts/{id}` - 帖子详情
- `PUT /api/v1/community/posts/{id}` - 更新帖子
- `DELETE /api/v1/community/posts/{id}` - 删除帖子
- `POST /api/v1/community/posts/{id}/like` - 点赞/取消点赞
- `GET /api/v1/community/posts/{id}/comments` - 评论列表
- `POST /api/v1/community/posts/{id}/comments` - 创建评论
- `DELETE /api/v1/community/comments/{id}` - 删除评论
- `POST /api/v1/community/users/{id}/follow` - 关注/取消关注

### 管理后台 - 商品 (Admin Products)
- `GET /api/v1/admin/products` - 商品列表
- `POST /api/v1/admin/products` - 创建商品
- `GET /api/v1/admin/products/{id}` - 商品详情
- `PUT /api/v1/admin/products/{id}` - 更新商品
- `DELETE /api/v1/admin/products/{id}` - 删除商品
- `GET /api/v1/admin/inventory-alerts` - 库存预警列表
- `GET /api/v1/admin/categories` - 分类管理
- `POST /api/v1/admin/categories` - 创建分类
- `GET /api/v1/admin/brands` - 品牌管理
- `POST /api/v1/admin/brands` - 创建品牌

### 管理后台 - 订单 (Admin Orders)
- `GET /api/v1/admin/orders` - 订单列表
- `GET /api/v1/admin/orders/{id}` - 订单详情
- `PUT /api/v1/admin/orders/{id}/status` - 更新订单状态
- `POST /api/v1/admin/orders/{id}/ship` - 发货
- `GET /api/v1/admin/orders/after-sales` - 售后列表
- `PUT /api/v1/admin/orders/after-sales/{id}` - 处理售后
- `GET /api/v1/admin/orders/statistics` - 订单统计

### 管理后台 - 用户 (Admin Users)
- `GET /api/v1/admin/users` - 用户列表
- `GET /api/v1/admin/users/{id}` - 用户详情
- `PUT /api/v1/admin/users/{id}/status` - 更新用户状态
- `POST /api/v1/admin/users/{id}/points/adjust` - 积分调整

### 管理后台 - 报表 (Admin Reports)
- `GET /api/v1/admin/reports/sales` - 销售报表
- `GET /api/v1/admin/reports/sales/daily` - 日销售统计
- `GET /api/v1/admin/reports/sales/monthly` - 月销售统计
- `GET /api/v1/admin/reports/products` - 商品分析
- `GET /api/v1/admin/reports/products/best-selling` - 热销商品
- `GET /api/v1/admin/reports/users` - 用户分析
- `GET /api/v1/admin/reports/users/growth` - 用户增长

### 管理后台 - 营销 (Admin Marketing)
- `GET /api/v1/admin/marketing/promotions` - 促销活动列表
- `POST /api/v1/admin/marketing/promotions` - 创建促销
- `PUT /api/v1/admin/marketing/promotions/{id}` - 更新促销
- `DELETE /api/v1/admin/marketing/promotions/{id}` - 删除促销
- `GET /api/v1/admin/marketing/coupons` - 优惠券列表
- `POST /api/v1/admin/marketing/coupons` - 创建优惠券
- `POST /api/v1/admin/marketing/coupons/{id}/generate` - 批量生成
- `DELETE /api/v1/admin/marketing/coupons/{id}` - 删除优惠券

### 管理后台 - 风控 (Admin Risk)
- `GET /api/v1/admin/risk/logs` - 风险日志列表
- `GET /api/v1/admin/risk/logs/{id}` - 风险日志详情
- `PUT /api/v1/admin/risk/logs/{id}/handle` - 处理风险
- `GET /api/v1/admin/risk/rules` - 风险规则列表
- `POST /api/v1/admin/risk/rules` - 创建风险规则
- `PUT /api/v1/admin/risk/rules/{id}` - 更新风险规则
- `DELETE /api/v1/admin/risk/rules/{id}` - 删除风险规则
- `GET /api/v1/admin/risk/monitor` - 风险监控面板

## 🛡 安全特性

### 多因子认证 (MFA)
- 基于 TOTP (Time-based One-Time Password) 标准
- 支持 Google Authenticator、Authy 等认证器APP
- 登录时可选双重验证
- 二维码扫描配置

### 密码安全
- 使用 bcrypt 算法进行密码哈希
- 强制密码强度要求（至少8位，包含大小写字母、数字、特殊字符）
- 密码重置通过邮箱验证

### API安全
- JWT Token 认证机制
- Access Token 30分钟过期
- Refresh Token 7天过期
- Token 刷新机制
- CORS 配置保护

### 数据验证
- 所有输入数据通过 Pydantic Schema 验证
- SQLAlchemy 原生参数化查询防止 SQL 注入
- XSS 防护措施

## 📱 响应式设计

前端采用 Tailwind CSS 实现完全响应式设计，支持：
- 桌面端 (1024px+)
- 平板端 (768px - 1024px)
- 移动端 (320px - 768px)

主要适配特性：
- 移动端汉堡菜单
- 响应式网格布局
- 触摸友好的交互
- 优化的图片加载

## 🔄 订单状态流转

```
pending_payment (待付款)
         │
    ┌────┴────┐
    │         │
    ▼         ▼
  paid      cancelled
 (已付款)   (已取消)
    │
    ▼
 processing
  (处理中)
    │
    ▼
  shipped
  (已发货)
    │
    ▼
 delivered
  (已送达)
    │
    ▼
 completed
  (已完成)
```

## 🧪 测试

### 后端测试
```bash
cd backend
python -m pytest tests/ -v
```

### 前端测试
```bash
cd frontend
npm run test
```

## 📦 构建部署

### 前端构建
```bash
cd frontend
npm run build
```

构建产物将输出到 `dist/` 目录

### 后端部署
```bash
# 使用 Gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000

# 或使用 Uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker 部署
```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d
```

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🆘 技术支持

如有问题或建议，请：
1. 查看项目文档
2. 搜索已有 Issues
3. 创建新的 Issue 描述问题

## 📅 更新日志

### v1.0.0 (2024-01-XX)
- ✨ 初始化项目
- ✨ 完成数据库模型设计
- ✨ 实现后端API框架
- ✨ 实现多因子认证
- ✨ 实现商品管理和检索引擎
- ✨ 实现交易模块（购物车、支付、订单）
- ✨ 实现用户中心功能
- ✨ 实现后台管理系统
- ✨ 实现前端用户界面

---

**享受您的宠物用品电商之旅！🐕🐈🐦🐠**
