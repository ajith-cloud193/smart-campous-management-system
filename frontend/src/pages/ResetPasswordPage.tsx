import React, { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { KeyRound } from 'lucide-react';
import { api } from '../services/api';
import { AuthBackground3D } from '../three/AuthBackground3D';

export const ResetPasswordPage: React.FC = () => {
  const [params] = useSearchParams();
  const [token, setToken] = useState(params.get('token') || '');
  const [newPassword, setNewPassword] = useState('');
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const handleReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg(null);
    setErr(null);
    try {
      const res = await api.post('/auth/reset-password', { token, new_password: newPassword });
      setMsg(res.data?.message || 'Password reset complete.');
    } catch (error: any) {
      setErr(error.response?.data?.message || 'Reset failed.');
    }
  };

  return (
    <div className="relative min-h-screen flex items-center justify-center p-4 bg-slate-950 text-slate-100">
      <AuthBackground3D />
      <form onSubmit={handleReset} className="relative z-10 w-full max-w-md glass-panel bg-slate-900/80 rounded-3xl p-7 space-y-4">
        <div className="flex items-center gap-2">
          <KeyRound className="w-5 h-5 text-cyan-400" />
          <h1 className="text-lg font-bold">Reset Password</h1>
        </div>
        {msg && <div className="p-3 rounded-xl bg-emerald-500/15 text-emerald-300 text-xs">{msg}</div>}
        {err && <div className="p-3 rounded-xl bg-rose-500/15 text-rose-300 text-xs">{err}</div>}
        <input
          className="input-field bg-slate-950/75 text-slate-100 border-white/15"
          placeholder="Reset token"
          value={token}
          onChange={(e) => setToken(e.target.value)}
          required
        />
        <input
          type="password"
          minLength={8}
          className="input-field bg-slate-950/75 text-slate-100 border-white/15"
          placeholder="New password (min 8 chars)"
          value={newPassword}
          onChange={(e) => setNewPassword(e.target.value)}
          required
        />
        <button type="submit" className="btn-primary w-full">
          Confirm Password Reset
        </button>
        <Link to="/login" className="block text-center text-xs text-cyan-400 hover:underline">
          Back to Login
        </Link>
      </form>
    </div>
  );
};
