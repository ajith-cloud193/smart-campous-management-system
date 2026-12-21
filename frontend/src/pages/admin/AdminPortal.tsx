
import React, { lazy, Suspense, useCallback, useEffect, useState } from 'react';
import { Route, Routes } from 'react-router-dom';
import {
  Activity,
  Building2,
  Calendar,
  CheckCircle2,
  CreditCard,
  Download,
  FileSpreadsheet,
  LayoutDashboard,
  Megaphone,
  MessageSquare,
  Settings,
  ShieldAlert,
  UserCog,
  Users,
} from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { DataTable } from '../../components/DataTable';
import { FloatingCard3D } from '../../components/FloatingCard3D';
import { AnnouncementsView, MessagesView } from '../../components/MessagingAndNoticesView';
import { ProfileSettingsView } from '../../components/ProfileSettingsView';
import { NavItem, PortalLayout } from '../../layouts/PortalLayout';
import { api, downloadBlobUrl } from '../../services/api';
import { AuditLogItem, Course, Department, Examination, Fee, Subject, User } from '../../types';

const CampusScene3D = lazy(() =>
  import('../../three/CampusScene3D').then(module => ({
    default: module.CampusScene3D
  }))
);

const adminNav: NavItem[] = [
  { to: '/admin', label: 'Executive Analytics', icon: <LayoutDashboard className="w-4 h-4" />, end: true },
  { to: '/admin/users', label: 'Users & Approvals', icon: <Users className="w-4 h-4" /> },
  { to: '/admin/academics', label: 'Depts, Courses & Subjects', icon: <Building2 className="w-4 h-4" /> },
  { to: '/admin/timetables', label: 'Timetable & Exams', icon: <Calendar className="w-4 h-4" /> },
  { to: '/admin/fees', label: 'Fee Management', icon: <CreditCard className="w-4 h-4" /> },
  { to: '/admin/announcements', label: 'Announcements', icon: <Megaphone className="w-4 h-4" /> },
  { to: '/admin/audit', label: 'Audit Logs', icon: <Activity className="w-4 h-4" /> },
  { to: '/admin/settings', label: 'System Config', icon: <Settings className="w-4 h-4" /> },
  { to: '/admin/messages', label: 'Messages', icon: <MessageSquare className="w-4 h-4" /> },
  { to: '/admin/profile', label: 'Profile', icon: <UserCog className="w-4 h-4" /> },
];

