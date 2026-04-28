import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { User, Cart, CartItem } from '@/types';

interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  
  setUser: (user: User | null) => void;
  setTokens: (accessToken: string, refreshToken: string) => void;
  clearAuth: () => void;
  setLoading: (isLoading: boolean) => void;
}

interface CartState {
  cart: Cart | null;
  isLoading: boolean;
  
  setCart: (cart: Cart | null) => void;
  updateCartItem: (itemId: number, quantity: number, isSelected: number) => void;
  removeCartItem: (itemId: number) => void;
  addCartItem: (item: CartItem) => void;
  clearCart: () => void;
  setLoading: (isLoading: boolean) => void;
}

interface AppState {
  language: string;
  sidebarOpen: boolean;
  
  setLanguage: (language: string) => void;
  toggleSidebar: () => void;
  setSidebarOpen: (isOpen: boolean) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      isAuthenticated: false,
      isLoading: false,
      
      setUser: (user) => set({ user }),
      
      setTokens: (accessToken, refreshToken) => {
        localStorage.setItem('access_token', accessToken);
        localStorage.setItem('refresh_token', refreshToken);
        set({ 
          accessToken, 
          refreshToken, 
          isAuthenticated: true 
        });
      },
      
      clearAuth: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        set({ 
          user: null, 
          accessToken: null, 
          refreshToken: null, 
          isAuthenticated: false 
        });
      },
      
      setLoading: (isLoading) => set({ isLoading }),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ 
        user: state.user,
        accessToken: state.accessToken,
        refreshToken: state.refreshToken,
        isAuthenticated: state.isAuthenticated 
      }),
    }
  )
);

export const useCartStore = create<CartState>()(
  (set, get) => ({
    cart: null,
    isLoading: false,
    
    setCart: (cart) => set({ cart }),
    
    updateCartItem: (itemId, quantity, isSelected) => {
      const { cart } = get();
      if (!cart) return;
      
      const updatedItems = cart.items.map(item => {
        if (item.id === itemId) {
          return {
            ...item,
            quantity,
            is_selected: isSelected,
            total_price: item.unit_price * quantity
          };
        }
        return item;
      });
      
      const totalQuantity = updatedItems.reduce((sum, item) => sum + item.quantity, 0);
      const totalAmount = updatedItems.reduce((sum, item) => sum + item.total_price, 0);
      
      set({
        cart: {
          ...cart,
          items: updatedItems,
          total_quantity: totalQuantity,
          total_amount: totalAmount
        }
      });
    },
    
    removeCartItem: (itemId) => {
      const { cart } = get();
      if (!cart) return;
      
      const updatedItems = cart.items.filter(item => item.id !== itemId);
      const totalQuantity = updatedItems.reduce((sum, item) => sum + item.quantity, 0);
      const totalAmount = updatedItems.reduce((sum, item) => sum + item.total_price, 0);
      
      set({
        cart: {
          ...cart,
          items: updatedItems,
          total_quantity: totalQuantity,
          total_amount: totalAmount
        }
      });
    },
    
    addCartItem: (item) => {
      const { cart } = get();
      
      if (!cart) {
        set({
          cart: {
            id: 0,
            user_id: 0,
            total_quantity: item.quantity,
            total_amount: item.total_price,
            items: [item],
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString()
          }
        });
        return;
      }
      
      const existingItem = cart.items.find(
        i => i.product_id === item.product_id && i.sku_id === item.sku_id
      );
      
      let updatedItems;
      
      if (existingItem) {
        updatedItems = cart.items.map(i => {
          if (i.id === existingItem.id) {
            const newQuantity = i.quantity + item.quantity;
            return {
              ...i,
              quantity: newQuantity,
              total_price: i.unit_price * newQuantity
            };
          }
          return i;
        });
      } else {
        updatedItems = [...cart.items, item];
      }
      
      const totalQuantity = updatedItems.reduce((sum, item) => sum + item.quantity, 0);
      const totalAmount = updatedItems.reduce((sum, item) => sum + item.total_price, 0);
      
      set({
        cart: {
          ...cart,
          items: updatedItems,
          total_quantity: totalQuantity,
          total_amount: totalAmount
        }
      });
    },
    
    clearCart: () => set({ cart: null }),
    
    setLoading: (isLoading) => set({ isLoading }),
  })
);

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      language: 'zh-CN',
      sidebarOpen: false,
      
      setLanguage: (language) => set({ language }),
      
      toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
      
      setSidebarOpen: (isOpen) => set({ sidebarOpen: isOpen }),
    }),
    {
      name: 'app-storage',
      partialize: (state) => ({ language: state.language }),
    }
  )
);
