import api, { handleResponse } from './index';
import { User, LoginParams, RegisterParams, LoginResult } from '@/types';

export const authApi = {
  login: async (params: LoginParams): Promise<LoginResult> => {
    const response = await api.post('/auth/login', params);
    return handleResponse(response);
  },

  register: async (params: RegisterParams): Promise<User> => {
    const response = await api.post('/auth/register', params);
    return handleResponse(response);
  },

  logout: async (): Promise<void> => {
    await api.post('/auth/logout');
  },

  refreshToken: async (): Promise<{ access_token: string; refresh_token: string }> => {
    const response = await api.post('/auth/refresh-token');
    return handleResponse(response);
  },

  getCurrentUser: async (): Promise<User> => {
    const response = await api.get('/auth/me');
    return handleResponse(response);
  },

  verifyEmail: async (token: string): Promise<void> => {
    await api.get(`/auth/verify-email/${token}`);
  },

  sendVerificationCode: async (phone: string): Promise<void> => {
    await api.post('/auth/send-verification-code', null, {
      params: { phone }
    });
  },

  setupMFA: async (): Promise<{ secret: string; qr_code_url: string; backup_codes: string[] }> => {
    const response = await api.post('/auth/mfa/setup');
    return handleResponse(response);
  },

  verifyMFA: async (mfaCode: string): Promise<void> => {
    const response = await api.post('/auth/mfa/verify', { mfa_code: mfaCode });
    return handleResponse(response);
  },

  disableMFA: async (): Promise<void> => {
    await api.post('/auth/mfa/disable');
  },

  changePassword: async (oldPassword: string, newPassword: string, confirmPassword: string): Promise<void> => {
    await api.post('/auth/change-password', {
      old_password: oldPassword,
      new_password: newPassword,
      confirm_password: confirmPassword
    });
  },

  resetPassword: async (params: {
    email?: string;
    phone?: string;
    verification_code: string;
    new_password: string;
    confirm_password: string;
  }): Promise<void> => {
    await api.post('/auth/reset-password', params);
  },
};
