import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { GraduationCap, ShieldAlert, UserPlus } from 'lucide-react';
import { api } from '../services/api';
import { useTheme } from '../context/ThemeContext';
import { AuthBackground3D } from '../three/AuthBackground3D';
import { Course, Department } from '../types';

export const RegisterPage: React.FC = () => {
  const { reducedMotion } = useTheme();
  const navigate = useNavigate();

  const [departments, setDepartments] = useState<Department[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);

  const [role, setRole] = useState<'student' | 'faculty'>('student');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [departmentId, setDepartmentId] = useState<number>(0);
  const [courseId, setCourseId] = useState<number>(0);
  const [semester, setSemester] = useState(1);
  const [designation, setDesignation] = useState('Assistant Professor');
  const [qualification, setQualification] = useState('');

  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api
      .get('/catalog')
      .then((res) => {
        const d = res.data?.data?.departments || [];
        const c = res.data?.data?.courses || [];
        setDepartments(d);
        setCourses(c);
        if (d.length > 0) setDepartmentId(d[0].id);
        if (c.length > 0) setCourseId(c[0].id);
      })
      .catch(() => {});
  }, []);

  const filteredCourses = courses.filter((c) => !departmentId || c.department_id === departmentId);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccessMsg(null);
    setLoading(true);
    try {
      const res = await api.post('/auth/register', {
        full_name: fullName,
        email,
        phone: phone || undefined,
        password,
        role,
        department_id: departmentId || undefined,
        ...(role === 'student'
          ? { course_id: courseId || undefined, semester }
          : { designation, qualification: qualification || undefined }),
      });
      setSuccessMsg(res.data?.message || 'Account created!');
      setTimeout(() => navigate('/login'), 2200);
    } catch (err: any) {
      setError(err.response?.data?.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="relative min-h-screen flex items-center justify-center p-4 overflow-hidden bg-slate-950 text-slate-100">
      <AuthBackground3D />

      <motion.div
        initial={reducedMotion ? false : { opacity: 0, y: 18 }}
        animate={{ opacity: 1, y: 0 }}
        className="relative z-10 w-full max-w-lg glass-panel bg-slate-900/75 text-slate-100 rounded-3xl p-7 sm:p-8 border border-white/15 shadow-2xl"
      >
        <div className="flex items-center gap-3 mb-5">
          <div className="w-11 h-11 rounded-2xl bg-gradient-to-br from-cyan-400 to-indigo-600 flex items-center justify-center">
            <GraduationCap className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold gradient-text">Campus Onboarding</h1>
            <p className="text-xs text-slate-400">Register your Student or Faculty account</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2 p-1 rounded-xl bg-slate-950/70 border border-white/10 mb-5">
          <button
            type="button"
            onClick={() => setRole('student')}
            className={`py-2 rounded-lg text-xs font-semibold transition-all ${
              role === 'student' ? 'bg-cyan-500 text-white shadow' : 'text-slate-400 hover:text-white'
            }`}
          >
            Student Registration
          </button>
          <button
            type="button"
            onClick={() => setRole('faculty')}
            className={`py-2 rounded-lg text-xs font-semibold transition-all ${
              role === 'faculty' ? 'bg-indigo-500 text-white shadow' : 'text-slate-400 hover:text-white'
            }`}
          >
            Faculty Registration
          </button>
        </div>

        {role === 'faculty' && (
          <div className="mb-4 p-3 rounded-xl bg-amber-500/15 border border-amber-500/30 text-amber-200 text-xs flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 shrink-0" />
            Faculty registrations require Administrator approval before sign-in is enabled.
          </div>
        )}

        {error && (
          <div className="mb-4 p-3 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-xs">
            {error}
          </div>
        )}
        {successMsg && (
          <div className="mb-4 p-3 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-xs">
            {successMsg} Redirecting to login...
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-3.5">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs mb-1 text-slate-300">Full Name</label>
              <input
                className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                required
              />
            </div>
            <div>
              <label className="block text-xs mb-1 text-slate-300">Phone</label>
              <input
                className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs mb-1 text-slate-300">Email Address</label>
              <input
                type="email"
                className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <div>
              <label className="block text-xs mb-1 text-slate-300">Password (min 8 chars)</label>
              <input
                type="password"
                minLength={8}
                className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs mb-1 text-slate-300">Department</label>
              <select
                className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                value={departmentId}
                onChange={(e) => setDepartmentId(Number(e.target.value))}
              >
                {departments.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.code} — {d.name}
                  </option>
                ))}
              </select>
            </div>

            {role === 'student' ? (
              <div>
                <label className="block text-xs mb-1 text-slate-300">Course Program</label>
                <select
                  className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                  value={courseId}
                  onChange={(e) => setCourseId(Number(e.target.value))}
                >
                  {filteredCourses.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.code} — {c.name}
                    </option>
                  ))}
                </select>
              </div>
            ) : (
              <div>
                <label className="block text-xs mb-1 text-slate-300">Designation</label>
                <input
                  className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                  value={designation}
                  onChange={(e) => setDesignation(e.target.value)}
                />
              </div>
            )}
          </div>

          {role === 'student' ? (
            <div>
              <label className="block text-xs mb-1 text-slate-300">Semester</label>
              <input
                type="number"
                min={1}
                max={8}
                className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                value={semester}
                onChange={(e) => setSemester(Number(e.target.value))}
              />
            </div>
          ) : (
            <div>
              <label className="block text-xs mb-1 text-slate-300">Qualification</label>
              <input
                className="input-field bg-slate-950/75 text-slate-100 border-white/15"
                placeholder="e.g., Ph.D. Computer Science"
                value={qualification}
                onChange={(e) => setQualification(e.target.value)}
              />
            </div>
          )}

          <button type="submit" disabled={loading} className="btn-primary w-full py-3 mt-2">
            <UserPlus className="w-4 h-4" />
            {loading ? 'Submitting...' : `Register as ${role === 'student' ? 'Student' : 'Faculty'}`}
          </button>
        </form>

        <p className="text-center text-xs text-slate-400 mt-4">
          Already registered?{' '}
          <Link to="/login" className="text-cyan-400 font-semibold hover:underline">
            Back to Sign In
          </Link>
        </p>
      </motion.div>
    </div>
  );
};