const AdminOverview: React.FC = () => {
  const [dash, setDash] = useState<any>(null);

  useEffect(() => {
    api.get('/admin/dashboard').then((r) => setDash(r.data.data));
  }, []);

  if (!dash) {
    return <div className="glass-panel rounded-2xl p-10 text-center text-sm text-slate-400">Loading executive telemetry...</div>;
  }

  const k = dash.kpis;

  return (
    <div className="space-y-6">
      <Suspense fallback={<div className="h-[310px]" aria-label="Loading campus scene" />}>
        <CampusScene3D heightClass="h-[310px]" />
      </Suspense>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <FloatingCard3D>
          <p className="text-[11px] text-slate-400 uppercase">Students</p>
          <p className="text-2xl font-bold gradient-text mt-1">{k.total_students}</p>
        </FloatingCard3D>
        <FloatingCard3D>
          <p className="text-[11px] text-slate-400 uppercase">Faculty</p>
          <p className="text-2xl font-bold text-cyan-400 mt-1">{k.total_faculty}</p>
        </FloatingCard3D>
        <FloatingCard3D>
          <p className="text-[11px] text-slate-400 uppercase">Departments</p>
          <p className="text-2xl font-bold text-indigo-400 mt-1">{k.total_departments}</p>
          <p className="text-[11px] text-slate-400">{k.total_courses} courses</p>
        </FloatingCard3D>
        <FloatingCard3D>
          <p className="text-[11px] text-slate-400 uppercase">Attendance</p>
          <p className="text-2xl font-bold text-emerald-400 mt-1">{k.attendance_rate}%</p>
        </FloatingCard3D>
        <FloatingCard3D>
          <p className="text-[11px] text-slate-400 uppercase">Fee Collected</p>
          <p className="text-2xl font-bold text-amber-400 mt-1">{k.fee_collection_rate}%</p>
          <p className="text-[11px] text-slate-400">${k.fee_collected} / ${k.fee_billed}</p>
        </FloatingCard3D>
        <FloatingCard3D>
          <p className="text-[11px] text-slate-400 uppercase">Pending Approvals</p>
          <p className="text-2xl font-bold text-rose-400 mt-1">{k.pending_approvals}</p>
        </FloatingCard3D>
      </div>

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={() => downloadBlobUrl('/reports/attendance/excel', 'campus_attendance.xlsx')}
          className="btn-secondary text-xs"
        >
          <FileSpreadsheet className="w-4 h-4 text-emerald-400" /> Export Attendance Excel
        </button>
        <button
          type="button"
          onClick={() => downloadBlobUrl('/reports/fees/pdf', 'campus_fee_report.pdf')}
          className="btn-secondary text-xs"
        >
          <Download className="w-4 h-4 text-cyan-400" /> Export Fee Statement PDF
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-panel rounded-2xl p-5">
          <h3 className="font-bold text-sm mb-4">Attendance Trend (%)</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={dash.attendance_trend || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" />
                <XAxis dataKey="date" stroke="#94a3b8" fontSize={11} />
                <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12 }} />
                <Area type="monotone" dataKey="rate" stroke="#10b981" fill="#10b98133" strokeWidth={2.5} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-panel rounded-2xl p-5">
          <h3 className="font-bold text-sm mb-4">Department Enrollment & Avg CGPA</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dash.department_analytics || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" />
                <XAxis dataKey="department" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12 }} />
                <Bar dataKey="students" name="Students" fill="#06b6d4" radius={[6, 6, 0, 0]} />
                <Bar dataKey="avg_cgpa" name="Avg CGPA" fill="#8b5cf6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

const AdminUsersView: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);

  const load = async () => {
    const r = await api.get('/admin/users?per_page=100');
    setUsers(r.data.data || []);
  };

  useEffect(() => {
    load();
  }, []);

  const toggleApprove = async (u: User) => {
    await api.put(`/admin/users/${u.id}/approve`, { is_approved: !u.is_approved });
    await load();
  };

  const toggleActive = async (u: User) => {
    await api.put(`/admin/users/${u.id}/status`, { is_active: !u.is_active });
    await load();
  };

  return (
    <DataTable
      data={users}
      searchKeys={['full_name', 'email', 'role']}
      placeholder="Search users by name, email, or role..."
      columns={[
        { key: 'full_name', header: 'Name' },
        { key: 'email', header: 'Email' },
        { key: 'role', header: 'Role', render: (u) => <span className="uppercase text-xs font-bold text-cyan-400">{u.role}</span> },
        {
          key: 'is_approved',
          header: 'Approval',
          render: (u) => (
            <button
              type="button"
              onClick={() => toggleApprove(u)}
              className={`px-2.5 py-1 rounded-full text-[11px] font-semibold ${
                u.is_approved ? 'bg-emerald-500/20 text-emerald-400' : 'bg-amber-500/20 text-amber-400 animate-pulse'
              }`}
            >
              {u.is_approved ? 'Approved' : 'Approve Now'}
            </button>
          ),
        },
        {
          key: 'is_active',
          header: 'Status',
          render: (u) => (
            <button
              type="button"
              onClick={() => toggleActive(u)}
              className={`px-2.5 py-1 rounded-full text-[11px] font-semibold ${
                u.is_active ? 'bg-cyan-500/15 text-cyan-400' : 'bg-rose-500/20 text-rose-400'
              }`}
            >
              {u.is_active ? 'Active' : 'Deactivated'}
            </button>
          ),
        },
      ]}
    />
  );
};

