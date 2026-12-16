export type UserRole = 'student' | 'faculty' | 'admin';

export interface UserProfile {
  id: number;
  student_code?: string;
  employee_code?: string;
  admin_code?: string;
  department_id?: number | null;
  department_name?: string | null;
  department_code?: string | null;
  course_id?: number | null;
  course_name?: string | null;
  course_code?: string | null;
  semester?: number;
  section?: string;
  batch_year?: number;
  cgpa?: number;
  address?: string | null;
  guardian_name?: string | null;
  guardian_phone?: string | null;
  designation?: string;
  qualification?: string | null;
  specialization?: string | null;
  office_room?: string | null;
  title?: string;
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  phone?: string | null;
  avatar_url?: string | null;
  role: UserRole;
  is_active: boolean;
  is_approved: boolean;
  is_email_verified: boolean;
  preferred_theme: 'dark' | 'light';
  reduced_motion: boolean;
  last_login_at?: string | null;
  created_at?: string | null;
  profile?: UserProfile;
}

export interface Department {
  id: number;
  code: string;
  name: string;
  description?: string;
  building?: string;
  head_name?: string;
  course_count: number;
  student_count: number;
  faculty_count: number;
}

export interface Course {
  id: number;
  department_id: number;
  department_name?: string;
  code: string;
  name: string;
  duration_semesters: number;
  total_credits: number;
  description?: string;
  subject_count: number;
  student_count: number;
}

export interface Subject {
  id: number;
  course_id: number;
  course_name?: string;
  faculty_id?: number | null;
  faculty_name?: string | null;
  code: string;
  name: string;
  semester: number;
  credits: number;
  description?: string;
  enrolled_count: number;
}

export interface TimetableSlot {
  id: number;
  subject_id: number;
  subject_code?: string;
  subject_name?: string;
  faculty_name?: string;
  day_of_week: string;
  start_time: string;
  end_time: string;
  room_number: string;
  section: string;
  semester: number;
}

export interface AttendanceRecord {
  id: number;
  student_id: number;
  student_code?: string;
  student_name?: string;
  subject_id: number;
  subject_code?: string;
  subject_name?: string;
  date: string;
  status: 'present' | 'absent' | 'late' | 'excused';
  marked_by_name?: string;
  remarks?: string;
}

export interface Assignment {
  id: number;
  subject_id: number;
  subject_code?: string;
  subject_name?: string;
  faculty_name?: string;
  title: string;
  description: string;
  due_date: string;
  max_marks: number;
  submission_count: number;
  my_submission?: Submission | null;
}

export interface Submission {
  id: number;
  assignment_id: number;
  assignment_title?: string;
  max_marks?: number;
  student_id: number;
  student_code?: string;
  student_name?: string;
  submission_text?: string;
  file_url?: string;
  submitted_at: string;
  marks_obtained?: number | null;
  feedback?: string | null;
  status: 'submitted' | 'graded' | 'late';
}

export interface Examination {
  id: number;
  subject_id: number;
  subject_code?: string;
  subject_name?: string;
  title: string;
  exam_type: string;
  exam_date: string;
  start_time: string;
  end_time: string;
  venue: string;
  max_marks: number;
  semester: number;
}

export interface Mark {
  id: number;
  student_id: number;
  student_code?: string;
  student_name?: string;
  subject_id: number;
  subject_code?: string;
  subject_name?: string;
  credits: number;
  internal_marks: number;
  external_marks: number;
  total_marks: number;
  max_marks: number;
  grade: string;
  grade_points: number;
  semester: number;
  is_published: boolean;
}

export interface Result {
  id: number;
  student_id: number;
  semester: number;
  academic_year: string;
  sgpa: number;
  cgpa: number;
  total_credits: number;
  status: string;
  is_published: boolean;
  published_at?: string | null;
}

export interface Fee {
  id: number;
  student_id: number;
  student_code?: string;
  student_name?: string;
  title: string;
  semester: number;
  amount: number;
  paid_amount: number;
  balance: number;
  due_date: string;
  status: 'pending' | 'partial' | 'paid' | 'overdue';
  payments?: Array<{
    id: number;
    amount: number;
    payment_method: string;
    transaction_ref: string;
    paid_at: string;
  }>;
}

export interface LeaveRequest {
  id: number;
  student_id: number;
  student_code?: string;
  student_name?: string;
  leave_type: string;
  start_date: string;
  end_date: string;
  reason: string;
  status: 'pending' | 'approved' | 'rejected';
  reviewed_by_name?: string;
  review_remarks?: string;
  created_at: string;
}

export interface Announcement {
  id: number;
  title: string;
  content: string;
  category: string;
  priority: 'low' | 'normal' | 'high' | 'urgent';
  target_role: string;
  department_name?: string | null;
  author_name: string;
  is_pinned: boolean;
  created_at: string;
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  notification_type: string;
  is_read: boolean;
  link?: string | null;
  created_at: string;
}

export interface AuditLogItem {
  id: number;
  actor_name: string;
  actor_role: string;
  action: string;
  entity_type: string;
  entity_id?: string | null;
  details?: Record<string, unknown>;
  ip_address?: string;
  created_at: string;
}
