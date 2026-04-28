export interface User {
  id: number;
  username: string;
  email: string;
  phone?: string;
  nickname?: string;
  avatar?: string;
  gender?: string;
  birthday?: string;
  role: string;
  status: string;
  mfa_enabled: boolean;
  email_verified: boolean;
  phone_verified: boolean;
  points_balance: number;
  membership_level_id?: number;
  last_login_at?: string;
  created_at: string;
  updated_at: string;
  preferred_language: string;
}

export interface Category {
  id: number;
  name: string;
  name_en?: string;
  slug: string;
  description?: string;
  icon?: string;
  image?: string;
  parent_id?: number;
  sort_order: number;
  is_active: boolean;
  pet_types: string[];
  children?: Category[];
  created_at: string;
  updated_at: string;
}

export interface Brand {
  id: number;
  name: string;
  name_en?: string;
  slug: string;
  description?: string;
  logo?: string;
  website?: string;
  country?: string;
  is_active: boolean;
  sort_order: number;
  created_at: string;
  updated_at: string;
}

export interface Product {
  id: number;
  name: string;
  name_en?: string;
  slug: string;
  sku: string;
  category_id: number;
  brand_id?: number;
  description?: string;
  short_description?: string;
  base_price: number;
  sale_price?: number;
  cost_price?: number;
  stock_quantity: number;
  low_stock_threshold: number;
  weight?: number;
  dimensions?: Record<string, any>;
  main_image?: string;
  images: string[];
  attributes: Record<string, any>;
  specifications: any[];
  suitable_pet_types: string[];
  suitable_pet_breeds: string[];
  suitable_pet_ages: string[];
  is_featured: boolean;
  is_new: boolean;
  is_bestseller: boolean;
  status: string;
  tags: string[];
  view_count: number;
  sales_count: number;
  review_count: number;
  average_rating?: number;
  category?: Category;
  brand?: Brand;
  skus?: SKU[];
  category_name?: string;
  brand_name?: string;
  created_at: string;
  updated_at: string;
}

