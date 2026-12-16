import React, { useCallback, useEffect, useState } from 'react';
import { Route, Routes } from 'react-router-dom';
import {
  Award,
  BookOpen,
  Calendar,
  CalendarOff,
  Check,
  ClipboardList,
  Download,
  LayoutDashboard,
  Megaphone,
  MessageSquare,
  Upload,
  UserCheck,
  UserCog,
  Users,
  X,
} from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { DataTable } from '../../components/DataTable';
import { FloatingCard3D } from '../../components/FloatingCard3D';
import { AnnouncementsView, MessagesView } from '../../components/MessagingAndNoticesView';
import { ProfileSettingsView } from '../../components/ProfileSettingsView';
import { NavItem, PortalLayout } from '../../layouts/PortalLayout';
import { api, downloadBlobUrl } from '../../services/api';
import { CampusScene3D } from '../../three/CampusScene3D';
import { Assignment, LeaveRequest, Mark, Subject, Submission } from '../../types';

const facultyNav: NavItem[] = [
  { to: '/faculty', label: 'Faculty Dashboard', icon: <LayoutDashboard className="w-4 h-4" />, end: true },
  { to: '/faculty/attendance', label: 'Mark Attendance', icon: <UserCheck className="w-4 h-4" /> },
  { to: '/faculty/assignments', label: 'Assignments & Grading', icon: <ClipboardList className="w-4 h-4" /> },
  { to: '/faculty/marks', label: 'Marks & Results', icon: <Award className="w-4 h-4" /> },
  { to: '/faculty/materials', label: 'Course Materials', icon: <BookOpen className="w-4 h-4" /> },
  { to: '/faculty/timetable', label: 'My Timetable', icon: <Calendar className="w-4 h-4" /> },
  { to: '/faculty/leaves', label: 'Leave Reviews', icon: <CalendarOff className="w-4 h-4" /> },
  { to: '/faculty/students', label: 'Students', icon: <Users className="w-4 h-4" /> },
  { to: '/faculty/announcements', label: 'Notices', icon: <Megaphone className="w-4 h-4" /> },
  { to: '/faculty/messages', label: 'Student Messages', icon: <MessageSquare className="w-4 h-4" /> },
  { to: '/faculty/profile', label: 'Profile & Settings', icon: <UserCog className="w-4 h-4" /> },
];