const AdminAcademicsView: React.FC = () => {
  const [departments, setDepartments] = useState<Department[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [faculty, setFaculty] = useState<any[]>([]);

  const [deptForm, setDeptForm] = useState({ code: '', name: '', building: '', head_name: '' });
  const [courseForm, setCourseForm] = useState({ department_id: 0, code: '', name: '', duration_semesters: 8, total_credits: 160 });
  const [subjForm, setSubjForm] = useState({ course_id: 0, faculty_id: 0, code: '', name: '', semester: 1, credits: 4 });

  const load = useCallback(async () => {
    const [d, c, s, f] = await Promise.all([
      api.get('/departments?per_page=100'),
      api.get('/courses?per_page=100'),
      api.get('/subjects?per_page=100'),
      api.get('/admin/faculty?per_page=100'),
    ]);

    const dList = d.data.data || [];
    const cList = c.data.data || [];
    const fList = f.data.data || [];

    setDepartments(dList);
    setCourses(cList);
    setSubjects(s.data.data || []);
    setFaculty(fList);

    if (!courseForm.department_id && dList.length) setCourseForm((p) => ({ ...p, department_id: dList[0].id }));
    if (!subjForm.course_id && cList.length) setSubjForm((p) => ({ ...p, course_id: cList[0].id }));
    if (!subjForm.faculty_id && fList.length) setSubjForm((p) => ({ ...p, faculty_id: fList[0].id }));
  }, [courseForm.department_id, subjForm.course_id, subjForm.faculty_id]);

  useEffect(() => {
    load();
  }, [load]);

  const addDepartment = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/departments', deptForm);
    setDeptForm({ code: '', name: '', building: '', head_name: '' });
    await load();
  };

  const addCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/courses', courseForm);
    setCourseForm((p) => ({ ...p, code: '', name: '' }));
    await load();
  };

  const addSubject = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/subjects', subjForm);
    setSubjForm((p) => ({ ...p, code: '', name: '' }));
    await load();
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <form onSubmit={addDepartment} className="glass-panel rounded-2xl p-5 space-y-3">
          <h3 className="font-bold text-sm">Add Department</h3>
          <input className="input-field" placeholder="Code (e.g. AI)" value={deptForm.code} onChange={(e) => setDeptForm({ ...deptForm, code: e.target.value })} required />
          <input className="input-field" placeholder="Department Name" value={deptForm.name} onChange={(e) => setDeptForm({ ...deptForm, name: e.target.value })} required />
          <input className="input-field" placeholder="Building" value={deptForm.building} onChange={(e) => setDeptForm({ ...deptForm, building: e.target.value })} />
          <input className="input-field" placeholder="Head of Dept" value={deptForm.head_name} onChange={(e) => setDeptForm({ ...deptForm, head_name: e.target.value })} />
          <button type="submit" className="btn-primary w-full text-xs">Create Department</button>
        </form>

        <form onSubmit={addCourse} className="glass-panel rounded-2xl p-5 space-y-3">
          <h3 className="font-bold text-sm">Add Course Program</h3>
          <select className="input-field" value={courseForm.department_id} onChange={(e) => setCourseForm({ ...courseForm, department_id: Number(e.target.value) })}>
            {departments.map((d) => <option key={d.id} value={d.id}>{d.code} — {d.name}</option>)}
          </select>
          <input className="input-field" placeholder="Course Code" value={courseForm.code} onChange={(e) => setCourseForm({ ...courseForm, code: e.target.value })} required />
          <input className="input-field" placeholder="Course Name" value={courseForm.name} onChange={(e) => setCourseForm({ ...courseForm, name: e.target.value })} required />
          <button type="submit" className="btn-primary w-full text-xs">Create Course</button>
        </form>

        <form onSubmit={addSubject} className="glass-panel rounded-2xl p-5 space-y-3">
          <h3 className="font-bold text-sm">Add Subject & Assign Faculty</h3>
          <select className="input-field" value={subjForm.course_id} onChange={(e) => setSubjForm({ ...subjForm, course_id: Number(e.target.value) })}>
            {courses.map((c) => <option key={c.id} value={c.id}>{c.code} — {c.name}</option>)}
          </select>
          <select className="input-field" value={subjForm.faculty_id} onChange={(e) => setSubjForm({ ...subjForm, faculty_id: Number(e.target.value) })}>
            {faculty.map((f) => <option key={f.id} value={f.id}>{f.full_name} ({f.employee_code})</option>)}
          </select>
          <div className="grid grid-cols-2 gap-2">
            <input className="input-field" placeholder="Code" value={subjForm.code} onChange={(e) => setSubjForm({ ...subjForm, code: e.target.value })} required />
            <input type="number" min={1} max={8} className="input-field" value={subjForm.semester} onChange={(e) => setSubjForm({ ...subjForm, semester: Number(e.target.value) })} />
          </div>
          <input className="input-field" placeholder="Subject Name" value={subjForm.name} onChange={(e) => setSubjForm({ ...subjForm, name: e.target.value })} required />
          <button type="submit" className="btn-primary w-full text-xs">Create Subject</button>
        </form>
      </div>

      <DataTable
        data={subjects}
        searchKeys={['code', 'name', 'course_name', 'faculty_name']}
        columns={[
          { key: 'code', header: 'Code' },
          { key: 'name', header: 'Subject' },
          { key: 'course_name', header: 'Course' },
          { key: 'semester', header: 'Sem' },
          { key: 'faculty_name', header: 'Faculty' },
          { key: 'enrolled_count', header: 'Enrolled' },
        ]}
      />
    </div>
  );
};

