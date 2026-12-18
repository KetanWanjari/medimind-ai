/** Admin Dashboard */
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { format } from 'date-fns';
import {
  Users,
  Stethoscope,
  Users as UsersIcon,
  Calendar,
  Shield,
  BarChart3,
  ArrowRight,
  AlertTriangle,
  Activity,
  DollarSign,
  TrendingUp,
  TrendingDown,
} from 'lucide-react';
import { api } from '../../services/api';
import type { DashboardData } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const StatCard = ({
  title,
  value,
  icon: Icon,
  color = 'primary',
  trend,
  link,
}: {
  title: string;
  value: string | number;
  icon: React.ComponentType<{ className?: string }>;
  color?: 'primary' | 'teal' | 'red' | 'green' | 'blue' | 'purple' | 'orange';
  trend?: { value: string; up: boolean };
  link?: string;
}) => {
  const colorClasses = {
    primary: 'bg-primary-100 text-primary-600',
    teal: 'bg-teal-100 text-teal-600',
    red: 'bg-red-100 text-red-600',
    green: 'bg-green-100 text-green-600',
    blue: 'bg-blue-100 text-blue-600',
    purple: 'bg-purple-100 text-purple-600',
    orange: 'bg-orange-100 text-orange-600',
  };

  return (
    <Link to={link} className="card-hover card p-6">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500 mb-1">{title}</p>
          <p className="text-3xl font-bold text-gray-900">{value}</p>
          {trend && (
            <div className="flex items-center gap-1 mt-1">
              {trend.up ? <TrendingUp className="w-4 h-4 text-green-600" /> : <TrendingDown className="w-4 h-4 text-red-600" />}
              <span className={`text-sm font-medium ${trend.up ? 'text-green-600' : 'text-red-600'}`}>
                {trend.value}
              </span>
            </div>
          )}
        </div>
        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${colorClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
      </div>
    </Link>
  );
};

const ActivityItem = ({ activity }: { activity: { type: string; description: string; user: string; timestamp: string; icon: React.ComponentType<{ className?: string }>; color: string } }) => (
  <div className="flex items-start gap-4 p-4 hover:bg-gray-50 rounded-lg">
    <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${activity.color}`}>
      <activity.icon className="w-5 h-5 text-white" />
    </div>
    <div className="flex-1 min-w-0">
      <p className="font-medium text-gray-900">{activity.description}</p>
      <p className="text-sm text-gray-500">{activity.user} • {format(new Date(activity.timestamp), 'MMM d, h:mm a')}</p>
    </div>
    <span className="text-xs px-2 py-1 rounded-full bg-gray-100 text-gray-600">{activity.type}</span>
  </div>
);

export function AdminDashboard() {
  const { data: dashboardData, isLoading, error } = useQuery({
    queryKey: ['adminDashboard'],
    queryFn: () => api.get<DashboardData>('/admin/dashboard'),
  });

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[1, 2, 3, 4].map((i) => <SkeletonCard key={i} />)}
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <SkeletonCard />
          <SkeletonCard />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card p-8 text-center">
        <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load dashboard</h2>
        <button onClick={() => window.location.reload()} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const data = dashboardData!;

  // Mock recent activity for demo
  const recentActivity = [
    { type: 'User', description: 'New patient registered', user: 'System', timestamp: new Date().toISOString(), icon: Users, color: 'bg-primary-100 text-primary-600' },
    { type: 'Appointment', description: 'Appointment scheduled for John Doe', user: 'Dr. Smith', timestamp: new Date(Date.now() - 3600000).toISOString(), icon: Calendar, color: 'bg-teal-100 text-teal-600' },
    { type: 'Security', description: 'Failed login attempt blocked', user: 'Security System', timestamp: new Date(Date.now() - 7200000).toISOString(), icon: Shield, color: 'bg-red-100 text-red-600' },
    { type: 'Record', description: 'Medical record created for Jane Smith', user: 'Dr. Johnson', timestamp: new Date(Date.now() - 10800000).toISOString(), icon: Activity, color: 'bg-blue-100 text-blue-600' },
    { type: 'User', description: 'New doctor account created', user: 'Admin', timestamp: new Date(Date.now() - 14400000).toISOString(), icon: Users, color: 'bg-primary-100 text-primary-600' },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
          <p className="text-gray-600">System overview and management</p>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Users"
          value={data.stats.total_users || 0}
          icon={Users}
          color="primary"
          trend={{ value: '+12%', up: true }}
          link="/admin/users"
        />
        <StatCard
          title="Active Patients"
          value={data.stats.active_patients || 0}
          icon={Activity}
          color="teal"
          trend={{ value: '+5%', up: true }}
          link="/admin/users?role=patient"
        />
        <StatCard
          title="Staff Members"
          value={data.stats.staff_members || 0}
          icon={UsersIcon}
          color="blue"
          link="/admin/staff"
        />
        <StatCard
          title="Appointments Today"
          value={data.stats.appointments_today || 0}
          icon={Calendar}
          color="orange"
          trend={{ value: '+3', up: true }}
          link="/admin/appointments"
        />
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* System Health */}
        <div className="lg:col-span-2 space-y-6">
          {/* Appointments Overview */}
          <div className="card">
            <div className="card-header flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                <Calendar className="w-5 h-5 text-primary-600" />
                Appointments Overview
              </h3>
              <Link to="/admin/appointments" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
                View all <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
            <div className="card-body">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {[
                  { label: 'Scheduled', value: data.stats.appointments_scheduled || 0, color: 'bg-blue-100 text-blue-600' },
                  { label: 'Completed', value: data.stats.appointments_completed || 0, color: 'bg-green-100 text-green-600' },
                  { label: 'Cancelled', value: data.stats.appointments_cancelled || 0, color: 'bg-red-100 text-red-600' },
                  { label: 'No Shows', value: data.stats.appointments_no_show || 0, color: 'bg-yellow-100 text-yellow-600' },
                ].map((item) => (
                  <div key={item.label} className="p-4 rounded-lg text-center" style={{ backgroundColor: item.color.replace('text-', 'bg-').replace('600', '50') }}>
                    <p className="text-3xl font-bold text-gray-900">{item.value}</p>
                    <p className="text-sm text-gray-600">{item.label}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* User Growth Chart */}
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                <BarChart3 className="w-5 h-5 text-teal-600" />
                User Registrations (Last 30 Days)
              </h3>
            </div>
            <div className="card-body">
              <div className="h-64">
                {/* Chart placeholder */}
                <div className="h-full flex items-center justify-center text-gray-500">
                  <BarChart3 className="w-12 h-12" />
                  <p className="ml-4">Chart integration pending</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Quick Stats */}
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                <DollarSign className="w-5 h-5 text-green-600" />
                Revenue Overview
              </h3>
            </div>
            <div className="card-body space-y-4">
              {[
                { label: 'This Month', value: '$45,230', trend: '+12%' },
                { label: 'Last Month', value: '$40,100', trend: '+8%' },
                { label: 'YTD', value: '$380,500', trend: '+15%' },
              ].map((item) => (
                <div key={item.label} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div>
                    <p className="text-sm text-gray-500">{item.label}</p>
                    <p className="text-xl font-bold text-gray-900">{item.value}</p>
                  </div>
                  <span className="text-sm text-green-600 font-medium">{item.trend}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Recent Activity */}
          <div className="card">
            <div className="card-header flex items-center justify-between">
              <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                <Activity className="w-5 h-5 text-primary-600" />
                Recent Activity
              </h3>
              <Link to="/admin/audit-logs" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
                View all <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
            <div className="card-body p-0 space-y-1">
              {recentActivity.map((activity, i) => (
                <ActivityItem key={i} activity={activity} />
              ))}
            </div>
          </div>

          {/* System Alerts */}
          <div className="card border-l-4 border-yellow-500">
            <div className="card-header">
              <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-yellow-600" />
                System Alerts
              </h3>
            </div>
            <div className="card-body space-y-3">
              <div className="p-3 bg-yellow-50 border border-yellow-200 rounded-lg">
                <p className="text-sm text-yellow-800"><strong>License Expiry:</strong> 3 doctor licenses expiring within 30 days</p>
              </div>
              <div className="p-3 bg-blue-50 border border-blue-200 rounded-lg">
                <p className="text-sm text-blue-800"><strong>Storage:</strong> Database at 72% capacity. Consider cleanup.</p>
              </div>
              <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
                <p className="text-sm text-green-800"><strong>Backup:</strong> Last successful backup: 2 hours ago</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}