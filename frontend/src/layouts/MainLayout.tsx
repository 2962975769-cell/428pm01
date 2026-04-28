import React, { useEffect, useState } from 'react';
import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuthStore, useCartStore } from '@/store';
import { cartApi } from '@/api/cart';
import {
  ShoppingCart,
  User,
  Search,
  Menu,
  X,
  Heart,
  Store,
  PawPrint,
  ChevronDown,
  LogOut,
  Settings,
  ClipboardList,
  Award,
  Bell,
  Globe
} from 'lucide-react';
import { toast } from 'react-toastify';

const MainLayout: React.FC = () => {
  const { user, isAuthenticated, clearAuth } = useAuthStore();
  const { cart, setCart } = useCartStore();
  const navigate = useNavigate();
  const location = useLocation();
  
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isUserMenuOpen, setIsUserMenuOpen] = useState(false);
  const [searchKeyword, setSearchKeyword] = useState('');
  
  useEffect(() => {
    if (isAuthenticated) {
      fetchCart();
    }
  }, [isAuthenticated]);
  
  const fetchCart = async () => {
    try {
      const cartData = await cartApi.getCart();
      setCart(cartData);
    } catch (error) {
      console.error('Failed to fetch cart:', error);
    }
  };
  
  const handleLogout = () => {
    clearAuth();
    setCart(null);
    toast.success('已退出登录');
    navigate('/');
    setIsUserMenuOpen(false);
  };
  
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchKeyword.trim()) {
      navigate(`/products?keyword=${encodeURIComponent(searchKeyword)}`);
      setSearchKeyword('');
      setIsMobileMenuOpen(false);
    }
  };
  
  const cartCount = cart?.total_quantity || 0;
  
  return (
    <div className="min-h-screen flex flex-col bg-gray-50">
      <header className="bg-white shadow-sm sticky top-0 z-40">
        <div className="bg-primary-600 text-white py-2 px-4">
          <div className="container-layout flex items-center justify-between text-sm">
            <div className="flex items-center gap-4">
              <span>欢迎来到宠物用品商城！</span>
              <span className="hidden sm:inline">新人专享：首单立减20元</span>
            </div>
            <div className="flex items-center gap-4">
              <select 
                className="bg-transparent border-none text-sm cursor-pointer"
                defaultValue="zh-CN"
              >
                <option value="zh-CN">简体中文</option>
                <option value="en">English</option>
                <option value="ja">日本語</option>
                <option value="ko">한국어</option>
              </select>
            </div>
          </div>
        </div>
        
        <div className="container-layout py-4">
          <div className="flex items-center justify-between">
            <Link to="/" className="flex items-center gap-2">
              <PawPrint className="w-10 h-10 text-primary-600" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">宠物商城</h1>
                <p className="text-xs text-gray-500">Pet Shop</p>
              </div>
            </Link>
            
            <form onSubmit={handleSearch} className="hidden md:flex flex-1 max-w-xl mx-8">
              <div className="relative w-full">
                <input
                  type="text"
                  placeholder="搜索宠物用品、狗粮、猫粮..."
                  className="input pr-12"
                  value={searchKeyword}
                  onChange={(e) => setSearchKeyword(e.target.value)}
                />
                <button
                  type="submit"
                  className="absolute right-1 top-1/2 -translate-y-1/2 bg-primary-600 text-white p-2 rounded-lg hover:bg-primary-700 transition-colors"
                >
                  <Search className="w-5 h-5" />
                </button>
              </div>
            </form>
            
            <div className="flex items-center gap-4">
              <Link 
                to="/cart" 
                className="relative p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <ShoppingCart className="w-6 h-6 text-gray-700" />
                {cartCount > 0 && (
                  <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs w-5 h-5 flex items-center justify-center rounded-full">
                    {cartCount > 99 ? '99+' : cartCount}
                  </span>
                )}
              </Link>
              
              {isAuthenticated ? (
                <div className="relative">
                  <button
                    onClick={() => setIsUserMenuOpen(!isUserMenuOpen)}
                    className="flex items-center gap-2 p-2 hover:bg-gray-100 rounded-lg transition-colors"
                  >
                    <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center">
                      {user?.avatar ? (
                        <img src={user.avatar} alt={user.nickname || user.username} className="w-8 h-8 rounded-full object-cover" />
                      ) : (
                        <User className="w-5 h-5 text-primary-600" />
                      )}
                    </div>
                    <span className="hidden sm:inline text-sm font-medium">{user?.nickname || user?.username}</span>
                    <ChevronDown className="w-4 h-4 text-gray-500" />
                  </button>
                  
                  {isUserMenuOpen && (
                    <>
                      <div 
                        className="fixed inset-0 z-40"
                        onClick={() => setIsUserMenuOpen(false)}
                      />
                      <div className="absolute right-0 top-full mt-2 w-56 bg-white rounded-xl shadow-lg border border-gray-100 py-2 z-50">
                        <div className="px-4 py-3 border-b border-gray-100">
                          <p className="text-sm font-medium text-gray-900">{user?.nickname || user?.username}</p>
                          <p className="text-xs text-gray-500">{user?.email}</p>
                          <div className="flex items-center gap-2 mt-2">
                            <Award className="w-4 h-4 text-yellow-500" />
                            <span className="text-xs text-gray-600">积分: {user?.points_balance || 0}</span>
                          </div>
                        </div>
                        
                        <div className="py-2">
                          <Link
                            to="/user"
                            className="flex items-center gap-3 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                            onClick={() => setIsUserMenuOpen(false)}
                          >
                            <User className="w-4 h-4" />
                            个人中心
                          </Link>
                          <Link
                            to="/orders"
                            className="flex items-center gap-3 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                            onClick={() => setIsUserMenuOpen(false)}
                          >
                            <ClipboardList className="w-4 h-4" />
                            我的订单
                          </Link>
                          <Link
                            to="/user/pets"
                            className="flex items-center gap-3 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                            onClick={() => setIsUserMenuOpen(false)}
                          >
                            <PawPrint className="w-4 h-4" />
                            我的宠物
                          </Link>
                          <Link
                            to="/user/subscriptions"
                            className="flex items-center gap-3 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50"
                            onClick={() => setIsUserMenuOpen(false)}
                          >
                            <Bell className="w-4 h-4" />
                            定期购
                          </Link>
                        </div>
                        
                        <div className="border-t border-gray-100 pt-2">
                          <button
                            onClick={handleLogout}
                            className="flex items-center gap-3 px-4 py-2 text-sm text-red-600 hover:bg-red-50 w-full text-left"
                          >
                            <LogOut className="w-4 h-4" />
                            退出登录
                          </button>
                        </div>
                      </div>
                    </>
                  )}
                </div>
              ) : (
                <div className="flex items-center gap-2">
                  <Link 
                    to="/login" 
                    className="btn btn-ghost text-sm"
                  >
                    登录
                  </Link>
                  <Link 
                    to="/register" 
                    className="btn btn-primary text-sm"
                  >
                    注册
                  </Link>
                </div>
              )}
              
              <button
                onClick={() => setIsMobileMenuOpen(true)}
                className="md:hidden p-2 hover:bg-gray-100 rounded-lg"
              >
                <Menu className="w-6 h-6" />
              </button>
            </div>
          </div>
        </div>
        
        <div className="hidden md:block border-t border-gray-100">
          <nav className="container-layout flex items-center gap-8 py-3">
            <Link 
              to="/" 
              className="flex items-center gap-2 text-sm font-medium text-gray-700 hover:text-primary-600 transition-colors"
            >
              <Store className="w-4 h-4" />
              首页
            </Link>
            <Link 
              to="/products" 
              className="flex items-center gap-2 text-sm font-medium text-gray-700 hover:text-primary-600 transition-colors"
            >
              <PawPrint className="w-4 h-4" />
              全部商品
            </Link>
            <Link 
              to="/products?pet_type=dog" 
              className="text-sm font-medium text-gray-700 hover:text-primary-600 transition-colors"
            >
              狗狗专区
            </Link>
            <Link 
              to="/products?pet_type=cat" 
              className="text-sm font-medium text-gray-700 hover:text-primary-600 transition-colors"
            >
              猫咪专区
            </Link>
            <Link 
              to="/products?is_new=true" 
              className="text-sm font-medium text-gray-700 hover:text-primary-600 transition-colors"
            >
              新品上市
            </Link>
            <Link 
              to="/products?is_bestseller=true" 
              className="text-sm font-medium text-gray-700 hover:text-primary-600 transition-colors"
            >
              热销爆款
            </Link>
            <Link 
              to="/community" 
              className="text-sm font-medium text-gray-700 hover:text-primary-600 transition-colors"
            >
              社区互动
            </Link>
          </nav>
        </div>
      </header>
      
      {isMobileMenuOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <div 
            className="absolute inset-0 bg-black/50"
            onClick={() => setIsMobileMenuOpen(false)}
          />
          <div className="absolute right-0 top-0 bottom-0 w-80 bg-white shadow-xl overflow-y-auto">
            <div className="flex items-center justify-between p-4 border-b">
              <h2 className="text-lg font-semibold">菜单</h2>
              <button 
                onClick={() => setIsMobileMenuOpen(false)}
                className="p-2 hover:bg-gray-100 rounded-lg"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            
            <form onSubmit={handleSearch} className="p-4">
              <input
                type="text"
                placeholder="搜索商品..."
                className="input"
                value={searchKeyword}
                onChange={(e) => setSearchKeyword(e.target.value)}
              />
            </form>
            
            <nav className="p-4 space-y-2">
              <Link
                to="/"
                className="block px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                首页
              </Link>
              <Link
                to="/products"
                className="block px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                全部商品
              </Link>
              <Link
                to="/products?pet_type=dog"
                className="block px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                狗狗专区
              </Link>
              <Link
                to="/products?pet_type=cat"
                className="block px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                猫咪专区
              </Link>
              <Link
                to="/community"
                className="block px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                社区互动
              </Link>
              {isAuthenticated && (
                <>
                  <div className="h-px bg-gray-200 my-4" />
                  <Link
                    to="/user"
                    className="block px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                    onClick={() => setIsMobileMenuOpen(false)}
                  >
                    个人中心
                  </Link>
                  <Link
                    to="/orders"
                    className="block px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                    onClick={() => setIsMobileMenuOpen(false)}
                  >
                    我的订单
                  </Link>
                  <Link
                    to="/cart"
                    className="block px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-lg font-medium"
                    onClick={() => setIsMobileMenuOpen(false)}
                  >
                    购物车 ({cartCount})
                  </Link>
                </>
              )}
            </nav>
          </div>
        </div>
      )}
      
      <main className="flex-1">
        <Outlet />
      </main>
      
      <footer className="bg-gray-900 text-white">
        <div className="container-layout py-12">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <PawPrint className="w-8 h-8 text-primary-400" />
                <span className="text-xl font-bold">宠物商城</span>
              </div>
              <p className="text-gray-400 text-sm mb-4">
                专业的宠物用品电商平台，为您的爱宠提供优质的食品、玩具、用品等。
              </p>
              <div className="flex items-center gap-4">
                <a href="#" className="text-gray-400 hover:text-white transition-colors">
                  <span className="sr-only">微信</span>
                  <div className="w-8 h-8 bg-gray-800 rounded-lg flex items-center justify-center">
                    <Globe className="w-5 h-5" />
                  </div>
                </a>
                <a href="#" className="text-gray-400 hover:text-white transition-colors">
                  <span className="sr-only">微博</span>
                  <div className="w-8 h-8 bg-gray-800 rounded-lg flex items-center justify-center">
                    <Globe className="w-5 h-5" />
                  </div>
                </a>
              </div>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-4">购物指南</h3>
              <ul className="space-y-3">
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">购物流程</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">会员介绍</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">常见问题</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">联系客服</a></li>
              </ul>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-4">配送方式</h3>
              <ul className="space-y-3">
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">配送说明</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">配送范围</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">验货签收</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">订单跟踪</a></li>
              </ul>
            </div>
            
            <div>
              <h3 className="text-lg font-semibold mb-4">售后服务</h3>
              <ul className="space-y-3">
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">退换货政策</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">退款说明</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">投诉建议</a></li>
                <li><a href="#" className="text-gray-400 hover:text-white transition-colors text-sm">售后保障</a></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-gray-800 mt-12 pt-8">
            <div className="flex flex-col md:flex-row items-center justify-between gap-4">
              <p className="text-gray-400 text-sm">
                © 2024 宠物用品商城. 保留所有权利.
              </p>
              <div className="flex items-center gap-6 text-sm text-gray-400">
                <a href="#" className="hover:text-white transition-colors">隐私政策</a>
                <a href="#" className="hover:text-white transition-colors">服务条款</a>
                <a href="#" className="hover:text-white transition-colors">网站地图</a>
              </div>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default MainLayout;