const AdminTimetablesAndExamsView: React.FC = () => {
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [timetables, setTimetables] = useState<any[]>([]);
  const [exams, setExams] = useState<Examination[]>([]);

  const [ttForm, setTtForm] = useState({ subject_id: 0, day_of_week: 'Monday', start_time: '10:00', end_time: '11:30', room_number: 'QA-101', semester: 5 });
  const [exForm, setExForm] = useState({ subject_id: 0, title: '', exam_type: 'final', exam_date: '', start_time: '09:30', end_time: '12:30', venue: 'Main Hall', semester: 5 });

  const load = useCallback(async () => {
    const [s, t, ex] = await Promise.all([
      api.get('/subjects?per_page=100'),
      api.get('/timetables'),
      api.get('/examinations?per_page=100')
    ]);

    const sList = s.data.data || [];
    setSubjects(sList);
    setTimetables(t.data.data || []);
    setExams(ex.data.data || []);

    if (!ttForm.subject_id && sList.length) {
      setTtForm((p) => ({ ...p, subject_id: sList[0].id }));
      setExForm((p) => ({ ...p, subject_id: sList[0].id }));
    }
  }, [ttForm.subject_id]);

  useEffect(() => {
    load();
  }, [load]);

  const addTimetable = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/timetables', ttForm);
    await load();
  };

  const addExam = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/examinations', exForm);
    setExForm((p) => ({ ...p, title: '' }));
    await load();
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <form onSubmit={addTimetable} className="glass-panel rounded-2xl p-5 space-y-3">
          <h3 className="font-bold text-sm">Schedule Class Timetable Slot</h3>
          <select className="input-field" value={ttForm.subject_id} onChange={(e) => setTtForm({ ...ttForm, subject_id: Number(e.target.value) })}>
            {subjects.map((s) => <option key={s.id} value={s.id}>{s.code} — {s.name}</option>)}
          </select>
          <div className="grid grid-cols-3 gap-2">
            <select className="input-field" value={ttForm.day_of_week} onChange={(e) => setTtForm({ ...ttForm, day_of_week: e.target.value })}>
              {['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'].map((d) => <option key={d} value={d}>{d}</option>)}
            </select>
            <input className="input-field" value={ttForm.start_time} onChange={(e) => setTtForm({ ...ttForm, start_time: e.target.value })} />
            <input className="input-field" value={ttForm.end_time} onChange={(e) => setTtForm({ ...ttForm, end_time: e.target.value })} />
          </div>
          <input className="input-field" placeholder="Room" value={ttForm.room_number} onChange={(e) => setTtForm({ ...ttForm, room_number: e.target.value })} required />
          <button type="submit" className="btn-primary text-xs">Add Timetable Slot</button>
        </form>

        <form onSubmit={addExam} className="glass-panel rounded-2xl p-5 space-y-3">
          <h3 className="font-bold text-sm">Schedule Examination</h3>
          <select className="input-field" value={exForm.subject_id} onChange={(e) => setExForm({ ...exForm, subject_id: Number(e.target.value) })}>
            {subjects.map((s) => <option key={s.id} value={s.id}>{s.code} — {s.name}</option>)}
          </select>
          <input className="input-field" placeholder="Exam Title" value={exForm.title} onChange={(e) => setExForm({ ...exForm, title: e.target.value })} required />
          <div className="grid grid-cols-3 gap-2">
            <input type="date" className="input-field" value={exForm.exam_date} onChange={(e) => setExForm({ ...exForm, exam_date: e.target.value })} required />
            <input className="input-field" placeholder="Venue" value={exForm.venue} onChange={(e) => setExForm({ ...exForm, venue: e.target.value })} required />
            <select className="input-field" value={exForm.exam_type} onChange={(e) => setExForm({ ...exForm, exam_type: e.target.value })}>
              <option value="midterm">Midterm</option>
              <option value="final">Final</option>
              <option value="practical">Practical</option>
            </select>
          </div>
          <button type="submit" className="btn-primary text-xs">Schedule Exam</button>
        </form>
      </div>

      <DataTable
        data={exams}
        searchKeys={['subject_code', 'title', 'venue']}
        columns={[
          { key: 'exam_date', header: 'Date' },
          { key: 'subject_code', header: 'Subject' },
          { key: 'title', header: 'Exam' },
          { key: 'exam_type', header: 'Type' },
          { key: 'venue', header: 'Venue' },
        ]}
      />
      <DataTable
        data={timetables}
        searchKeys={['subject_code', 'day_of_week', 'room_number']}
        columns={[
          { key: 'day_of_week', header: 'Day' },
          { key: 'start_time', header: 'Start' },
          { key: 'end_time', header: 'End' },
          { key: 'subject_code', header: 'Subject' },
          { key: 'room_number', header: 'Room' },
        ]}
      />
    </div>
  );
};

