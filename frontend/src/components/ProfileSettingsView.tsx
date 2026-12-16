import React, { useState } from 'react';
import { Camera, KeyRound, Save, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { api } from '../services/api';

export const ProfileSettingsView: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const { theme, reducedMotion, setThemeMode, setReducedMotionMode } = useTheme();

  const [fullName, setFullName] = useState(user?.full_name || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [address, setAddress] = useState(user?.profile?.address || '');
  const [guardianName, setGuardianName] = useState(user?.profile?.guardian_name || '');
  const [guardianPhone, setGuardianPhone] = useState(user?.profile?.guardian_phone || '');
  const [qualification, setQualification] = useState(user?.profile?.qualification || '');
  const [specialization, setSpecialization] = useState(user?.profile?.specialization || '');
  const [officeRoom, setOfficeRoom] = useState(user?.profile?.office_room || '');

  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg(null);
    setErrorMsg(null);
    try {
      await api.put('/auth/me', {
        full_name: fullName,
        phone,
        preferred_theme: theme,
        reduced_motion: reducedMotion,
        ...(user?.role === 'student' ? { address, guardian_name: guardianName, guardian_phone: guardianPhone } : {}),
        ...(user?.role === 'faculty' ? { qualification, specialization, office_room: officeRoom } : {}),
      });
      await refreshUser();
      setStatusMsg('Profile and accessibility preferences saved.');
    } catch (err: any) {
      setErrorMsg(err.response?.data?.message || 'Failed to update profile');
    }
  };

  const handleAvatarUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append('file', file);
    try {
      await api.post('/auth/avatar', formData, { headers: { 'Content-Type': 'multipart/form-data' } });
      await refreshUser();
      setStatusMsg('Profile photo updated.');
    } catch (err: any) {
      setErrorMsg(err.response?.data?.message || 'Photo upload failed');
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg(null);
    setErrorMsg(null);
    try {
      await api.post('/auth/change-password', {
        current_password: currentPassword,
        new_password: newPassword,
      });
      setCurrentPassword('');
      setNewPassword('');
      setStatusMsg('Password updated successfully.');
    } catch (err: any) {
      setErrorMsg(err.response?.data?.message || 'Password change failed');
    }
  };

  return (
    <div className="space-y-6">
      {statusMsg && (
        <div className="p-3.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-400 text-sm">
          {statusMsg}
        </div>
      )}
      {errorMsg && (
        <div className="p-3.5 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-400 text-sm">
          {errorMsg}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="glass-panel rounded-2xl p-6 flex flex-col items-center text-center">
          <div className="relative w-24 h-24 rounded-full bg-gradient-to-br from-cyan-400 to-indigo-600 flex items-center justify-center text-2xl font-bold text-white overflow-hidden shadow-lg">
            {user?.avatar_url ? (
              <img src={user.avatar_url} alt={user.full_name} className="w-full h-full object-cover" />
            ) : (
              user?.full_name?.slice(0, 2).toUpperCase()
            )}
            <label className="absolute bottom-0 inset-x-0 bg-slate-950/70 py-1 text-[10px] cursor-pointer flex items-center justify-center gap-1 hover:bg-slate-950">
              <Camera className="w-3 h-3" /> Upload
              <input type="file" accept="image/*" className="hidden" onChange={handleAvatarUpload} />
            </label>
          </div>

          <h3 className="font-bold text-lg mt-4">{user?.full_name}</h3>
          <p className="text-xs text-cyan-400 font-semibold uppercase mt-0.5">{user?.role}</p>
          <p className="text-xs text-slate-400 mt-1">{user?.email}</p>

          <div className="w-full mt-5 pt-4 border-t border-slate-200/60 dark:border-white/10 text-left space-y-2 text-xs">
            {user?.profile?.student_code && (
              <div className="flex justify-between">
                <span className="text-slate-400">Student ID</span>
                <span className="font-semibold">{user.profile.student_code}</span>
              </div>
            )}
            {user?.profile?.employee_code && (
              <div className="flex justify-between">
                <span className="text-slate-400">Faculty ID</span>
                <span className="font-semibold">{user.profile.employee_code}</span>
              </div>
            )}
            {user?.profile?.department_name && (
              <div className="flex justify-between">
                <span className="text-slate-400">Department</span>
                <span className="font-semibold">{user.profile.department_name}</span>
              </div>
            )}
            {user?.profile?.course_name && (
              <div className="flex justify-between">
                <span className="text-slate-400">Course</span>
                <span className="font-semibold">{user.profile.course_name}</span>
              </div>
            )}
            <div className="flex justify-between">
              <span className="text-slate-400">Email Verified</span>
              <span className="inline-flex items-center gap-1 text-emerald-400 font-semibold">
                <ShieldCheck className="w-3.5 h-3.5" /> {user?.is_email_verified ? 'Verified' : 'Pending'}
              </span>
            </div>
          </div>
        </div>

        <form onSubmit={handleSaveProfile} className="lg:col-span-2 glass-panel rounded-2xl p-6 space-y-4">
          <h3 className="font-bold text-base">Personal & Accessibility Settings</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-medium mb-1">Full Name</label>
              <input className="input-field" value={fullName} onChange={(e) => setFullName(e.target.value)} required />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Phone</label>
              <input className="input-field" value={phone} onChange={(e) => setPhone(e.target.value)} />
            </div>

            {user?.role === 'student' && (
              <>
                <div className="sm:col-span-2">
                  <label className="block text-xs font-medium mb-1">Address</label>
                  <input className="input-field" value={address} onChange={(e) => setAddress(e.target.value)} />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Guardian Name</label>
                  <input className="input-field" value={guardianName} onChange={(e) => setGuardianName(e.target.value)} />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Guardian Phone</label>
                  <input className="input-field" value={guardianPhone} onChange={(e) => setGuardianPhone(e.target.value)} />
                </div>
              </>
            )}

            {user?.role === 'faculty' && (
              <>
                <div>
                  <label className="block text-xs font-medium mb-1">Qualification</label>
                  <input className="input-field" value={qualification} onChange={(e) => setQualification(e.target.value)} />
                </div>
                <div>
                  <label className="block text-xs font-medium mb-1">Office Room</label>
                  <input className="input-field" value={officeRoom} onChange={(e) => setOfficeRoom(e.target.value)} />
                </div>
                <div className="sm:col-span-2">
                  <label className="block text-xs font-medium mb-1">Specialization</label>
                  <input className="input-field" value={specialization} onChange={(e) => setSpecialization(e.target.value)} />
                </div>
              </>
            )}

            <div>
              <label className="block text-xs font-medium mb-1">Preferred Theme</label>
              <select
                className="input-field"
                value={theme}
                onChange={(e) => setThemeMode(e.target.value as 'dark' | 'light')}
              >
                <option value="dark">Dark Futuristic</option>
                <option value="light">Light Crisp</option>
              </select>
            </div>

            <div className="flex items-center gap-3 pt-5">
              <input
                id="reduced-motion-chk"
                type="checkbox"
                checked={reducedMotion}
                onChange={(e) => setReducedMotionMode(e.target.checked)}
                className="w-4 h-4 accent-cyan-500"
              />
              <label htmlFor="reduced-motion-chk" className="text-xs font-medium">
                Enable Reduced Motion (disables 3D & animations)
              </label>
            </div>
          </div>

          <button type="submit" className="btn-primary">
            <Save className="w-4 h-4" /> Save Changes
          </button>
        </form>
      </div>

      <form onSubmit={handleChangePassword} className="glass-panel rounded-2xl p-6 space-y-4">
        <div className="flex items-center gap-2">
          <KeyRound className="w-4 h-4 text-cyan-400" />
          <h3 className="font-bold text-base">Security & Password Change</h3>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium mb-1">Current Password</label>
            <input
              type="password"
              className="input-field"
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">New Password (min 8 chars)</label>
            <input
              type="password"
              minLength={8}
              className="input-field"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
            />
          </div>
        </div>
        <button type="submit" className="btn-secondary">
          Update Password
        </button>
      </form>
    </div>
  );
};
