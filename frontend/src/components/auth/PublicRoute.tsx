/** Public route component - redirects authenticated users to their dashboard */
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

interface PublicRouteProps {
  children: React.ReactNode;
}

export function PublicRoute({ children }: PublicRouteProps) {
  const { user, isLoading, isAuthenticated } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
      </div>
    );
  }

  if (isAuthenticated && user) {
    // Redirect authenticated users to their dashboard
    const rolePaths: Record<string, string> = {
      patient: '/patient/dashboard',
      doctor: '/doctor/dashboard',
      nurse: '/nurse/dashboard',
      admin: '/admin/dashboard',
    };
    const redirectPath = rolePaths[user.role_name?.toLowerCase() || ''] || '/';
    return <Navigate to={redirectPath} replace />;
  }

  return <>{children}</>;
}