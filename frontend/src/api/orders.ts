import api, { handleResponse, handlePaginatedResponse } from './index';
import { Order, PaginatedResponse, CreateOrderParams, AfterSalesParams } from '@/types';

export const ordersApi = {
  createOrder: async (params: CreateOrderParams): Promise<Order> => {
    const response = await api.post('/orders/create', params);
    return handleResponse(response);
  },

  getOrders: async (params?: {
    status?: string;
    page?: number;
    page_size?: number;
  }): Promise<PaginatedResponse<Order>> => {
    const response = await api.get('/orders/', { params });
    return handlePaginatedResponse(response);
  },

  getOrder: async (orderId: number): Promise<Order> => {
    const response = await api.get(`/orders/${orderId}`);
    return handleResponse(response);
  },

  cancelOrder: async (orderId: number, cancelReason?: string): Promise<void> => {
    await api.post(`/orders/${orderId}/cancel`, null, {
      params: { cancel_reason: cancelReason }
    });
  },

  confirmReceipt: async (orderId: number): Promise<void> => {
    await api.post(`/orders/${orderId}/confirm`);
  },

  createAfterSales: async (orderId: number, params: AfterSalesParams): Promise<void> => {
    await api.post(`/orders/${orderId}/after-sales`, params);
  },

  getOrderLogistics: async (orderId: number): Promise<any> => {
    const response = await api.get(`/orders/${orderId}/logistics`);
    return handleResponse(response);
  },
};
