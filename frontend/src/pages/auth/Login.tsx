import React, { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import { useMutation } from 'react-query';
import { toast } from 'react-toastify';
import { Eye, EyeOff, Mail, Lock, Smartphone, Shield } from 'lucide-react';

import { authApi } from '@/api/auth';
import { useAuthStore } from '@/store';
import { LoginParams, LoginResult } from '@/types';

const loginSchema = yup.object({
  username: yup
    .string()
    .required('请输入用户名或邮箱'),
  password: yup
    .string()
    .min(6, '密码至少6个字符')
    .required('请输入密码'),
  mfaCode: yup
    .string()
    .optional(),
});

type LoginFormData = yup.InferType<typeof loginSchema>;

const LoginPage: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const redirectTo = searchParams.get('redirect') || '/';
  
  const { setUser, setTokens } = useAuthStore();
  
  const [showPassword, setShowPassword] = useState(false);
  const [mfaRequired, setMfaRequired] = useState(false);
  const [mfaToken, setMfaToken] = useState('');
  
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormData>({
    resolver: yupResolver(loginSchema),
  });
  
  const loginMutation = useMutation({
    mutationFn: (data: LoginParams) => authApi.login(data),
    onSuccess: (result: LoginResult) => {
      if (result.mfa_required) {
        setMfaRequired(true);
        setMfaToken(result.access_token);
        toast.info('请输入多因子认证码');
      } else {
        setTokens(result.access_token, result.refresh_token);
        setUser(result.user);
        localStorage.setItem('user', JSON.stringify(result.user));
        toast.success('登录成功');
        navigate(redirectTo);
      }
    },
    onError: (error: any) => {
      const message = error.response?.data?.message || '登录失败';
      toast.error(message);
    },
  });
  
  const onSubmit = (data: LoginFormData) => {
    loginMutation.mutate({
      username: data.username,
      password: data.password,
      mfa_code: data.mfaCode,
    });
  };
  
  return (
    <div className="card p-8">
      <div className="text-center mb-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">欢迎回来</h1>
        <p className="text-gray-500">登录您的宠物商城账号</p>
      </div>
      
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {!mfaRequired ? (
          <>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                用户名 / 邮箱
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  type="text"
                  placeholder="请输入用户名或邮箱"
                  className={`input pl-10 ${errors.username ? 'input-error' : ''}`}
                  {...register('username')}
                />
              </div>
              {errors.username && (
                <p className="mt-1 text-sm text-red-600">{errors.username.message}</p>
              )}
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                密码
              </label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  placeholder="请输入密码"
                  className={`input pl-10 pr-10 ${errors.password ? 'input-error' : ''}`}
                  {...register('password')}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                >
                  {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                </button>
              </div>
              {errors.password && (
                <p className="mt-1 text-sm text-red-600">{errors.password.message}</p>
              )}
            </div>
            
            <div className="flex items-center justify-between">
              <label className="flex items-center">
                <input type="checkbox" className="rounded border-gray-300 text-primary-600 focus:ring-primary-500" />
                <span className="ml-2 text-sm text-gray-600">记住我</span>
              </label>
              <Link to="/forgot-password" className="text-sm text-primary-600 hover:text-primary-700">
                忘记密码？
              </Link>
            </div>
          </>
        ) : (
          <div>
            <div className="text-center mb-6">
              <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-100 rounded-full mb-4">
                <Shield className="w-8 h-8 text-primary-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">多因子认证</h3>
              <p className="text-sm text-gray-500">请输入您的认证器APP中显示的6位验证码</p>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                验证码
              </label>
              <div className="relative">
                <Smartphone className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  type="text"
                  placeholder="请输入6位验证码"
                  className={`input pl-10 text-center text-2xl tracking-widest ${errors.mfaCode ? 'input-error' : ''}`}
                  maxLength={6}
                  {...register('mfaCode')}
                />
              </div>
              {errors.mfaCode && (
                <p className="mt-1 text-sm text-red-600">{errors.mfaCode.message}</p>
              )}
            </div>
            
            <button
              type="button"
              onClick={() => {
                setMfaRequired(false);
                setMfaToken('');
              }}
              className="w-full text-center text-sm text-primary-600 hover:text-primary-700"
            >
              返回登录页面
            </button>
          </div>
        )}
        
        <button
          type="submit"
          disabled={isSubmitting || loginMutation.isLoading}
          className="w-full btn btn-lg btn-primary"
        >
          {isSubmitting || loginMutation.isLoading ? '登录中...' : '登录'}
        </button>
      </form>
      
      <div className="mt-8">
        <div className="relative">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t border-gray-200" />
          </div>
          <div className="relative flex justify-center text-sm">
            <span className="px-2 bg-white text-gray-500">还没有账号？</span>
          </div>
        </div>
        
        <div className="mt-6">
          <Link
            to="/register"
            className="w-full btn btn-lg btn-outline"
          >
            立即注册
          </Link>
        </div>
      </div>
      
      <div className="mt-6 text-center">
        <p className="text-xs text-gray-400">
          登录即表示您同意我们的
          <a href="#" className="text-primary-600 hover:underline">服务条款</a>
          和
          <a href="#" className="text-primary-600 hover:underline">隐私政策</a>
        </p>
      </div>
    </div>
  );
};

export default LoginPage;
