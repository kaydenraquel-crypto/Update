import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import axios from 'axios';
import toast from 'react-hot-toast';

// Types
interface User {
  id: number;
  email: string;
  username: string;
  full_name: string;
  subscription_tier: string;
  monthly_queries_used: number;
  queries_remaining: number;
  created_at: string;
}

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<boolean>;
  register: (userData: RegisterData) => Promise<boolean>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

interface RegisterData {
  email: string;
  username: string;
  password: string;
  full_name: string;
}

// Axios configuration
const API_BASE = process.env.REACT_APP_API_BASE || 'http://localhost:8000';

// Configure axios defaults
axios.defaults.baseURL = API_BASE;

// Create auth store
export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      loading: false,

      login: async (email: string, password: string): Promise<boolean> => {
        set({ loading: true });

        try {
          const response = await axios.post('/auth/login', {
            email,
            password,
          });

          const { access_token, user } = response.data;

          // Set up axios default authorization header
          axios.defaults.headers.common['Authorization'] = `Bearer ${access_token}`;

          set({
            user,
            token: access_token,
            isAuthenticated: true,
            loading: false,
          });

          toast.success(`Welcome back, ${user.username}!`);
          return true;
        } catch (error: any) {
          const message = error.response?.data?.detail || 'Login failed';
          toast.error(message);
          set({ loading: false });
          return false;
        }
      },

      register: async (userData: RegisterData): Promise<boolean> => {
        set({ loading: true });

        try {
          const response = await axios.post('/auth/register', userData);
          const user = response.data;

          // Auto-login after registration
          const loginSuccess = await get().login(userData.email, userData.password);

          if (loginSuccess) {
            toast.success(`Welcome to SuperNova AI, ${user.username}!`);
            return true;
          }

          set({ loading: false });
          return false;
        } catch (error: any) {
          const message = error.response?.data?.detail || 'Registration failed';
          toast.error(message);
          set({ loading: false });
          return false;
        }
      },

      logout: () => {
        // Clear axios default authorization header
        delete axios.defaults.headers.common['Authorization'];

        set({
          user: null,
          token: null,
          isAuthenticated: false,
          loading: false,
        });

        toast.success('Logged out successfully');
      },

      refreshUser: async () => {
        const { token } = get();
        if (!token) return;

        try {
          // Set authorization header if not already set
          if (!axios.defaults.headers.common['Authorization']) {
            axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
          }

          const response = await axios.get('/subscription/status');
          const userData = response.data;

          // Update user with latest subscription info
          set((state) => ({
            user: state.user ? {
              ...state.user,
              subscription_tier: userData.subscription_tier,
              monthly_queries_used: userData.monthly_queries_used,
              queries_remaining: userData.queries_remaining,
            } : null,
          }));
        } catch (error) {
          console.error('Failed to refresh user data:', error);
          // If token is invalid, logout
          if (axios.isAxiosError(error) && error.response?.status === 401) {
            get().logout();
          }
        }
      },
    }),
    {
      name: 'supernova-auth',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
      onRehydrateStorage: () => (state) => {
        // Set up axios header when rehydrating from storage
        if (state?.token) {
          axios.defaults.headers.common['Authorization'] = `Bearer ${state.token}`;
        }
      },
    }
  )
);

// Axios interceptor to handle 401 responses
axios.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const { logout } = useAuthStore.getState();
      logout();
      toast.error('Session expired. Please login again.');
    }
    return Promise.reject(error);
  }
);