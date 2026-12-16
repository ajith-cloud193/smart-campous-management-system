import React, { useCallback, useEffect, useState } from 'react';
import { Route, Routes } from 'react-router-dom';
import {
  Award,
  BookOpen,
  Calendar,
  CalendarOff,
  CheckCircle2,
  ClipboardList,
  CreditCard,
  Download,
  FileText,
  LayoutDashboard,
  Megaphone,
  MessageSquare,
  Upload,
  UserCheck,
  UserCog,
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
import { CampusScene3D } from '../../three/CampusScene3D';
import {
  Assignment,
  AttendanceRecord,
  Examination,
  Fee,
  LeaveRequest,
  Mark,
  Result,
  TimetableSlot,
} from '../../types';

const studentNav: NavItem[] = [
  { to: '/student', label: 'Overview & 3D Campus', icon: <LayoutDashboard className="w-4 h-4" />, end: true },
  { to: '/student/attendance', label: 'Attendance', icon: <UserCheck className="w-4 h-4" /> },
  { to: '/student/timetable', label: 'Timetable', icon: <Calendar className="w-4 h-4" /> },
  { to: '/student/assignments', label: 'Assignments', icon: <ClipboardList className="w-4 h-4" /> },
  { to: '/student/results', label: 'Exams & Results', icon: <Award className="w-4 h-4" /> },
  { to: '/student/materials', label: 'Course Materials', icon: <BookOpen className="w-4 h-4" /> },
  { to: '/student/leaves', label: 'Leave Requests', icon: <CalendarOff className="w-4 h-4" /> },
  { to: '/student/fees', label: 'Fees & Payments', icon: <CreditCard className="w-4 h-4" /> },
  { to: '/student/announcements', label: 'Notices', icon: <Megaphone className="w-4 h-4" /> },
  { to: '/student/messages', label: 'Faculty Messages', icon: <MessageSquare className="w-4 h-4" /> },
  { to: '/student/profile', label: 'Profile & Settings', icon: <UserCog className="w-4 h-4" /> },
];

const StudentOverview: React.FC = () => {
  const [dash, setDash] = useState<any>(null);

  useEffect(() => {
    api.get('/student/dashboard').then((res) => setDash(res.data.data));
  }, []);

  if (!dash) {
    return <div className="glass-panel rounded-2xl p-10 text-center text-sm text-slate-400">Loading student telemetry...</div>;
  }

  const kpis = dash.kpis;
  const student = dash.student;

  return (
    <div className="space-y-6">
      <CampusScene3D heightClass="h-[320px]" />

      {/* 3D Floating KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <FloatingCard3D>
          <p className="text-xs text-slate-400 uppercase tracking-wider">Cumulative CGPA</p>
          <p className="text-3xl font-bold gradient-text mt-1">{kpis.cgpa}</p>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            {student.student_code} • Sem {student.semester}
          </p>
        </FloatingCard3D>

        <FloatingCard3D>
          <p className="text-xs text-slate-400 uppercase tracking-wider">Attendance Rate</p>
          <p className="text-3xl font-bold text-emerald-400 mt-1">{kpis.attendance_percentage}%</p>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">Across {kpis.total_classes} sessions</p>
        </FloatingCard3D>

        <FloatingCard3D>
          <p className="text-xs text-slate-400 uppercase tracking-wider">Pending Assignments</p>
          <p className="text-3xl font-bold text-amber-400 mt-1">{kpis.pending_assignments}</p>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{kpis.enrolled_subjects} enrolled subjects</p>
        </FloatingCard3D>

        <FloatingCard3D>
          <p className="text-xs text-slate-400 uppercase tracking-wider">Fee Balance Due</p>
          <p className="text-3xl font-bold text-cyan-400 mt-1">${kpis.pending_fee_balance}</p>
          <button
            type="button"
            onClick={() => downloadBlobUrl('/reports/academic/pdf', `academic_report_${student.student_code}.pdf`)}
            className="text-xs text-indigo-400 hover:underline mt-1 inline-flex items-center gap-1"
          >
            <Download className="w-3.5 h-3.5" /> Download Transcript PDF
          </button>
        </FloatingCard3D>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-panel rounded-2xl p-5">
          <h3 className="font-bold text-sm mb-4">Academic SGPA Progression</h3>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={dash.results_trend || []}>
                <defs>
                  <linearGradient id="sgpaGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.5} />
                    <stop offset="95%" stopColor="#06b6d4" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" />
                <XAxis dataKey="semester" tickFormatter={(v) => `Sem ${v}`} stroke="#94a3b8" fontSize={12} />
                <YAxis domain={[0, 10]} stroke="#94a3b8" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12 }} />
                <Area type="monotone" dataKey="sgpa" stroke="#06b6d4" strokeWidth={2.5} fill="url(#sgpaGrad)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-panel rounded-2xl p-5">
          <h3 className="font-bold text-sm mb-4">Subject Marks Overview</h3>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dash.marks_summary || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" />
                <XAxis dataKey="subject_code" stroke="#94a3b8" fontSize={12} />
                <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12 }} />
                <Bar dataKey="total_marks" fill="#6366f1" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Upcoming Exams & Notices */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-panel rounded-2xl p-5">
          <h3 className="font-bold text-sm mb-3">Upcoming Examinations</h3>
          <div className="space-y-2.5">
            {(dash.upcoming_exams || []).map((ex: Examination) => (
              <div key={ex.id} className="p-3 rounded-xl bg-slate-200/40 dark:bg-white/5 flex justify-between items-center">
                <div>
                  <p className="text-xs font-bold text-cyan-400">{ex.subject_code} • {ex.exam_type.toUpperCase()}</p>
                  <p className="text-sm font-semibold">{ex.title}</p>
                  <p className="text-xs text-slate-400">{ex.venue} • {ex.start_time} - {ex.end_time}</p>
                </div>
                <span className="text-xs font-semibold px-2.5 py-1 rounded-lg bg-indigo-500/20 text-indigo-300">
                  {ex.exam_date}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-panel rounded-2xl p-5">
          <h3 className="font-bold text-sm mb-3">Latest Campus Notices</h3>
          <div className="space-y-2.5">
            {(dash.notices || []).map((n: any) => (
              <div key={n.id} className="p-3 rounded-xl bg-slate-200/40 dark:bg-white/5">
                <p className="text-sm font-semibold">{n.title}</p>
                <p className="text-xs text-slate-500 dark:text-slate-300 mt-1 line-clamp-2">{n.content}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

const StudentAttendanceView: React.FC = () => {
  const [summary, setSummary] = useState<any>(null);
  const [records, setRecords] = useState<AttendanceRecord[]>([]);

  useEffect(() => {
    api.get('/attendance/summary').then((r) => setSummary(r.data.data));
    api.get('/attendance?per_page=100').then((r) => setRecords(r.data.data || []));
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold">Attendance Analytics & History</h2>
          <p className="text-xs text-slate-400">Overall Attendance: {summary?.overall_percentage ?? 0}%</p>
        </div>
        <button
          type="button"
          onClick={() => downloadBlobUrl('/reports/attendance/excel', 'attendance_report.xlsx')}
          className="btn-secondary text-xs"
        >
          <Download className="w-4 h-4" /> Export Excel
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {(summary?.subject_breakdown || []).map((s: any) => (
          <div key={s.subject_id} className="glass-card p-4">
            <div className="flex justify-between items-center">
              <span className="text-xs font-bold text-cyan-400">{s.subject_code}</span>
              <span className={`text-sm font-bold ${s.percentage >= 75 ? 'text-emerald-400' : 'text-rose-400'}`}>
                {s.percentage}%
              </span>
            </div>
            <p className="font-semibold text-sm mt-1">{s.subject_name}</p>
            <div className="w-full h-2 rounded-full bg-slate-200 dark:bg-slate-800 mt-3 overflow-hidden">
              <div
                className={`h-full rounded-full ${s.percentage >= 75 ? 'bg-emerald-500' : 'bg-rose-500'}`}
                style={{ width: `${s.percentage}%` }}
              />
            </div>
            <p className="text-[11px] text-slate-400 mt-2">
              Present: {s.present} • Late: {s.late} • Absent: {s.absent}
            </p>
          </div>
        ))}
      </div>

      <DataTable
        data={records}
        searchKeys={['subject_code', 'subject_name', 'status', 'date']}
        placeholder="Filter attendance by subject, date, or status..."
        columns={[
          { key: 'date', header: 'Date' },
          { key: 'subject_code', header: 'Subject Code' },
          { key: 'subject_name', header: 'Subject' },
          {
            key: 'status',
            header: 'Status',
            render: (r) => (
              <span
                className={`px-2 py-0.5 rounded-full text-[11px] font-semibold uppercase ${
                  r.status === 'present'
                    ? 'bg-emerald-500/20 text-emerald-400'
                    : r.status === 'absent'
                      ? 'bg-rose-500/20 text-rose-400'
                      : 'bg-amber-500/20 text-amber-400'
                }`}
              >
                {r.status}
              </span>
            ),
          },
          { key: 'marked_by_name', header: 'Marked By' },
          { key: 'remarks', header: 'Remarks' },
        ]}
      />
    </div>
  );
};

const StudentTimetableView: React.FC = () => {
  const [slots, setSlots] = useState<TimetableSlot[]>([]);
  useEffect(() => {
    api.get('/timetables').then((r) => setSlots(r.data.data || []));
  }, []);

  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
      {days.map((day) => {
        const daySlots = slots.filter((s) => s.day_of_week === day);
        return (
          <div key={day} className="glass-panel rounded-2xl p-5">
            <h3 className="font-bold text-sm text-cyan-400 mb-3">{day}</h3>
            {daySlots.length === 0 ? (
              <p className="text-xs text-slate-400">No scheduled classes.</p>
            ) : (
              <div className="space-y-2.5">
                {daySlots.map((s) => (
                  <div key={s.id} className="p-3 rounded-xl bg-slate-200/40 dark:bg-white/5">
                    <div className="flex justify-between text-xs font-bold">
                      <span>{s.subject_code}</span>
                      <span className="text-indigo-400">{s.start_time} - {s.end_time}</span>
                    </div>
                    <p className="text-sm font-semibold mt-0.5">{s.subject_name}</p>
                    <p className="text-xs text-slate-400 mt-1">Room {s.room_number} • {s.faculty_name}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
};

const StudentAssignmentsView: React.FC = () => {
  const [items, setItems] = useState<Assignment[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [text, setText] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const load = useCallback(async () => {
    const res = await api.get('/assignments?per_page=50');
    setItems(res.data.data || []);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeId) return;
    const form = new FormData();
    form.append('submission_text', text);
    if (file) form.append('file', file);
    await api.post(`/assignments/${activeId}/submit`, form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    setMsg('Assignment submitted successfully!');
    setActiveId(null);
    setText('');
    setFile(null);
    await load();
  };

  return (
    <div className="space-y-5">
      {msg && <div className="p-3 rounded-xl bg-emerald-500/15 text-emerald-400 text-xs">{msg}</div>}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {items.map((a) => (
          <div key={a.id} className="glass-card p-5 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-bold text-cyan-400">{a.subject_code} • {a.subject_name}</span>
                <span className="text-xs font-semibold text-amber-400">
                  Due {new Date(a.due_date).toLocaleDateString()}
                </span>
              </div>
              <h3 className="font-bold text-base mt-1">{a.title}</h3>
              <p className="text-xs text-slate-500 dark:text-slate-300 mt-1.5">{a.description}</p>
            </div>

            <div className="mt-4 pt-3 border-t border-slate-200/60 dark:border-white/10 flex items-center justify-between">
              {a.my_submission ? (
                <div className="text-xs">
                  <span className="inline-flex items-center gap-1 font-semibold text-emerald-400">
                    <CheckCircle2 className="w-3.5 h-3.5" /> {a.my_submission.status.toUpperCase()}
                  </span>
                  {a.my_submission.marks_obtained != null && (
                    <span className="ml-2 text-slate-300">
                      Score: {a.my_submission.marks_obtained}/{a.max_marks}
                    </span>
                  )}
                </div>
              ) : (
                <span className="text-xs text-slate-400">Max Marks: {a.max_marks}</span>
              )}
              <button type="button" onClick={() => setActiveId(a.id)} className="btn-primary text-xs py-1.5 px-3">
                <Upload className="w-3.5 h-3.5" /> {a.my_submission ? 'Resubmit' : 'Submit'}
              </button>
            </div>
          </div>
        ))}
      </div>

      {activeId && (
        <form onSubmit={handleSubmit} className="glass-panel rounded-2xl p-6 space-y-3">
          <h3 className="font-bold text-sm">Submit Assignment #{activeId}</h3>
          <textarea
            className="input-field min-h-[100px]"
            placeholder="Describe your solution or paste repository link..."
            value={text}
            onChange={(e) => setText(e.target.value)}
            required
          />
          <input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} className="text-xs" />
          <div className="flex gap-2">
            <button type="submit" className="btn-primary text-xs">
              Upload Submission
            </button>
            <button type="button" onClick={() => setActiveId(null)} className="btn-secondary text-xs">
              Cancel
            </button>
          </div>
        </form>
      )}
    </div>
  );
};

const StudentResultsView: React.FC = () => {
  const [exams, setExams] = useState<Examination[]>([]);
  const [marks, setMarks] = useState<Mark[]>([]);
  const [results, setResults] = useState<Result[]>([]);

  useEffect(() => {
    api.get('/examinations').then((r) => setExams(r.data.data || []));
    api.get('/marks?per_page=100').then((r) => setMarks(r.data.data || []));
    api.get('/results').then((r) => setResults(r.data.data || []));
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-bold">Examinations, Marks & Semester Results</h2>
        <button
          type="button"
          onClick={() => downloadBlobUrl('/reports/academic/pdf', 'official_transcript.pdf')}
          className="btn-primary text-xs"
        >
          <Download className="w-4 h-4" /> Download Official Transcript PDF
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        {results.map((res) => (
          <div key={res.id} className="glass-card p-5">
            <div className="flex justify-between items-center">
              <span className="text-xs font-bold text-cyan-400">Semester {res.semester}</span>
              <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-emerald-500/20 text-emerald-400">
                {res.status}
              </span>
            </div>
            <p className="text-2xl font-bold mt-2">SGPA: {res.sgpa}</p>
            <p className="text-xs text-slate-400 mt-1">CGPA: {res.cgpa} • Credits: {res.total_credits}</p>
          </div>
        ))}
      </div>

      <DataTable
        data={marks}
        searchKeys={['subject_code', 'subject_name', 'grade']}
        placeholder="Search marks by subject or grade..."
        columns={[
          { key: 'semester', header: 'Sem' },
          { key: 'subject_code', header: 'Code' },
          { key: 'subject_name', header: 'Subject' },
          { key: 'internal_marks', header: 'Internal' },
          { key: 'external_marks', header: 'External' },
          { key: 'total_marks', header: 'Total' },
          {
            key: 'grade',
            header: 'Grade',
            render: (m) => <span className="font-bold text-cyan-400">{m.grade}</span>,
          },
        ]}
      />

      <DataTable
        data={exams}
        searchKeys={['subject_code', 'title', 'venue']}
        placeholder="Search examination schedule..."
        columns={[
          { key: 'exam_date', header: 'Date' },
          { key: 'subject_code', header: 'Subject' },
          { key: 'title', header: 'Examination' },
          { key: 'exam_type', header: 'Type' },
          { key: 'venue', header: 'Venue' },
          { key: 'start_time', header: 'Start' },
        ]}
      />
    </div>
  );
};

const StudentMaterialsView: React.FC = () => {
  const [materials, setMaterials] = useState<any[]>([]);
  useEffect(() => {
    api.get('/materials?per_page=50').then((r) => setMaterials(r.data.data || []));
  }, []);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {materials.map((m) => (
        <div key={m.id} className="glass-card p-5 flex items-start justify-between gap-4">
          <div>
            <span className="text-xs font-bold text-cyan-400">{m.subject_code} • {m.material_type}</span>
            <h3 className="font-bold text-sm mt-1">{m.title}</h3>
            <p className="text-xs text-slate-400 mt-1">{m.description}</p>
            <p className="text-[11px] text-slate-500 mt-2">Uploaded by {m.faculty_name}</p>
          </div>
          <a
            href={m.file_url}
            target="_blank"
            rel="noreferrer"
            className="btn-secondary text-xs py-1.5 px-3 shrink-0"
          >
            <FileText className="w-3.5 h-3.5" /> Open
          </a>
        </div>
      ))}
    </div>
  );
};

const StudentLeavesView: React.FC = () => {
  const [leaves, setLeaves] = useState<LeaveRequest[]>([]);
  const [leaveType, setLeaveType] = useState('medical');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [reason, setReason] = useState('');

  const load = async () => {
    const r = await api.get('/leaves?per_page=50');
    setLeaves(r.data.data || []);
  };
  useEffect(() => {
    load();
  }, []);

  const handleApply = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/leaves', { leave_type: leaveType, start_date: startDate, end_date: endDate, reason });
    setReason('');
    setStartDate('');
    setEndDate('');
    await load();
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleApply} className="glass-panel rounded-2xl p-5 space-y-3">
        <h3 className="font-bold text-sm">Submit Leave Request</h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <select className="input-field" value={leaveType} onChange={(e) => setLeaveType(e.target.value)}>
            <option value="medical">Medical</option>
            <option value="academic">Academic / Hackathon</option>
            <option value="personal">Personal</option>
            <option value="emergency">Emergency</option>
          </select>
          <input type="date" className="input-field" value={startDate} onChange={(e) => setStartDate(e.target.value)} required />
          <input type="date" className="input-field" value={endDate} onChange={(e) => setEndDate(e.target.value)} required />
        </div>
        <textarea
          className="input-field"
          placeholder="Explain the reason for your leave..."
          value={reason}
          onChange={(e) => setReason(e.target.value)}
          required
        />
        <button type="submit" className="btn-primary text-xs">
          Submit Leave Request
        </button>
      </form>

      <DataTable
        data={leaves}
        columns={[
          { key: 'leave_type', header: 'Type' },
          { key: 'start_date', header: 'From' },
          { key: 'end_date', header: 'To' },
          { key: 'reason', header: 'Reason' },
          {
            key: 'status',
            header: 'Status',
            render: (l) => (
              <span
                className={`px-2 py-0.5 rounded-full text-[11px] font-semibold uppercase ${
                  l.status === 'approved'
                    ? 'bg-emerald-500/20 text-emerald-400'
                    : l.status === 'rejected'
                      ? 'bg-rose-500/20 text-rose-400'
                      : 'bg-amber-500/20 text-amber-400'
                }`}
              >
                {l.status}
              </span>
            ),
          },
          { key: 'review_remarks', header: 'Remarks' },
        ]}
      />
    </div>
  );
};

const StudentFeesView: React.FC = () => {
  const [fees, setFees] = useState<Fee[]>([]);
  const [msg, setMsg] = useState<string | null>(null);

  const load = async () => {
    const r = await api.get('/fees?per_page=50');
    setFees(r.data.data || []);
  };
  useEffect(() => {
    load();
  }, []);

  const handlePay = async (fee: Fee) => {
    await api.post(`/fees/${fee.id}/pay`, { amount: fee.balance, payment_method: 'online' });
    setMsg(`Paid $${fee.balance} for ${fee.title}`);
    await load();
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold">Fee Invoices & Payment History</h2>
        <button
          type="button"
          onClick={() => downloadBlobUrl('/reports/fees/pdf', 'fee_statement.pdf')}
          className="btn-secondary text-xs"
        >
          <Download className="w-4 h-4" /> Download Fee PDF
        </button>
      </div>
      {msg && <div className="p-3 rounded-xl bg-emerald-500/15 text-emerald-400 text-xs">{msg}</div>}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {fees.map((f) => (
          <div key={f.id} className="glass-card p-5 space-y-3">
            <div className="flex justify-between items-start">
              <div>
                <p className="text-xs text-cyan-400 font-bold">Semester {f.semester}</p>
                <h3 className="font-bold text-sm mt-0.5">{f.title}</h3>
                <p className="text-xs text-slate-400">Due: {f.due_date}</p>
              </div>
              <span
                className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold uppercase ${
                  f.status === 'paid' ? 'bg-emerald-500/20 text-emerald-400' : 'bg-amber-500/20 text-amber-400'
                }`}
              >
                {f.status}
              </span>
            </div>
            <div className="flex justify-between text-xs pt-2 border-t border-slate-200/60 dark:border-white/10">
              <span>Total: ${f.amount}</span>
              <span>Paid: ${f.paid_amount}</span>
              <span className="font-bold text-cyan-400">Balance: ${f.balance}</span>
            </div>
            {f.balance > 0 && (
              <button type="button" onClick={() => handlePay(f)} className="btn-primary w-full text-xs">
                <CreditCard className="w-3.5 h-3.5" /> Pay Remaining ${f.balance}
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export const StudentPortal: React.FC = () => (
  <PortalLayout title="Student Smart Portal" subtitle="3D Campus, Attendance, Academics & Services" navItems={studentNav}>
    <Routes>
      <Route index element={<StudentOverview />} />
      <Route path="attendance" element={<StudentAttendanceView />} />
      <Route path="timetable" element={<StudentTimetableView />} />
      <Route path="assignments" element={<StudentAssignmentsView />} />
      <Route path="results" element={<StudentResultsView />} />
      <Route path="materials" element={<StudentMaterialsView />} />
      <Route path="leaves" element={<StudentLeavesView />} />
      <Route path="fees" element={<StudentFeesView />} />
      <Route path="announcements" element={<AnnouncementsView />} />
      <Route path="messages" element={<MessagesView />} />
      <Route path="profile" element={<ProfileSettingsView />} />
    </Routes>
  </PortalLayout>
);
