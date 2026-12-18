/** Sidebar navigation component */
import { Link, useLocation } from 'react-router-dom';
import { useState } from 'react';
import {
  LayoutDashboard,
  User,
  Calendar,
  FileText,
  HeartPulse,
  File,
  Bell,
  Users,
  UserPlus,
  Stethoscope,
  ClipboardList,
  Activity,
  Pill,
  Settings,
  Shield,
  BarChart3,
  LogOut,
  ChevronRight,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import { api } from '../../services/api';

const navigation = {
  patient: [
    { name: 'Dashboard', href: '/patient/dashboard', icon: LayoutDashboard },
    { name: 'Appointments', href: '/patient/appointments', icon: Calendar },
    { name: 'Medical Records', href: '/patient/medical-records', icon: FileText },
    { name: 'Health Insights', href: '/patient/health-insights', icon: HeartPulse },
    { name: 'Documents', href: '/patient/documents', icon: File },
    { name: 'Notifications', href: '/patient/notifications', icon: Bell },
    { name: 'Profile', href: '/patient/profile', icon: User },
  ],
  doctor: [
    { name: 'Dashboard', href: '/doctor/dashboard', icon: LayoutDashboard },
    { name: 'Patients', href: '/doctor/patients', icon: Users },
    { name: 'Appointments', href: '/doctor/appointments', icon: Calendar },
    { name: 'Clinical Records', href: '/doctor/clinical-records', icon: FileText },
    { name: 'Clinical Notes', href: '/doctor/clinical-notes', icon: ClipboardList },
  ],
  nurse: [
    { name: 'Dashboard', href: '/nurse/dashboard', icon: LayoutDashboard },
    { name: 'Assigned Patients', href: '/nurse/assigned-patients', icon: Users },
    { name: 'Vital Signs', href: '/nurse/vital-signs', icon: Activity },
    { name: 'Nursing Assessments', href: '/nurse/nursing-assessments', icon: ClipboardList },
    { name: 'Medication Administration', href: '/nurse/medication-administration', icon: Pill },
  ],
  admin: [
    { name: 'Dashboard', href: '/admin/dashboard', icon: LayoutDashboard },
    { name: 'User Management', href: '/admin/users', icon: Users },
    { name: 'Staff Management', href: '/admin/staff', icon: UserPlus },
    { name: 'Appointments', href: '/admin/appointments', icon: Calendar },
    { name: 'Audit Logs', href: '/admin/audit-logs', icon: Shield },
    { name: 'System Settings', href: '/admin/settings', icon: Settings },
  ],
};

export function Sidebar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);

  if (!user) return null;

  const roleNav = navigation[user.role_name?.toLowerCase() as keyof typeof navigation] || [];

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <aside
      className={`sidebar ${collapsed ? 'w-16' : 'w-64'} transition-all duration-300 flex flex-col`}
    >
      <div className="flex-1 flex flex-col overflow-y-auto p-4">
        {/* Navigation */}
        <nav className="flex-1 space-y-1">
          {roleNav.map((item) => {
            const isActive = location.pathname === item.href ||
              (item.href !== '/patient/dashboard' && location.pathname.startsWith(item.href));
            return (
              <Link
                key={item.name}
                to={item.href}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? 'bg-primary-50 text-primary-700'
                    : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                } ${collapsed ? 'justify-center' : ''}`}
                title={collapsed ? item.name : undefined}
                onClick={() => setCollapsed(false)}
              >
                <item.icon className="w-5 h-5 flex-shrink-0" aria-hidden="true" />
                {!collapsed && <span>{item.name}</span>}
              </Link>
            );
          })}
        </nav>

        {/* Collapse/Expand toggle */}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="mt-4 p-2 rounded-lg text-gray-500 hover:bg-gray-100 transition-colors self-center"
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          <ChevronRight
            className={`w-5 h-5 transition-transform duration-200 ${collapsed ? 'rotate-180' : ''}`}
            aria-hidden="true"
          />
        </button>
      </div>

      {/* Footer section */}
      <div className="border-t border-gray-200 p-4">
        <div className={`${collapsed ? 'justify-center' : 'flex items-center gap-3'}`}>
          <div className="w-8 h-8 rounded-full bg-primary-100 flex items-center justify-center flex-shrink-0">
            <User className="w-4 h-4 text-primary-600" />
          </div>
          {!collapsed && (
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">{user.full_name}</p>
              <p className="text-xs text-gray-500 capitalize truncate">{user.role_name}</p>
            </div>
          )}
        </div>
        {!collapsed && (
          <button
            onClick={handleLogout}
            className="mt-3 w-full flex items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-red-50 rounded-lg transition-colors"
          >
            <LogOut className="w-4 h-4" />
            <span>Sign out</span>
          </button>
        )}
      </div>
    </aside>
  );
}