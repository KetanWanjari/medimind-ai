/** Authentication context for MediMind AI */
import React, { createContext, useContext, useState, useEffect, useCallback, ReactNode } from 'react';
import { api } from '../services/api';
import type { User, UserRole, TokenResponse, AuthStatus } from '../types';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string, rememberMe?: boolean) => Promise<void>;
  register: (data: {
    email: string;
    username: string;
    password: string;
    full_name: string;
    phone?: string;
    date_of_birth?: string;
    gender?: string;
    role: UserRole;
  }) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  hasRole: (roles: UserRole[]) => boolean;
  hasPermission: (permission: string) => boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    if (!api.isAuthenticated()) {
      setUser(null);
      setIsLoading(false);
      return;
    }

    try {
      const userData = await api.get<User>('/auth/me');
      setUser(userData);
    } catch {
      setUser(null);
      api.logout();
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const login = async (email: string, password: string, rememberMe = false) => {
    const response = await api.post<TokenResponse>('/auth/login', {
      email,
      password,
      remember_me: rememberMe,
    });

    api.setTokens(response.access_token, response.refresh_token);
    setUser(response.user);
  };

  const register = async (data: {
    email: string;
    username: string;
    password: string;
    full_name: string;
    phone?: string;
    date_of_birth?: string;
    gender?: string;
    role: UserRole;
  }) => {
    const response = await api.post<TokenResponse>('/auth/register', data);
    api.setTokens(response.access_token, response.refresh_token);
    setUser(response.user);
  };

  const logout = async () => {
    try {
      await api.post('/auth/logout');
    } catch {
      // Ignore logout errors
    } finally {
      api.logout();
      setUser(null);
    }
  };

  const hasRole = (roles: UserRole[]): boolean => {
    if (!user) return false;
    // This is a simplified check - in reality you'd check against the user's role
    // For now, we'll need to fetch the role name from the user data
    // Since we only have role_id, we'd need to fetch the role or store it
    return true; // Placeholder
  };

  const hasPermission = (permission: string): boolean => {
    if (!user) return false;
    // Simplified permission check
    return true; // Placeholder
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        register,
        logout,
        refreshUser,
        hasRole,
        hasPermission,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}