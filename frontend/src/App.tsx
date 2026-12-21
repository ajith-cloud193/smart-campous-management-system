
import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';

import { AuthProvider, useAuth } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import { ProtectedRoute } from './routes/ProtectedRoute';

// Lazy-loaded pages
const LoginPage = lazy(() =>
  import('./pages/LoginPage').then(module => ({ default: module.LoginPage }))
);

const RegisterPage = lazy(() =>
  import('./pages/RegisterPage').then(module => ({ default: module.RegisterPage }))
);

const ResetPasswordPage = lazy(() =>
  import('./pages/ResetPasswordPage').then(module => ({ default: module.ResetPasswordPage }))
);

const AdminPortal = lazy(() =>
  import('./pages/admin/AdminPortal').then(module => ({ default: module.AdminPortal }))
);

const FacultyPortal = lazy(() =>
  import('./pages/faculty/FacultyPortal').then(module => ({ default: module.FacultyPortal }))
);

const StudentPortal = lazy(() =>
  import('./pages/student/StudentPortal').then(module => ({ default: module.StudentPortal }))
);

const HomeRedirect: React.FC = () => {
  const { user, loading } = useAuth();

  if (loading) return null;
  if (!user) return <Navigate to="/login" replace />;

  return <Navigate to={`/${user.role}`} replace />;
};

export const AppRoutes: React.FC = () => (
  <Suspense fallback={<div>Loading page...</div>}>
    <Routes>
      <Route path="/" element={<HomeRedirect />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />

      <Route
        path="/student/*"
        element={
          <ProtectedRoute allowedRoles={['student']}>
            <StudentPortal />
          </ProtectedRoute>
        }
      />

      <Route
        path="/faculty/*"
        element={
          <ProtectedRoute allowedRoles={['faculty']}>
            <FacultyPortal />
          </ProtectedRoute>
        }
      />

      <Route
        path="/admin/*"
        element={
          <ProtectedRoute allowedRoles={['admin']}>
            <AdminPortal />
          </ProtectedRoute>
        }
      />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  </Suspense>
);

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <AppRoutes />
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}