export interface SKU {
  id: number;
  product_id: number;
  sku_code: string;
  name?: string;
  attributes: Record<string, any>;
  price: number;
  sale_price?: number;
  cost_price?: number;
  stock_quantity: number;
  low_stock_threshold: number;
  weight?: number;
  image?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CartItem {
  id: number;
  cart_id: number;
  product_id: number;
  sku_id?: number;
  quantity: number;
  unit_price: number;
  total_price: number;
  selected_attributes: Record<string, any>;
  is_selected: number;
  product_name?: string;
  product_image?: string;
  product_slug?: string;
  created_at: string;
  updated_at: string;
}

export interface Cart {
  id: number;
  user_id: number;
  total_quantity: number;
  total_amount: number;
  items: CartItem[];
  created_at: string;
  updated_at: string;
}

export interface OrderItem {
  id: number;
  order_id: number;
  product_id: number;
  sku_id?: number;
  product_name: string;
  sku_code?: string;
  quantity: number;
  unit_price: number;
  total_price: number;
  attributes: Record<string, any>;
  image?: string;
  is_reviewed: boolean;
  created_at: string;
  updated_at: string;
}

export interface Order {
  id: number;
  order_no: string;
  user_id: number;
  status: string;
  subtotal_amount: number;
  shipping_fee: number;
  discount_amount: number;
  coupon_discount: number;
  points_discount: number;
  total_amount: number;
  paid_amount: number;
  payment_method?: string;
  payment_status: string;
  shipping_address_id?: number;
  shipping_address: Record<string, any>;
  shipping_method?: string;
  tracking_no?: string;
  coupon_id?: number;
  points_used: number;
  customer_notes?: string;
  admin_notes?: string;
  paid_at?: string;
  shipped_at?: string;
  delivered_at?: string;
  completed_at?: string;
  cancelled_at?: string;
  cancel_reason?: string;
  items?: OrderItem[];
  item_count?: number;
  first_product_name?: string;
  first_product_image?: string;
  username?: string;
  user_nickname?: string;
  created_at: string;
  updated_at: string;
}

export interface Address {
  id: number;
  user_id: number;
  name: string;
  phone: string;
  alternative_phone?: string;
  province: string;
  province_code?: string;
  city: string;
  city_code?: string;
  district: string;
  district_code?: string;
  street: string;
  detail?: string;
  postal_code?: string;
  full_address: string;
  is_default: boolean;
  is_deleted: boolean;
  label?: string;
  created_at: string;
  updated_at: string;
}

export interface Pet {
  id: number;
  user_id: number;
  name: string;
  pet_type: string;
  breed_id?: number;
  breed_name?: string;
  gender: string;
  birthday?: string;
  weight?: number;
  avatar?: string;
  description?: string;
  is_neutered: boolean;
  is_vaccinated: boolean;
  created_at: string;
  updated_at: string;
}

export interface Post {
  id: number;
  user_id: number;
  pet_id?: number;
  title: string;
  content: string;
  images: string[];
  videos: string[];
  tags: string[];
  category?: string;
  is_published: boolean;
  is_featured: boolean;
  view_count: number;
  like_count: number;
  comment_count: number;
  share_count: number;
  language: string;
  author?: {
    id: number;
    username: string;
    nickname?: string;
    avatar?: string;
  };
  created_at: string;
  updated_at: string;
}

export interface Comment {
  id: number;
  post_id: number;
  user_id: number;
  parent_id?: number;
  content: string;
  images: string[];
  like_count: number;
  is_approved: boolean;
  is_deleted: boolean;
  author?: {
    id: number;
    username: string;
    nickname?: string;
    avatar?: string;
  };
  created_at: string;
  updated_at: string;
}

export interface SubscriptionPlan {
  id: number;
  name: string;
  name_en?: string;
  description?: string;
  cycle_type: string;
  cycle_value: number;
  price: number;
  original_price?: number;
  discount_percent: number;
  shipping_included: boolean;
  suitable_pet_types: string[];
  products: any[];
  is_active: boolean;
  sort_order: number;
  created_at: string;
  updated_at: string;
}

export interface Subscription {
  id: number;
  subscription_no: string;
  user_id: number;
  plan_id: number;
  pet_id?: number;
  status: string;
  start_date: string;
  next_delivery_date?: string;
  end_date?: string;
  total_cycles: number;
  completed_cycles: number;
  remaining_cycles: number;
  total_amount: number;
  paid_amount: number;
  shipping_address_id?: number;
  custom_products: any[];
  paused_at?: string;
  cancelled_at?: string;
  cancel_reason?: string;
  created_at: string;
  updated_at: string;
}

export interface Coupon {
  id: number;
  coupon_code: string;
  name: string;
  name_en?: string;
  description?: string;
  type: string;
  discount_amount?: number;
  discount_percent?: number;
  max_discount_amount?: number;
  min_order_amount?: number;
  applicable_products: number[];
  excluded_products: number[];
  applicable_categories: number[];
  applicable_user_levels: number[];
  start_time: string;
  end_time?: string;
  total_quantity: number;
  used_quantity: number;
  per_user_limit: number;
  is_public: boolean;
  is_new_user_only: boolean;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface Promotion {
  id: number;
  promotion_no: string;
  name: string;
  name_en?: string;
  description?: string;
  type: string;
  config: Record<string, any>;
  applicable_products: number[];
  excluded_products: number[];
  applicable_categories: number[];
  applicable_brands: number[];
  applicable_user_levels: number[];
  start_time: string;
  end_time?: string;
  usage_limit?: number;
  usage_count: number;
  per_user_limit: number;
  min_order_amount?: number;
  status: string;
  is_featured: boolean;
  banner_image?: string;
  created_at: string;
  updated_at: string;
}

export interface ApiResponse<T = any> {
  success: boolean;
  code: number;
  message: string;
  data?: T;
  timestamp: string;
}

export interface PaginatedResponse<T = any> {
  success: boolean;
  code: number;
  message: string;
  data: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  timestamp: string;
}

export interface LoginParams {
  username: string;
  password: string;
  mfa_code?: string;
}

export interface RegisterParams {
  username: string;
  email: string;
  password: string;
  confirm_password: string;
  phone?: string;
  nickname?: string;
}

export interface LoginResult {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
  mfa_required: boolean;
}

export interface CreateOrderParams {
  address_id: number;
  coupon_code?: string;
  use_points?: number;
  shipping_method?: string;
  customer_notes?: string;
}

export interface AddToCartParams {
  product_id: number;
  sku_id?: number;
  quantity: number;
  selected_attributes?: Record<string, any>;
}

export interface AfterSalesParams {
  type: string;
  reason: string;
  description?: string;
  order_item_id?: number;
  quantity: number;
  refund_amount?: number;
  images?: string[];
}
