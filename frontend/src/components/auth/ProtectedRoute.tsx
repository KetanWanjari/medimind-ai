/** Protected route component with role-based access control */
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { LoadingSpinner } from '../ui/LoadingSpinner';

interface ProtectedRouteProps {
  children: React.ReactNode;
  allowedRoles: string[];
  fallbackPath?: string;
}

export function ProtectedRoute({ children, allowedRoles, fallbackPath = '/login' }: ProtectedRouteProps) {
  const { user, isLoading, isAuthenticated } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  if (!isAuthenticated) {
    // Redirect to login with return URL
    return <Navigate to={fallbackPath} state={{ from: location }} replace />;
  }

  // Check role authorization
  const userRole = user?.role_name?.toLowerCase();
  if (!userRole || !allowedRoles.includes(userRole)) {
    // Redirect to appropriate dashboard based on role
    const rolePaths: Record<string, string> = {
      patient: '/patient/dashboard',
      doctor: '/doctor/dashboard',
      nurse: '/nurse/dashboard',
      admin: '/admin/dashboard',
    };
    const redirectPath = rolePaths[userRole] || fallbackPath;
    return <Navigate to={redirectPath} replace />;
  }

  return <>{children}</>;
}