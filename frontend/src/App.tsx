/** Main App component with routing */
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import { Header } from './components/layout/Header';
import { Sidebar } from './components/layout/Sidebar';
import { Footer } from './components/layout/Footer';
import { ProtectedRoute } from './components/auth/ProtectedRoute';
import { PublicRoute } from './components/auth/PublicRoute';

// Pages - Public
import { LandingPage } from './pages/public/LandingPage';
import { LoginPage } from './pages/public/LoginPage';
import { RegisterPage } from './pages/public/RegisterPage';
import { ForgotPasswordPage } from './pages/public/ForgotPasswordPage';
import { ResetPasswordPage } from './pages/public/ResetPasswordPage';
import { VerifyEmailPage } from './pages/public/VerifyEmailPage';

// Pages - Patient
import { PatientDashboard } from './pages/patient/PatientDashboard';
import { PatientProfile } from './pages/patient/PatientProfile';
import { PatientAppointments } from './pages/patient/PatientAppointments';
import { PatientMedicalRecords } from './pages/patient/PatientMedicalRecords';
import { PatientHealthInsights } from './pages/patient/PatientHealthInsights';
import { PatientDocuments } from './pages/patient/PatientDocuments';
import { PatientNotifications } from './pages/patient/PatientNotifications';

// Pages - Doctor
import { DoctorDashboard } from './pages/doctor/DoctorDashboard';
import { DoctorPatientDirectory } from './pages/doctor/DoctorPatientDirectory';
import { DoctorPatientDetails } from './pages/doctor/DoctorPatientDetails';
import { DoctorClinicalRecords } from './pages/doctor/DoctorClinicalRecords';
import { DoctorAppointments } from './pages/doctor/DoctorAppointments';
import { DoctorClinicalNotes } from './pages/doctor/DoctorClinicalNotes';

// Pages - Nurse
import { NurseDashboard } from './pages/nurse/NurseDashboard';
import { NurseAssignedPatients } from './pages/nurse/NurseAssignedPatients';
import { NurseVitalSigns } from './pages/nurse/NurseVitalSigns';
import { NurseNursingAssessments } from './pages/nurse/NurseNursingAssessments';
import { NurseMedicationAdministration } from './pages/nurse/NurseMedicationAdministration';

// Pages - Admin
import { AdminDashboard } from './pages/admin/AdminDashboard';
import { AdminUserManagement } from './pages/admin/AdminUserManagement';
import { AdminStaffManagement } from './pages/admin/AdminStaffManagement';
import { AdminAppointmentOverview } from './pages/admin/AdminAppointmentOverview';
import { AdminAuditLogs } from './pages/admin/AdminAuditLogs';
import { AdminSystemSettings } from './pages/admin/AdminSystemSettings';

import './components/ui/LoadingSpinner';

function AppLayout({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth();

  if (!isAuthenticated) {
    return <>{children}</>;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 lg:ml-64 min-h-[calc(100vh-4rem)] pt-16 lg:pt-20">
          {children}
        </main>
      </div>
      <Footer />
    </div>
  );
}

function App() {
  return (
    <Routes>
      {/* Public routes */}
      <Route path="/" element={<PublicRoute><LandingPage /></PublicRoute>} />
      <Route path="/login" element={<PublicRoute><LoginPage /></PublicRoute>} />
      <Route path="/register" element={<PublicRoute><RegisterPage /></PublicRoute>} />
      <Route path="/forgot-password" element={<PublicRoute><ForgotPasswordPage /></PublicRoute>} />
      <Route path="/reset-password" element={<PublicRoute><ResetPasswordPage /></PublicRoute>} />
      <Route path="/verify-email" element={<PublicRoute><VerifyEmailPage /></PublicRoute>} />

      {/* Protected routes - Patient */}
      <Route
        path="/patient/*"
        element={
          <ProtectedRoute allowedRoles={['patient']}>
            <AppLayout>
              <Routes>
                <Route path="dashboard" element={<PatientDashboard />} />
                <Route path="profile" element={<PatientProfile />} />
                <Route path="appointments" element={<PatientAppointments />} />
                <Route path="medical-records" element={<PatientMedicalRecords />} />
                <Route path="health-insights" element={<PatientHealthInsights />} />
                <Route path="documents" element={<PatientDocuments />} />
                <Route path="notifications" element={<PatientNotifications />} />
                <Route path="*" element={<Navigate to="/patient/dashboard" replace />} />
              </Routes>
            </AppLayout>
          </ProtectedRoute>
        }
      />

      {/* Protected routes - Doctor */}
      <Route
        path="/doctor/*"
        element={
          <ProtectedRoute allowedRoles={['doctor']}>
            <AppLayout>
              <Routes>
                <Route path="dashboard" element={<DoctorDashboard />} />
                <Route path="patients" element={<DoctorPatientDirectory />} />
                <Route path="patients/:id" element={<DoctorPatientDetails />} />
                <Route path="clinical-records" element={<DoctorClinicalRecords />} />
                <Route path="appointments" element={<DoctorAppointments />} />
                <Route path="clinical-notes" element={<DoctorClinicalNotes />} />
                <Route path="*" element={<Navigate to="/doctor/dashboard" replace />} />
              </Routes>
            </AppLayout>
          </ProtectedRoute>
        }
      />

      {/* Protected routes - Nurse */}
      <Route
        path="/nurse/*"
        element={
          <ProtectedRoute allowedRoles={['nurse']}>
            <AppLayout>
              <Routes>
                <Route path="dashboard" element={<NurseDashboard />} />
                <Route path="assigned-patients" element={<NurseAssignedPatients />} />
                <Route path="vital-signs" element={<NurseVitalSigns />} />
                <Route path="nursing-assessments" element={<NurseNursingAssessments />} />
                <Route path="medication-administration" element={<NurseMedicationAdministration />} />
                <Route path="*" element={<Navigate to="/nurse/dashboard" replace />} />
              </Routes>
            </AppLayout>
          </ProtectedRoute>
        }
      />

      {/* Protected routes - Admin */}
      <Route
        path="/admin/*"
        element={
          <ProtectedRoute allowedRoles={['admin']}>
            <AppLayout>
              <Routes>
                <Route path="dashboard" element={<AdminDashboard />} />
                <Route path="users" element={<AdminUserManagement />} />
                <Route path="staff" element={<AdminStaffManagement />} />
                <Route path="appointments" element={<AdminAppointmentOverview />} />
                <Route path="audit-logs" element={<AdminAuditLogs />} />
                <Route path="settings" element={<AdminSystemSettings />} />
                <Route path="*" element={<Navigate to="/admin/dashboard" replace />} />
              </Routes>
            </AppLayout>
          </ProtectedRoute>
        }
      />

      {/* Catch all - redirect to login or landing */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;