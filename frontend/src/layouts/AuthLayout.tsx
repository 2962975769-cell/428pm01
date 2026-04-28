import React from 'react';
import { Outlet, Link, Navigate } from 'react-router-dom';
import { useAuthStore } from '@/store';
import { PawPrint } from 'lucide-react';

const AuthLayout: React.FC = () => {
  const { isAuthenticated } = useAuthStore();
  
  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-secondary-50 flex flex-col">
      <header className="py-6 px-4">
        <div className="container-layout">
          <Link to="/" className="flex items-center gap-2">
            <PawPrint className="w-10 h-10 text-primary-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">宠物商城</h1>
              <p className="text-xs text-gray-500">Pet Shop</p>
            </div>
          </Link>
        </div>
      </header>
      
      <main className="flex-1 flex items-center justify-center px-4 py-12">
        <div className="w-full max-w-md">
          <Outlet />
        </div>
      </main>
      
      <footer className="py-6 px-4">
        <div className="container-layout text-center">
          <p className="text-sm text-gray-500">
            © 2024 宠物用品商城. 保留所有权利.
          </p>
          <div className="flex items-center justify-center gap-6 mt-3">
            <Link to="/" className="text-sm text-gray-500 hover:text-gray-700">首页</Link>
            <Link to="/products" className="text-sm text-gray-500 hover:text-gray-700">商品</Link>
            <a href="#" className="text-sm text-gray-500 hover:text-gray-700">帮助中心</a>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default AuthLayout;
