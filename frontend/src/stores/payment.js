import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const usePaymentStore = create((set, get) => ({
  balance: 0,
  transactions: [],
  isLoading: false,
  error: null,

  // Fetch user balance
  fetchBalance: async (token) => {
    set({ isLoading: true, error: null });
    try {
      const response = await axios.get(`${API_URL}/api/payments/balance`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      set({ balance: response.data.balance, isLoading: false });
      return response.data;
    } catch (error) {
      set({ error: error.response?.data?.detail || 'Failed to fetch balance', isLoading: false });
      throw error;
    }
  },

  // Fund account
  fundAccount: async (amount, token) => {
    set({ isLoading: true, error: null });
    try {
      const response = await axios.post(
        `${API_URL}/api/payments/fund-account`,
        { amount },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      set({ isLoading: false });
      return response.data;
    } catch (error) {
      set({ error: error.response?.data?.detail || 'Failed to fund account', isLoading: false });
      throw error;
    }
  },

  // Get transaction history
  getTransactions: async (token, skip = 0, limit = 20) => {
    set({ isLoading: true, error: null });
    try {
      const response = await axios.get(
        `${API_URL}/api/payments/transactions?skip=${skip}&limit=${limit}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      set({ transactions: response.data.transactions, isLoading: false });
      return response.data;
    } catch (error) {
      set({ error: error.response?.data?.detail || 'Failed to fetch transactions', isLoading: false });
      throw error;
    }
  },

  reset: () => set({ balance: 0, transactions: [], error: null })
}));



// ... (keep usePaymentStore as is)

export const useOrderStore = create(
  persist(
    (set, get) => ({
      cart: [],
      orders: [],
      isLoading: false,
      error: null,

      // Add item to cart
      addToCart: (item) => {
        const cart = get().cart;
        const existingItem = cart.find(i => i.item_id === item.item_id);
        
        if (existingItem) {
          set({
            cart: cart.map(i => 
              i.item_id === item.item_id 
                ? { ...i, quantity: i.quantity + 1 }
                : i
            )
          });
        } else {
          set({ cart: [...cart, { ...item, quantity: 1 }] });
        }
      },

      // Remove from cart
      removeFromCart: (itemId) => {
        set({ cart: get().cart.filter(i => i.item_id !== itemId) });
      },

      // Update quantity
      updateQuantity: (itemId, quantity) => {
        if (quantity <= 0) {
          get().removeFromCart(itemId);
        } else {
          set({
            cart: get().cart.map(i =>
              i.item_id === itemId ? { ...i, quantity } : i
            )
          });
        }
      },

      // Get cart total
      getCartTotal: () => {
        return get().cart.reduce((total, item) => total + (item.price * item.quantity), 0);
      },

      // Clear cart
      clearCart: () => set({ cart: [] }),

      // Create order
      createOrder: async (restaurantId, deliveryAddress, notes, token) => {
        set({ isLoading: true, error: null });
        try {
          const cart = get().cart;
          const items = cart.map(item => ({
            item_id: item.item_id,
            quantity: item.quantity,
            price: item.price
          }));

          const response = await axios.post(
            `${API_URL}/api/orders`,
            {
              restaurant_id: restaurantId,
              items,
              delivery_address: deliveryAddress,
              notes
            },
            { headers: { Authorization: `Bearer ${token}` } }
          );

          // Clear cart on successful order
          set({ cart: [], isLoading: false });
          return response.data;
        } catch (error) {
          set({ error: error.response?.data?.detail || 'Failed to create order', isLoading: false });
          throw error;
        }
      },

      // Get orders
      getOrders: async (token, skip = 0, limit = 20) => {
        set({ isLoading: true, error: null });
        try {
          const response = await axios.get(
            `${API_URL}/api/orders?skip=${skip}&limit=${limit}`,
            { headers: { Authorization: `Bearer ${token}` } }
          );
          set({ orders: response.data.orders, isLoading: false });
          return response.data;
        } catch (error) {
          set({ error: error.response?.data?.detail || 'Failed to fetch orders', isLoading: false });
          throw error;
        }
      },

      reset: () => set({ cart: [], orders: [], error: null })
    }),
    {
      name: 'order-storage',
      partialize: (state) => ({ cart: state.cart }), // Only persist cart
    }
  )
);