const FacultyOverview: React.FC = () => {
  const [dash, setDash] = useState<any>(null);

  useEffect(() => {
    api.get('/faculty/dashboard').then((r) => setDash(r.data.data));
  }, []);

  if (!dash) {
    return <div className="glass-panel rounded-2xl p-10 text-center text-sm text-slate-400">Loading faculty workspace...</div>;
  }

  const kpis = dash.kpis;
  return (
    <div className="space-y-6">
      <CampusScene3D heightClass="h-[290px]" />

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <FloatingCard3D>
          <p className="text-xs text-slate-400 uppercase">Assigned Subjects</p>
          <p className="text-3xl font-bold gradient-text mt-1">{kpis.assigned_subjects}</p>
          <p className="text-xs text-slate-400 mt-1">{dash.faculty.employee_code}</p>
        </FloatingCard3D>
        <FloatingCard3D>
          <p className="text-xs text-slate-400 uppercase">Enrolled Students</p>
          <p className="text-3xl font-bold text-cyan-400 mt-1">{kpis.total_students}</p>
          <p className="text-xs text-slate-400 mt-1">Across assigned courses</p>
        </FloatingCard3D>
        <FloatingCard3D>
          <p className="text-xs text-slate-400 uppercase">Ungraded Submissions</p>
          <p className="text-3xl font-bold text-amber-400 mt-1">{kpis.ungraded_submissions}</p>
          <p className="text-xs text-slate-400 mt-1">{kpis.active_assignments} active assignments</p>
        </FloatingCard3D>
        <FloatingCard3D>
          <p className="text-xs text-slate-400 uppercase">Pending Leave Reviews</p>
          <p className="text-3xl font-bold text-indigo-400 mt-1">{kpis.pending_leaves}</p>
          <p className="text-xs text-slate-400 mt-1">Awaiting faculty decision</p>
        </FloatingCard3D>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-panel rounded-2xl p-5">
          <h3 className="font-bold text-sm mb-4">Class Attendance & Marks Analytics</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dash.subject_performance || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.15)" />
                <XAxis dataKey="subject_code" stroke="#94a3b8" fontSize={12} />
                <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={12} />
                <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: 12 }} />
                <Legend />
                <Bar dataKey="attendance_rate" name="Attendance %" fill="#10b981" radius={[6, 6, 0, 0]} />
                <Bar dataKey="average_marks" name="Avg Marks" fill="#6366f1" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-panel rounded-2xl p-5">
          <h3 className="font-bold text-sm mb-3">Assigned Classes</h3>
          <div className="space-y-2.5">
            {(dash.subjects || []).map((s: Subject) => (
              <div key={s.id} className="p-3.5 rounded-xl bg-slate-200/40 dark:bg-white/5 flex justify-between items-center">
                <div>
                  <span className="text-xs font-bold text-cyan-400">{s.code} • Sem {s.semester}</span>
                  <p className="text-sm font-semibold">{s.name}</p>
                  <p className="text-xs text-slate-400">{s.course_name}</p>
                </div>
                <span className="text-xs font-semibold px-2.5 py-1 rounded-lg bg-cyan-500/15 text-cyan-400">
                  {s.enrolled_count} students
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

const FacultyAttendanceView: React.FC = () => {
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [subjectId, setSubjectId] = useState<number>(0);
  const [dateStr, setDateStr] = useState<string>(() => new Date().toISOString().slice(0, 10));
  const [roster, setRoster] = useState<any[]>([]);
  const [msg, setMsg] = useState<string | null>(null);

  useEffect(() => {
    api.get('/subjects?mine=true&per_page=50').then((r) => {
      const list = r.data.data || [];
      setSubjects(list);
      if (list.length > 0) setSubjectId(list[0].id);
    });
  }, []);

  const loadRoster = useCallback(async () => {
    if (!subjectId) return;
    const r = await api.get(`/attendance/roster/${subjectId}?date=${dateStr}`);
    setRoster(r.data.data || []);
  }, [subjectId, dateStr]);

  useEffect(() => {
    loadRoster();
  }, [loadRoster]);

  const updateRow = (studentId: number, field: 'status' | 'remarks', value: string) => {
    setRoster((prev) => prev.map((row) => (row.student_id === studentId ? { ...row, [field]: value } : row)));
  };

  const handleSave = async () => {
    setMsg(null);
    await api.post('/attendance/mark', {
      subject_id: subjectId,
      date: dateStr,
      records: roster.map((r) => ({ student_id: r.student_id, status: r.status, remarks: r.remarks })),
    });
    setMsg('Attendance saved! Any changes to existing records are logged in the audit trail.');
    await loadRoster();
  };

  return (
    <div className="space-y-5">
      <div className="glass-panel rounded-2xl p-5 flex flex-wrap items-end gap-4 justify-between">
        <div className="flex flex-wrap gap-3">
          <div>
            <label className="block text-xs mb-1">Subject</label>
            <select
              className="input-field"
              value={subjectId}
              onChange={(e) => setSubjectId(Number(e.target.value))}
            >
              {subjects.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.code} — {s.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs mb-1">Session Date</label>
            <input type="date" className="input-field" value={dateStr} onChange={(e) => setDateStr(e.target.value)} />
          </div>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => downloadBlobUrl(`/reports/attendance/excel?subject_id=${subjectId}`, 'subject_attendance.xlsx')}
            className="btn-secondary text-xs"
          >
            <Download className="w-4 h-4" /> Excel Report
          </button>
          <button type="button" onClick={handleSave} className="btn-primary text-xs">
            Save Attendance
          </button>
        </div>
      </div>

      {msg && <div className="p-3 rounded-xl bg-emerald-500/15 text-emerald-400 text-xs">{msg}</div>}

      <div className="glass-panel rounded-2xl overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-200/50 dark:bg-white/5 text-xs uppercase text-slate-400">
            <tr>
              <th className="px-4 py-3">Student ID</th>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Remarks</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200/60 dark:divide-white/10">
            {roster.map((row) => (
              <tr key={row.student_id}>
                <td className="px-4 py-3 text-xs font-semibold">{row.student_code}</td>
                <td className="px-4 py-3 text-xs sm:text-sm">{row.full_name}</td>
                <td className="px-4 py-3">
                  <select
                    className="input-field py-1.5 text-xs w-32"
                    value={row.status}
                    onChange={(e) => updateRow(row.student_id, 'status', e.target.value)}
                  >
                    <option value="present">Present</option>
                    <option value="absent">Absent</option>
                    <option value="late">Late</option>
                    <option value="excused">Excused</option>
                  </select>
                </td>
                <td className="px-4 py-3">
                  <input
                    className="input-field py-1.5 text-xs"
                    placeholder="Optional note..."
                    value={row.remarks || ''}
                    onChange={(e) => updateRow(row.student_id, 'remarks', e.target.value)}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

const FacultyAssignmentsView: React.FC = () => {
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [selectedAsg, setSelectedAsg] = useState<number | null>(null);

  const [subjectId, setSubjectId] = useState<number>(0);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [dueDate, setDueDate] = useState('');
  const [maxMarks, setMaxMarks] = useState(100);

  const [gradeMap, setGradeMap] = useState<Record<number, { marks: string; feedback: string }>>({});

  const load = useCallback(async () => {
    const [sRes, aRes] = await Promise.all([api.get('/subjects?mine=true&per_page=50'), api.get('/assignments?per_page=50')]);
    const sList = sRes.data.data || [];
    setSubjects(sList);
    if (!subjectId && sList.length > 0) setSubjectId(sList[0].id);
    setAssignments(aRes.data.data || []);
  }, [subjectId]);

  useEffect(() => {
    load();
  }, [load]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/assignments', {
      subject_id: subjectId,
      title,
      description,
      due_date: new Date(dueDate).toISOString(),
      max_marks: maxMarks,
    });
    setTitle('');
    setDescription('');
    setDueDate('');
    await load();
  };

  const openSubmissions = async (asgId: number) => {
    setSelectedAsg(asgId);
    const r = await api.get(`/assignments/${asgId}/submissions`);
    setSubmissions(r.data.data || []);
  };

  const handleGrade = async (subId: number) => {
    const entry = gradeMap[subId] || { marks: '85', feedback: '' };
    await api.put(`/assignments/submissions/${subId}/grade`, {
      marks_obtained: Number(entry.marks),
      feedback: entry.feedback,
    });
    if (selectedAsg) await openSubmissions(selectedAsg);
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleCreate} className="glass-panel rounded-2xl p-5 space-y-3">
        <h3 className="font-bold text-sm">Create Assignment</h3>
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <select className="input-field" value={subjectId} onChange={(e) => setSubjectId(Number(e.target.value))}>
            {subjects.map((s) => (
              <option key={s.id} value={s.id}>
                {s.code} — {s.name}
              </option>
            ))}
          </select>
          <input className="input-field" placeholder="Assignment title" value={title} onChange={(e) => setTitle(e.target.value)} required />
          <input type="datetime-local" className="input-field" value={dueDate} onChange={(e) => setDueDate(e.target.value)} required />
          <input type="number" className="input-field" value={maxMarks} onChange={(e) => setMaxMarks(Number(e.target.value))} min={1} />
        </div>
        <textarea className="input-field" placeholder="Instructions & rubric..." value={description} onChange={(e) => setDescription(e.target.value)} required />
        <button type="submit" className="btn-primary text-xs">Publish Assignment</button>
      </form>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {assignments.map((a) => (
          <div key={a.id} className="glass-card p-5 flex justify-between items-start gap-3">
            <div>
              <span className="text-xs font-bold text-cyan-400">{a.subject_code}</span>
              <h4 className="font-bold text-sm mt-0.5">{a.title}</h4>
              <p className="text-xs text-slate-400 mt-1">Submissions: {a.submission_count} • Max: {a.max_marks}</p>
            </div>
            <button type="button" onClick={() => openSubmissions(a.id)} className="btn-secondary text-xs py-1.5 px-3">
              Evaluate
            </button>
          </div>
        ))}
      </div>

      {selectedAsg && (
        <div className="glass-panel rounded-2xl p-5 space-y-3">
          <h3 className="font-bold text-sm">Submissions for Assignment #{selectedAsg}</h3>
          {submissions.length === 0 ? (
            <p className="text-xs text-slate-400">No submissions received yet.</p>
          ) : (
            submissions.map((s) => (
              <div key={s.id} className="p-4 rounded-xl bg-slate-200/40 dark:bg-white/5 space-y-2">
                <div className="flex justify-between text-xs">
                  <span className="font-bold">{s.student_name} ({s.student_code})</span>
                  <span className="uppercase font-semibold text-cyan-400">{s.status}</span>
                </div>
                <p className="text-xs text-slate-300">{s.submission_text}</p>
                {s.file_url && (
                  <a href={s.file_url} target="_blank" rel="noreferrer" className="text-xs text-indigo-400 underline">
                    View Uploaded File
                  </a>
                )}
                <div className="flex flex-wrap gap-2 pt-2">
                  <input
                    type="number"
                    placeholder={`Marks (/${s.max_marks})`}
                    className="input-field py-1.5 text-xs w-32"
                    value={gradeMap[s.id]?.marks ?? (s.marks_obtained ?? '')}
                    onChange={(e) =>
                      setGradeMap((m) => ({
                        ...m,
                        [s.id]: { marks: e.target.value, feedback: m[s.id]?.feedback ?? s.feedback ?? '' },
                      }))
                    }
                  />
                  <input
                    placeholder="Feedback..."
                    className="input-field py-1.5 text-xs flex-1"
                    value={gradeMap[s.id]?.feedback ?? (s.feedback ?? '')}
                    onChange={(e) =>
                      setGradeMap((m) => ({
                        ...m,
                        [s.id]: { marks: m[s.id]?.marks ?? String(s.marks_obtained ?? ''), feedback: e.target.value },
                      }))
                    }
                  />
                  <button type="button" onClick={() => handleGrade(s.id)} className="btn-primary text-xs py-1.5 px-3">
                    Save Grade
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
};

const FacultyMarksView: React.FC = () => {
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [students, setStudents] = useState<any[]>([]);
  const [marks, setMarks] = useState<Mark[]>([]);

  const [subjectId, setSubjectId] = useState<number>(0);
  const [studentId, setStudentId] = useState<number>(0);
  const [internalMarks, setInternalMarks] = useState(25);
  const [externalMarks, setExternalMarks] = useState(60);
  const [semester, setSemester] = useState(5);
  const [msg, setMsg] = useState<string | null>(null);

  const load = useCallback(async () => {
    const [sRes, stuRes, mRes] = await Promise.all([
      api.get('/subjects?mine=true&per_page=50'),
      api.get('/admin/students?per_page=100'),
      api.get('/marks?per_page=100'),
    ]);
    const sList = sRes.data.data || [];
    const stList = stuRes.data.data || [];
    setSubjects(sList);
    setStudents(stList);
    setMarks(mRes.data.data || []);
    if (!subjectId && sList.length > 0) setSubjectId(sList[0].id);
    if (!studentId && stList.length > 0) setStudentId(stList[0].id);
  }, [subjectId, studentId]);

  useEffect(() => {
    load();
  }, [load]);

  const handleSaveMark = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/marks', {
      student_id: studentId,
      subject_id: subjectId,
      internal_marks: internalMarks,
      external_marks: externalMarks,
      max_marks: 100,
      semester,
    });
    setMsg('Marks recorded and GPA recalculated.');
    await load();
  };

  const handlePublish = async () => {
    await api.post('/results/publish', { semester });
    setMsg(`Semester ${semester} results published to student portals!`);
    await load();
  };

  return (
    <div className="space-y-6">
      {msg && <div className="p-3 rounded-xl bg-emerald-500/15 text-emerald-400 text-xs">{msg}</div>}
      <form onSubmit={handleSaveMark} className="glass-panel rounded-2xl p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="font-bold text-sm">Marks Entry & Results Publishing</h3>
          <button type="button" onClick={handlePublish} className="btn-secondary text-xs">
            Publish Sem {semester} Results
          </button>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
          <select className="input-field" value={subjectId} onChange={(e) => setSubjectId(Number(e.target.value))}>
            {subjects.map((s) => (
              <option key={s.id} value={s.id}>{s.code} — {s.name}</option>
            ))}
          </select>
          <select className="input-field" value={studentId} onChange={(e) => setStudentId(Number(e.target.value))}>
            {students.map((st) => (
              <option key={st.id} value={st.id}>{st.student_code} — {st.full_name}</option>
            ))}
          </select>
          <input type="number" min={0} max={30} className="input-field" placeholder="Internal" value={internalMarks} onChange={(e) => setInternalMarks(Number(e.target.value))} />
          <input type="number" min={0} max={70} className="input-field" placeholder="External" value={externalMarks} onChange={(e) => setExternalMarks(Number(e.target.value))} />
          <input type="number" min={1} max={8} className="input-field" placeholder="Sem" value={semester} onChange={(e) => setSemester(Number(e.target.value))} />
        </div>
        <button type="submit" className="btn-primary text-xs">Save Marks</button>
      </form>

      <DataTable
        data={marks}
        searchKeys={['student_code', 'student_name', 'subject_code', 'grade']}
        columns={[
          { key: 'student_code', header: 'Student ID' },
          { key: 'student_name', header: 'Student' },
          { key: 'subject_code', header: 'Subject' },
          { key: 'internal_marks', header: 'Internal' },
          { key: 'external_marks', header: 'External' },
          { key: 'total_marks', header: 'Total' },
          { key: 'grade', header: 'Grade' },
          { key: 'is_published', header: 'Published', render: (m) => (m.is_published ? 'Yes' : 'Draft') },
        ]}
      />
    </div>
  );
};

const FacultyMaterialsView: React.FC = () => {
  const [subjects, setSubjects] = useState<Subject[]>([]);
  const [materials, setMaterials] = useState<any[]>([]);
  const [subjectId, setSubjectId] = useState<number>(0);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [file, setFile] = useState<File | null>(null);

  const load = useCallback(async () => {
    const [sRes, mRes] = await Promise.all([api.get('/subjects?mine=true&per_page=50'), api.get('/materials?per_page=50')]);
    const list = sRes.data.data || [];
    setSubjects(list);
    if (!subjectId && list.length > 0) setSubjectId(list[0].id);
    setMaterials(mRes.data.data || []);
  }, [subjectId]);

  useEffect(() => {
    load();
  }, [load]);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    const form = new FormData();
    form.append('subject_id', String(subjectId));
    form.append('title', title);
    form.append('description', description);
    form.append('material_type', 'slides');
    form.append('file', file);
    await api.post('/materials', form, { headers: { 'Content-Type': 'multipart/form-data' } });
    setTitle('');
    setDescription('');
    setFile(null);
    await load();
  };

  return (
    <div className="space-y-6">
      <form onSubmit={handleUpload} className="glass-panel rounded-2xl p-5 space-y-3">
        <h3 className="font-bold text-sm">Upload Study Material</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <select className="input-field" value={subjectId} onChange={(e) => setSubjectId(Number(e.target.value))}>
            {subjects.map((s) => (
              <option key={s.id} value={s.id}>{s.code} — {s.name}</option>
            ))}
          </select>
          <input className="input-field" placeholder="Material title" value={title} onChange={(e) => setTitle(e.target.value)} required />
        </div>
        <input className="input-field" placeholder="Short description" value={description} onChange={(e) => setDescription(e.target.value)} />
        <input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} required className="text-xs" />
        <button type="submit" className="btn-primary text-xs">
          <Upload className="w-3.5 h-3.5" /> Upload Material
        </button>
      </form>

      <DataTable
        data={materials}
        searchKeys={['title', 'subject_code']}
        columns={[
          { key: 'subject_code', header: 'Subject' },
          { key: 'title', header: 'Title' },
          { key: 'file_name', header: 'File' },
          { key: 'material_type', header: 'Type' },
        ]}
      />
    </div>
  );
};

const FacultyLeavesView: React.FC = () => {
  const [leaves, setLeaves] = useState<LeaveRequest[]>([]);
  const load = async () => {
    const r = await api.get('/leaves?per_page=50');
    setLeaves(r.data.data || []);
  };
  useEffect(() => {
    load();
  }, []);

  const review = async (id: number, status: 'approved' | 'rejected') => {
    await api.put(`/leaves/${id}/review`, {
      status,
      review_remarks: status === 'approved' ? 'Approved by faculty' : 'Declined by faculty',
    });
    await load();
  };

  return (
    <DataTable
      data={leaves}
      searchKeys={['student_name', 'student_code', 'status']}
      columns={[
        { key: 'student_code', header: 'Student ID' },
        { key: 'student_name', header: 'Student' },
        { key: 'leave_type', header: 'Type' },
        { key: 'start_date', header: 'From' },
        { key: 'end_date', header: 'To' },
        { key: 'reason', header: 'Reason' },
        { key: 'status', header: 'Status' },
        {
          key: 'actions',
          header: 'Decision',
          render: (l) =>
            l.status === 'pending' ? (
              <div className="flex gap-1.5">
                <button type="button" onClick={() => review(l.id, 'approved')} className="p-1.5 rounded-lg bg-emerald-500/20 text-emerald-400">
                  <Check className="w-3.5 h-3.5" />
                </button>
                <button type="button" onClick={() => review(l.id, 'rejected')} className="p-1.5 rounded-lg bg-rose-500/20 text-rose-400">
                  <X className="w-3.5 h-3.5" />
                </button>
              </div>
            ) : (
              <span className="text-xs text-slate-400">{l.reviewed_by_name}</span>
            ),
        },
      ]}
    />
  );
};

const FacultyTimetableView: React.FC = () => {
  const [slots, setSlots] = useState<any[]>([]);
  useEffect(() => {
    api.get('/timetables').then((r) => setSlots(r.data.data || []));
  }, []);
  return (
    <DataTable
      data={slots}
      columns={[
        { key: 'day_of_week', header: 'Day' },
        { key: 'start_time', header: 'Start' },
        { key: 'end_time', header: 'End' },
        { key: 'subject_code', header: 'Code' },
        { key: 'subject_name', header: 'Subject' },
        { key: 'room_number', header: 'Room' },
      ]}
    />
  );
};

const FacultyStudentsView: React.FC = () => {
  const [students, setStudents] = useState<any[]>([]);
  useEffect(() => {
    api.get('/admin/students?per_page=100').then((r) => setStudents(r.data.data || []));
  }, []);
  return (
    <DataTable
      data={students}
      searchKeys={['student_code', 'full_name', 'email', 'department_name']}
      columns={[
        { key: 'student_code', header: 'Student ID' },
        { key: 'full_name', header: 'Name' },
        { key: 'email', header: 'Email' },
        { key: 'department_name', header: 'Department' },
        { key: 'semester', header: 'Sem' },
        { key: 'cgpa', header: 'CGPA' },
      ]}
    />
  );
};

export const FacultyPortal: React.FC = () => (
  <PortalLayout title="Faculty Smart Portal" subtitle="Attendance, Grading, Analytics & Course Delivery" navItems={facultyNav}>
    <Routes>
      <Route index element={<FacultyOverview />} />
      <Route path="attendance" element={<FacultyAttendanceView />} />
      <Route path="assignments" element={<FacultyAssignmentsView />} />
      <Route path="marks" element={<FacultyMarksView />} />
      <Route path="materials" element={<FacultyMaterialsView />} />
      <Route path="timetable" element={<FacultyTimetableView />} />
      <Route path="leaves" element={<FacultyLeavesView />} />
      <Route path="students" element={<FacultyStudentsView />} />
      <Route path="announcements" element={<AnnouncementsView />} />
      <Route path="messages" element={<MessagesView />} />
      <Route path="profile" element={<ProfileSettingsView />} />
    </Routes>
  </PortalLayout>
);
