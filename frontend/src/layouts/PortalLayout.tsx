import React, { useEffect, useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Accessibility,
  Bell,
  CheckCheck,
  GraduationCap,
  LogOut,
  Menu,
  Moon,
  Search,
  Sparkles,
  Sun,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { api } from '../services/api';

export interface NavItem {
  to: string;
  label: string;
  icon: React.ReactNode;
  end?: boolean;
}

interface PortalLayoutProps {
  title: string;
  subtitle: string;
  navItems: NavItem[];
  children: React.ReactNode;
}

export const PortalLayout: React.FC<PortalLayoutProps> = ({ title, subtitle, navItems, children }) => {
  const { user, logout, notifications, unreadCount, markNotificationRead, markAllRead } = useAuth();
  const { theme, toggleTheme, reducedMotion, toggleReducedMotion, enable3D, toggle3D, webGLSupported } = useTheme();
  const navigate = useNavigate();

  const [mobileOpen, setMobileOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<Array<{ type: string; title: string; subtitle: string }>>([]);
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    const q = searchQuery.trim();
    if (q.length < 2) {
      setSearchResults([]);
      return;
    }
    const timer = setTimeout(async () => {
      setSearching(true);
      try {
        const res = await api.get(`/search?q=${encodeURIComponent(q)}`);
        setSearchResults(res.data?.data?.results || []);
      } catch {
        setSearchResults([]);
      } finally {
        setSearching(false);
      }
    }, 260);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const sidebarContent = (
    <div className="flex flex-col h-full p-4">
      <Link to={`/${user?.role || 'student'}`} className="flex items-center gap-3 px-2 py-3 mb-4">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-400 to-indigo-600 flex items-center justify-center shadow-lg shadow-cyan-500/25">
          <GraduationCap className="w-6 h-6 text-white" />
        </div>
        <div>
          <p className="font-bold text-sm tracking-tight gradient-text">Aetheris Campus</p>
          <p className="text-[11px] text-slate-500 dark:text-slate-400 uppercase tracking-wider">{user?.role} Portal</p>
        </div>
      </Link>

      <nav className="flex-1 space-y-1 overflow-y-auto pr-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            onClick={() => setMobileOpen(false)}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                isActive
                  ? 'bg-gradient-to-r from-cyan-500/20 to-indigo-500/20 text-cyan-600 dark:text-cyan-300 border border-cyan-500/30 shadow-sm'
                  : 'text-slate-600 dark:text-slate-400 hover:bg-slate-200/60 dark:hover:bg-white/5 hover:text-slate-900 dark:hover:text-slate-100'
              }`
            }
          >
            {item.icon}
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="mt-4 pt-4 border-t border-slate-200/70 dark:border-white/10 space-y-2">
        <div className="flex items-center gap-3 px-2 py-2 rounded-xl bg-slate-100/80 dark:bg-white/5">
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-500 to-cyan-500 flex items-center justify-center text-white font-bold text-xs overflow-hidden shrink-0">
            {user?.avatar_url ? (
              <img src={user.avatar_url} alt={user.full_name} className="w-full h-full object-cover" />
            ) : (
              user?.full_name?.slice(0, 2).toUpperCase()
            )}
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-xs font-semibold truncate">{user?.full_name}</p>
            <p className="text-[11px] text-slate-500 dark:text-slate-400 truncate">{user?.email}</p>
          </div>
        </div>
        <button
          type="button"
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-xs font-semibold text-rose-500 hover:bg-rose-500/10 transition-colors"
        >
          <LogOut className="w-4 h-4" />
          Sign Out
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-slate-100 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 border-r border-slate-200/80 dark:border-white/10 bg-white/80 dark:bg-slate-900/60 backdrop-blur-xl sticky top-0 h-screen">
        {sidebarContent}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-slate-950/70 backdrop-blur-sm" onClick={() => setMobileOpen(false)} />
          <div className="relative w-72 max-w-[80vw] bg-white dark:bg-slate-900 h-full z-10 shadow-2xl">
            <button
              type="button"
              aria-label="Close navigation"
              onClick={() => setMobileOpen(false)}
              className="absolute top-4 right-4 p-1.5 rounded-lg hover:bg-slate-200/60 dark:hover:bg-white/10"
            >
              <X className="w-5 h-5" />
            </button>
            {sidebarContent}
          </div>
        </div>
      )}

      {/* Main Column */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 border-b border-slate-200/80 dark:border-white/10 bg-white/75 dark:bg-slate-950/75 backdrop-blur-xl px-4 sm:px-6 py-3">
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-3 min-w-0">
              <button
                type="button"
                aria-label="Open navigation"
                onClick={() => setMobileOpen(true)}
                className="lg:hidden p-2 rounded-xl hover:bg-slate-200/60 dark:hover:bg-white/10"
              >
                <Menu className="w-5 h-5" />
              </button>
              <div className="min-w-0">
                <h1 className="text-base sm:text-lg font-bold truncate">{title}</h1>
                <p className="text-xs text-slate-500 dark:text-slate-400 truncate hidden sm:block">{subtitle}</p>
              </div>
            </div>

            {/* Global Search */}
            <div className="relative hidden md:block w-72 lg:w-80">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Global search (courses, notices, IDs)..."
                aria-label="Global search"
                className="input-field pl-9 py-2 text-xs"
              />
              {searchQuery.trim().length >= 2 && (
                <div className="absolute left-0 right-0 mt-2 glass-panel rounded-xl p-2 max-h-72 overflow-y-auto z-50">
                  {searching ? (
                    <p className="text-xs text-slate-400 p-2">Searching campus records...</p>
                  ) : searchResults.length === 0 ? (
                    <p className="text-xs text-slate-400 p-2">No matching records found.</p>
                  ) : (
                    searchResults.map((res, idx) => (
                      <div
                        key={idx}
                        className="px-2.5 py-2 rounded-lg hover:bg-slate-200/60 dark:hover:bg-white/10 cursor-pointer"
                        onClick={() => setSearchQuery('')}
                      >
                        <span className="text-[10px] font-bold uppercase text-cyan-500">{res.type}</span>
                        <p className="text-xs font-semibold truncate">{res.title}</p>
                        <p className="text-[11px] text-slate-500 dark:text-slate-400 truncate">{res.subtitle}</p>
                      </div>
                    ))
                  )}
                </div>
              )}
            </div>

            {/* Controls */}
            <div className="flex items-center gap-1.5 sm:gap-2">
              {webGLSupported && (
                <button
                  type="button"
                  onClick={toggle3D}
                  title="Toggle 3D Scenes"
                  aria-label="Toggle 3D Scenes"
                  className={`p-2 rounded-xl border text-xs font-medium transition-colors ${
                    enable3D
                      ? 'border-cyan-500/40 bg-cyan-500/10 text-cyan-500'
                      : 'border-slate-300/60 dark:border-white/10 text-slate-500'
                  }`}
                >
                  <Sparkles className="w-4 h-4" />
                </button>
              )}

              <button
                type="button"
                onClick={toggleReducedMotion}
                title={reducedMotion ? 'Reduced Motion: ON' : 'Reduced Motion: OFF'}
                aria-label="Toggle Reduced Motion"
                className={`p-2 rounded-xl border transition-colors ${
                  reducedMotion
                    ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-500'
                    : 'border-slate-300/60 dark:border-white/10 text-slate-500 hover:text-slate-900 dark:hover:text-white'
                }`}
              >
                <Accessibility className="w-4 h-4" />
              </button>

              <button
                type="button"
                onClick={toggleTheme}
                title="Toggle Dark/Light Theme"
                aria-label="Toggle Dark/Light Theme"
                className="p-2 rounded-xl border border-slate-300/60 dark:border-white/10 text-slate-600 dark:text-slate-300 hover:bg-slate-200/60 dark:hover:bg-white/10"
              >
                {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-indigo-600" />}
              </button>

              {/* Notification Center */}
              <div className="relative">
                <button
                  type="button"
                  onClick={() => setNotifOpen((o) => !o)}
                  aria-label="Notifications"
                  className="relative p-2 rounded-xl border border-slate-300/60 dark:border-white/10 hover:bg-slate-200/60 dark:hover:bg-white/10"
                >
                  <Bell className="w-4 h-4" />
                  {unreadCount > 0 && (
                    <span className="absolute -top-1 -right-1 min-w-[18px] h-[18px] px-1 rounded-full bg-rose-500 text-white text-[10px] font-bold flex items-center justify-center">
                      {unreadCount}
                    </span>
                  )}
                </button>

                {notifOpen && (
                  <div className="absolute right-0 mt-2 w-80 max-w-[90vw] glass-panel rounded-2xl p-3 z-50">
                    <div className="flex items-center justify-between pb-2 mb-2 border-b border-slate-200/70 dark:border-white/10">
                      <span className="text-xs font-bold uppercase tracking-wider">Notifications</span>
                      {unreadCount > 0 && (
                        <button
                          type="button"
                          onClick={markAllRead}
                          className="text-[11px] text-cyan-500 hover:underline inline-flex items-center gap-1"
                        >
                          <CheckCheck className="w-3.5 h-3.5" /> Mark all read
                        </button>
                      )}
                    </div>
                    <div className="space-y-2 max-h-72 overflow-y-auto">
                      {notifications.length === 0 ? (
                        <p className="text-xs text-slate-400 py-4 text-center">No notifications yet.</p>
                      ) : (
                        notifications.map((n) => (
                          <div
                            key={n.id}
                            onClick={() => {
                              if (!n.is_read) markNotificationRead(n.id);
                              if (n.link) navigate(n.link);
                              setNotifOpen(false);
                            }}
                            className={`p-2.5 rounded-xl cursor-pointer transition-colors ${
                              n.is_read
                                ? 'bg-transparent hover:bg-slate-200/40 dark:hover:bg-white/5 opacity-75'
                                : 'bg-cyan-500/10 border border-cyan-500/20'
                            }`}
                          >
                            <p className="text-xs font-semibold">{n.title}</p>
                            <p className="text-[11px] text-slate-500 dark:text-slate-300 mt-0.5">{n.message}</p>
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <motion.div
            initial={reducedMotion ? false : { opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.25 }}
          >
            {children}
          </motion.div>
        </main>
      </div>
    </div>
  );
};
