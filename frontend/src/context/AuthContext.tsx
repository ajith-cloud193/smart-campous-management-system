import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { io, Socket } from 'socket.io-client';
import { api } from '../services/api';
import { NotificationItem, User } from '../types';
import { useTheme } from './ThemeContext';

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  notifications: NotificationItem[];
  unreadCount: number;
  login: (email: string, password: string) => Promise<User>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  fetchNotifications: () => Promise<void>;
  markNotificationRead: (id: number) => Promise<void>;
  markAllRead: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const { setThemeMode, setReducedMotionMode } = useTheme();

  const fetchNotifications = useCallback(async () => {
    if (!localStorage.getItem('sc_access_token')) return;
    try {
      const res = await api.get('/notifications?per_page=15');
      setNotifications(res.data?.data || []);
      setUnreadCount(res.data?.meta?.unread_count ?? 0);
    } catch {
      // ignore background notification errors
    }
  }, []);

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem('sc_access_token');
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await api.get('/auth/me');
      const u: User = res.data.data;
      setUser(u);
      if (u.preferred_theme) setThemeMode(u.preferred_theme);
      setReducedMotionMode(Boolean(u.reduced_motion));
      await fetchNotifications();
    } catch {
      localStorage.removeItem('sc_access_token');
      localStorage.removeItem('sc_refresh_token');
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, [fetchNotifications, setReducedMotionMode, setThemeMode]);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  // Real-time WebSocket notifications
  useEffect(() => {
    const token = localStorage.getItem('sc_access_token');
    if (!user || !token) return;
    const socketUrl = import.meta.env.VITE_SOCKET_URL || window.location.origin;
    const socket: Socket = io(socketUrl, {
      transports: ['websocket', 'polling'],
      autoConnect: true,
    });
    socket.on('connect', () => {
      socket.emit('authenticate', { token });
    });
    socket.on('notification:new', () => {
      fetchNotifications();
    });
    return () => {
      socket.disconnect();
    };
  }, [user, fetchNotifications]);

  const login = async (email: string, password: string): Promise<User> => {
    const res = await api.post('/auth/login', { email, password });
    const { access_token, refresh_token, user: loggedUser } = res.data.data;
    localStorage.setItem('sc_access_token', access_token);
    localStorage.setItem('sc_refresh_token', refresh_token);
    setUser(loggedUser);
    if (loggedUser.preferred_theme) setThemeMode(loggedUser.preferred_theme);
    setReducedMotionMode(Boolean(loggedUser.reduced_motion));
    await fetchNotifications();
    return loggedUser;
  };

  const logout = async () => {
    try {
      await api.post('/auth/logout');
    } catch {
      // proceed with client cleanup
    }
    localStorage.removeItem('sc_access_token');
    localStorage.removeItem('sc_refresh_token');
    setUser(null);
    setNotifications([]);
    setUnreadCount(0);
  };

  const markNotificationRead = async (id: number) => {
    await api.put(`/notifications/${id}/read`);
    await fetchNotifications();
  };

  const markAllRead = async () => {
    await api.put('/notifications/read-all');
    await fetchNotifications();
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        notifications,
        unreadCount,
        login,
        logout,
        refreshUser,
        fetchNotifications,
        markNotificationRead,
        markAllRead,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
