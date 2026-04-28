import React, { useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from '@/store';

import MainLayout from '@/layouts/MainLayout';
import AuthLayout from '@/layouts/AuthLayout';
import AdminLayout from '@/layouts/AdminLayout';

import HomePage from '@/pages/Home';
import ProductListPage from '@/pages/products/List';
import ProductDetailPage from '@/pages/products/Detail';
import CartPage from '@/pages/Cart';
import CheckoutPage from '@/pages/Checkout';
import OrderListPage from '@/pages/orders/List';
import OrderDetailPage from '@/pages/orders/Detail';
import LoginPage from '@/pages/auth/Login';
import RegisterPage from '@/pages/auth/Register';
import ProfilePage from '@/pages/user/Profile';
import AddressBookPage from '@/pages/user/AddressBook';
import PointsPage from '@/pages/user/Points';
import PetsPage from '@/pages/user/Pets';
import SubscriptionsPage from '@/pages/user/Subscriptions';
import CommunityPage from '@/pages/community/List';
import PostDetailPage from '@/pages/community/Detail';

import AdminDashboard from '@/pages/admin/Dashboard';
import AdminProducts from '@/pages/admin/products/Products';
import AdminCategories from '@/pages/admin/products/Categories';
import AdminBrands from '@/pages/admin/products/Brands';
import AdminOrders from '@/pages/admin/orders/Orders';
import AdminAfterSales from '@/pages/admin/orders/AfterSales';
import AdminUsers from '@/pages/admin/users/Users';
import AdminReports from '@/pages/admin/reports/Reports';
import AdminMarketing from '@/pages/admin/marketing/Marketing';
import AdminRisk from '@/pages/admin/risk/Risk';

import NotFoundPage from '@/pages/NotFound';

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated } = useAuthStore();
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  return <>{children}</>;
};

const AdminRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, user } = useAuthStore();
  
  if (!isAuthenticated) {
    return <Navigate to="/admin/login" replace />;
  }
  
  if (user?.role !== 'admin' && user?.role !== 'super_admin') {
    return <Navigate to="/" replace />;
  }
  
  return <>{children}</>;
};

const App: React.FC = () => {
  const { user, setUser, accessToken } = useAuthStore();
  
  useEffect(() => {
    const savedUser = localStorage.getItem('user');
    if (savedUser && accessToken) {
      try {
        const parsedUser = JSON.parse(savedUser);
        setUser(parsedUser);
      } catch (e) {
        console.error('Failed to parse user from localStorage:', e);
      }
    }
  }, [accessToken, setUser]);
  
  return (
    <Routes>
      <Route element={<MainLayout />}>
        <Route index element={<HomePage />} />
        <Route path="products" element={<ProductListPage />} />
        <Route path="products/:id" element={<ProductDetailPage />} />
        <Route path="cart" element={<CartPage />} />
        <Route path="checkout" element={
          <ProtectedRoute>
            <CheckoutPage />
          </ProtectedRoute>
        } />
        <Route path="orders" element={
          <ProtectedRoute>
            <OrderListPage />
          </ProtectedRoute>
        } />
        <Route path="orders/:id" element={
          <ProtectedRoute>
            <OrderDetailPage />
          </ProtectedRoute>
        } />
        <Route path="user" element={
          <ProtectedRoute>
            <ProfilePage />
          </ProtectedRoute>
        } />
        <Route path="user/addresses" element={
          <ProtectedRoute>
            <AddressBookPage />
          </ProtectedRoute>
        } />
        <Route path="user/points" element={
          <ProtectedRoute>
            <PointsPage />
          </ProtectedRoute>
        } />
        <Route path="user/pets" element={
          <ProtectedRoute>
            <PetsPage />
          </ProtectedRoute>
        } />
        <Route path="user/subscriptions" element={
          <ProtectedRoute>
            <SubscriptionsPage />
          </ProtectedRoute>
        } />
        <Route path="community" element={<CommunityPage />} />
        <Route path="community/posts/:id" element={<PostDetailPage />} />
      </Route>
      
      <Route element={<AuthLayout />}>
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />
      </Route>
      
      <Route path="admin" element={
        <AdminRoute>
          <AdminLayout />
        </AdminRoute>
      }>
        <Route index element={<Navigate to="/admin/dashboard" replace />} />
        <Route path="dashboard" element={<AdminDashboard />} />
        <Route path="products" element={<AdminProducts />} />
        <Route path="categories" element={<AdminCategories />} />
        <Route path="brands" element={<AdminBrands />} />
        <Route path="orders" element={<AdminOrders />} />
        <Route path="after-sales" element={<AdminAfterSales />} />
        <Route path="users" element={<AdminUsers />} />
        <Route path="reports" element={<AdminReports />} />
        <Route path="marketing" element={<AdminMarketing />} />
        <Route path="risk" element={<AdminRisk />} />
      </Route>
      
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
};

export default App;
