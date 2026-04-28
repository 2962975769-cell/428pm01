import api, { handleResponse } from './index';
import { Cart, CartItem, AddToCartParams } from '@/types';

export const cartApi = {
  getCart: async (): Promise<Cart> => {
    const response = await api.get('/carts/');
    return handleResponse(response);
  },

  addToCart: async (params: AddToCartParams): Promise<CartItem> => {
    const response = await api.post('/carts/add', params);
    return handleResponse(response);
  },

  updateCartItem: async (itemId: number, quantity?: number, isSelected?: number): Promise<CartItem> => {
    const response = await api.put(`/carts/items/${itemId}`, {
      quantity,
      is_selected: isSelected
    });
    return handleResponse(response);
  },

  removeCartItem: async (itemId: number): Promise<void> => {
    await api.delete(`/carts/items/${itemId}`);
  },

  clearCart: async (): Promise<void> => {
    await api.delete('/carts/clear');
  },

  getCartCount: async (): Promise<{ total_quantity: number; total_amount: number }> => {
    const response = await api.get('/carts/count');
    return handleResponse(response);
  },
};