const AdminFeesView: React.FC = () => {
  const [fees, setFees] = useState<Fee[]>([]);
  const [students, setStudents] = useState<any[]>([]);
  const [form, setForm] = useState({ student_id: 0, title: '', semester: 5, amount: 1500, due_date: '' });

  const load = useCallback(async () => {
    const [fRes, sRes] = await Promise.all([
      api.get('/fees?per_page=100'),
      api.get('/admin/students?per_page=100')
    ]);

    const stList = sRes.data.data || [];
    setFees(fRes.data.data || []);
    setStudents(stList);

    if (!form.student_id && stList.length) setForm((p) => ({ ...p, student_id: stList[0].id }));
  }, [form.student_id]);

  useEffect(() => {
    load();
  }, [load]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/fees', form);
    setForm((p) => ({ ...p, title: '' }));
    await load();
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleCreate} className="glass-panel rounded-2xl p-5 grid grid-cols-1 sm:grid-cols-5 gap-3 items-end">
        <select className="input-field" value={form.student_id} onChange={(e) => setForm({ ...form, student_id: Number(e.target.value) })}>
          {students.map((s) => <option key={s.id} value={s.id}>{s.student_code} — {s.full_name}</option>)}
        </select>
        <input className="input-field" placeholder="Fee Title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
        <input type="number" className="input-field" placeholder="Amount" value={form.amount} onChange={(e) => setForm({ ...form, amount: Number(e.target.value) })} required />
        <input type="date" className="input-field" value={form.due_date} onChange={(e) => setForm({ ...form, due_date: e.target.value })} required />
        <button type="submit" className="btn-primary text-xs">Issue Invoice</button>
      </form>

      <DataTable
        data={fees}
        searchKeys={['student_code', 'student_name', 'title', 'status']}
        columns={[
          { key: 'student_code', header: 'Student ID' },
          { key: 'student_name', header: 'Student' },
          { key: 'title', header: 'Invoice' },
          { key: 'amount', header: 'Amount', render: (f) => `$${f.amount}` },
          { key: 'paid_amount', header: 'Paid', render: (f) => `$${f.paid_amount}` },
          { key: 'status', header: 'Status' },
        ]}
      />
    </div>
  );
};

