import api, { handleResponse, handlePaginatedResponse } from './index';
import { Product, Category, Brand, PaginatedResponse } from '@/types';

export interface ProductSearchParams {
  keyword?: string;
  category_id?: number;
  category_slug?: string;
  brand_id?: number;
  brand_slug?: string;
  min_price?: number;
  max_price?: number;
  pet_type?: string;
  pet_breed?: string;
  pet_age?: string;
  is_featured?: boolean;
  is_new?: boolean;
  is_bestseller?: boolean;
  status?: string;
  tags?: string[];
  sort_by?: string;
  sort_order?: string;
  page?: number;
  page_size?: number;
}

export const productsApi = {
  getProducts: async (params?: ProductSearchParams): Promise<PaginatedResponse<Product>> => {
    const response = await api.get('/products/', { params });
    return handlePaginatedResponse(response);
  },

  getProduct: async (productId: number): Promise<Product> => {
    const response = await api.get(`/products/${productId}`);
    return handleResponse(response);
  },

  getProductBySlug: async (slug: string): Promise<Product> => {
    const response = await api.get(`/products/slug/${slug}`);
    return handleResponse(response);
  },

  getCategories: async (parentId?: number, includeChildren: boolean = true): Promise<Category[]> => {
    const response = await api.get('/categories/', {
      params: { parent_id: parentId, include_children: includeChildren }
    });
    return handleResponse(response);
  },

  getCategory: async (categoryId: number): Promise<Category> => {
    const response = await api.get(`/categories/${categoryId}`);
    return handleResponse(response);
  },

  getCategoryBySlug: async (slug: string): Promise<Category> => {
    const response = await api.get(`/categories/slug/${slug}`);
    return handleResponse(response);
  },

  getBrands: async (isActive?: boolean): Promise<Brand[]> => {
    const response = await api.get('/brands/', { params: { is_active: isActive } });
    return handleResponse(response);
  },

  getBrand: async (brandId: number): Promise<Brand> => {
    const response = await api.get(`/brands/${brandId}`);
    return handleResponse(response);
  },

  getBrandBySlug: async (slug: string): Promise<Brand> => {
    const response = await api.get(`/brands/slug/${slug}`);
    return handleResponse(response);
  },

  getPersonalizedRecommendations: async (limit: number = 10): Promise<Product[]> => {
    const response = await api.get('/products/recommendations/personalized', { params: { limit } });
    return handleResponse(response);
  },

  getRelatedProducts: async (productId: number, limit: number = 10): Promise<Product[]> => {
    const response = await api.get(`/products/related/${productId}`, { params: { limit } });
    return handleResponse(response);
  },

  getBestsellers: async (limit: number = 20): Promise<Product[]> => {
    const response = await api.get('/products/bestsellers', { params: { limit } });
    return handleResponse(response);
  },

  getNewArrivals: async (limit: number = 20): Promise<Product[]> => {
    const response = await api.get('/products/new-arrivals', { params: { limit } });
    return handleResponse(response);
  },
};
