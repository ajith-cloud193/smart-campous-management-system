import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Eye, EyeOff, GraduationCap, Lock, Mail, Moon, Sparkles, Sun } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { api } from '../services/api';
import { AuthBackground3D } from '../three/AuthBackground3D';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const { theme, toggleTheme, reducedMotion, toggleReducedMotion } = useTheme();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const [forgotOpen, setForgotOpen] = useState(false);
  const [forgotEmail, setForgotEmail] = useState('');
  const [forgotMsg, setForgotMsg] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const user = await login(email, password);
      navigate(`/${user.role}`);
    } catch (err: any) {
      setError(err.response?.data?.message || 'Sign in failed. Check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (demoEmail: string, demoPass: string) => {
    setEmail(demoEmail);
    setPassword(demoPass);
    setError(null);
  };

  const handleForgot = async (e: React.FormEvent) => {
    e.preventDefault();
    setForgotMsg(null);
    try {
      const res = await api.post('/auth/forgot-password', { email: forgotEmail });
      const devToken = res.data?.data?.reset_token;
      setForgotMsg(
        devToken
          ? `Reset instructions generated. Dev token: ${devToken}`
          : res.data?.message || 'Reset instructions sent if account exists.',
      );
    } catch (err: any) {
      setForgotMsg(err.response?.data?.message || 'Could not process request.');
    }
  };

  return (
    <div className="relative min-h-screen flex items-center justify-center p-4 overflow-hidden bg-slate-950 text-slate-100">
      <AuthBackground3D />

      <div className="absolute top-4 right-4 z-20 flex items-center gap-2">
        <button
          type="button"
          onClick={toggleReducedMotion}
          className="px-3 py-1.5 rounded-xl bg-slate-900/70 border border-white/15 text-xs hover:border-cyan-400"
        >
          {reducedMotion ? 'Motion: Reduced' : '3D Active'}
        </button>
        <button
          type="button"
          onClick={toggleTheme}
          aria-label="Toggle Theme"
          className="p-2 rounded-xl bg-slate-900/70 border border-white/15"
        >
          {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-cyan-400" />}
        </button>
      </div>

      <motion.div
        initial={reducedMotion ? false : { opacity: 0, y: 20, scale: 0.98 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ duration: 0.4 }}
        className="relative z-10 w-full max-w-md glass-panel bg-slate-900/75 text-slate-100 rounded-3xl p-7 sm:p-8 border border-white/15 shadow-2xl"
      >
        <div className="flex items-center gap-3 mb-6">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-cyan-400 to-indigo-600 flex items-center justify-center shadow-glow">
            <GraduationCap className="w-7 h-7 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold gradient-text">Aetheris Smart Campus</h1>
            <p className="text-xs text-slate-400">Next-Gen 3D Unified Campus Platform</p>
          </div>
        </div>

        {!forgotOpen ? (
          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-xs">
                {error}
              </div>
            )}

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">Campus Email</label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@smartcampus.edu"
                  className="input-field pl-10 bg-slate-950/75 text-slate-100 border-white/15"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="text-xs font-medium text-slate-300">Password</label>
                <button
                  type="button"
                  onClick={() => setForgotOpen(true)}
                  className="text-xs text-cyan-400 hover:underline"
                >
                  Forgot password?
                </button>
              </div>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type={showPassword ? 'text' : 'password'}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter password"
                  className="input-field pl-10 pr-10 bg-slate-950/75 text-slate-100 border-white/15"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((s) => !s)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-200"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full py-3">
              {loading ? 'Authenticating...' : 'Sign In to Portal'}
            </button>

            <div className="pt-4 border-t border-white/10">
              <p className="text-[11px] text-slate-400 mb-2 flex items-center gap-1">
                <Sparkles className="w-3.5 h-3.5 text-cyan-400" /> Demo Accounts (Development Seed):
              </p>
              <div className="grid grid-cols-3 gap-2">
                <button
                  type="button"
                  onClick={() => fillDemo('student@smartcampus.edu', 'Student@1234')}
                  className="px-2 py-1.5 rounded-lg bg-cyan-500/15 border border-cyan-500/30 text-[11px] font-semibold text-cyan-300 hover:bg-cyan-500/25"
                >
                  Student Demo
                </button>
                <button
                  type="button"
                  onClick={() => fillDemo('faculty@smartcampus.edu', 'Faculty@1234')}
                  className="px-2 py-1.5 rounded-lg bg-indigo-500/15 border border-indigo-500/30 text-[11px] font-semibold text-indigo-300 hover:bg-indigo-500/25"
                >
                  Faculty Demo
                </button>
                <button
                  type="button"
                  onClick={() => fillDemo('admin@smartcampus.edu', 'Admin@1234')}
                  className="px-2 py-1.5 rounded-lg bg-violet-500/15 border border-violet-500/30 text-[11px] font-semibold text-violet-300 hover:bg-violet-500/25"
                >
                  Admin Demo
                </button>
              </div>
            </div>

            <p className="text-center text-xs text-slate-400 pt-2">
              New to Smart Campus?{' '}
              <Link to="/register" className="text-cyan-400 font-semibold hover:underline">
                Create Student or Faculty Account
              </Link>
            </p>
          </form>
        ) : (
          <form onSubmit={handleForgot} className="space-y-4">
            <h2 className="text-base font-bold">Recover Account Password</h2>
            <p className="text-xs text-slate-400">Enter your registered email to receive a password reset token.</p>
            {forgotMsg && (
              <div className="p-3 rounded-xl bg-cyan-500/15 border border-cyan-500/30 text-cyan-200 text-xs break-all">
                {forgotMsg}
              </div>
            )}
            <input
              type="email"
              required
              value={forgotEmail}
              onChange={(e) => setForgotEmail(e.target.value)}
              placeholder="you@smartcampus.edu"
              className="input-field bg-slate-950/75 text-slate-100 border-white/15"
            />
            <div className="flex gap-2">
              <button type="submit" className="btn-primary flex-1">
                Send Reset Link
              </button>
              <button type="button" onClick={() => setForgotOpen(false)} className="btn-secondary">
                Back
              </button>
            </div>
            <Link to="/reset-password" className="block text-center text-xs text-cyan-400 hover:underline">
              Already have a reset token? Reset here
            </Link>
          </form>
        )}
      </motion.div>
    </div>
  );
};
