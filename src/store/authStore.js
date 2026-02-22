import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  user: null,
  userRole: null,
  isAuthenticated: false,
  
  login: (userData, role) => {
    console.log('Auth store login called with:', userData, role);
    set({ 
      user: userData, 
      userRole: role,
      isAuthenticated: true 
    });
  },
  
  logout: () => set({ 
    user: null, 
    userRole: null,
    isAuthenticated: false 
  }),
  
  updateUser: (userData) => set((state) => ({ 
    user: { ...state.user, ...userData } 
  })),
  
  setRole: (role) => set({ userRole: role }),
}));