const AdminAuditLogsView: React.FC = () => {
  const [logs, setLogs] = useState<AuditLogItem[]>([]);

  useEffect(() => {
    api.get('/admin/audit-logs?per_page=100').then((r) => setLogs(r.data.data || []));
  }, []);

  return (
    <DataTable
      data={logs}
      searchKeys={['actor_name', 'action', 'entity_type']}
      placeholder="Filter audit logs by actor or action..."
      columns={[
        { key: 'created_at', header: 'Timestamp', render: (l) => new Date(l.created_at).toLocaleString() },
        { key: 'actor_name', header: 'Actor' },
        { key: 'actor_role', header: 'Role' },
        { key: 'action', header: 'Action', render: (l) => <span className="font-mono text-xs text-cyan-400">{l.action}</span> },
        { key: 'entity_type', header: 'Entity' },
        { key: 'ip_address', header: 'IP' },
      ]}
    />
  );
};

const AdminSettingsView: React.FC = () => {
  const [settings, setSettings] = useState<any[]>([]);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    api.get('/admin/settings').then((r) => setSettings(r.data.data || []));
  }, []);

  const updateVal = (key: string, value: string) => {
    setSettings((prev) => prev.map((s) => (s.key === key ? { ...s, value } : s)));
  };

  const handleSave = async () => {
    await api.put('/admin/settings', { settings });
    setMsg('System configuration updated successfully.');
  };

  return (
    <div className="glass-panel rounded-2xl p-6 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <ShieldAlert className="w-5 h-5 text-cyan-400" />
          <h3 className="font-bold text-base">System Configuration</h3>
        </div>
        <button type="button" onClick={handleSave} className="btn-primary text-xs">
          <CheckCircle2 className="w-4 h-4" /> Save Configuration
        </button>
      </div>

      {msg && <div className="p-3 rounded-xl bg-emerald-500/15 text-emerald-400 text-xs">{msg}</div>}

      <div className="space-y-3">
        {settings.map((s) => (
          <div key={s.key} className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-center p-3 rounded-xl bg-slate-200/40 dark:bg-white/5">
            <div>
              <p className="text-xs font-bold font-mono text-cyan-400">{s.key}</p>
              <p className="text-[11px] text-slate-400">{s.description}</p>
            </div>
            <input
              className="input-field sm:col-span-2"
              value={s.value}
              onChange={(e) => updateVal(s.key, e.target.value)}
            />
          </div>
        ))}
      </div>
    </div>
  );
};

export const AdminPortal: React.FC = () => (
  <PortalLayout title="Administrator Command Center" subtitle="Campus Governance, RBAC, Analytics & Audit" navItems={adminNav}>
    <Routes>
      <Route index element={<AdminOverview />} />
      <Route path="users" element={<AdminUsersView />} />
      <Route path="academics" element={<AdminAcademicsView />} />
      <Route path="timetables" element={<AdminTimetablesAndExamsView />} />
      <Route path="fees" element={<AdminFeesView />} />
      <Route path="announcements" element={<AnnouncementsView />} />
      <Route path="audit" element={<AdminAuditLogsView />} />
      <Route path="settings" element={<AdminSettingsView />} />
      <Route path="messages" element={<MessagesView />} />
      <Route path="profile" element={<ProfileSettingsView />} />
    </Routes>
  </PortalLayout>
);
