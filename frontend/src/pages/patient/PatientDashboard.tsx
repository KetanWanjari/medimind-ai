/** Patient Dashboard */
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import {
  Calendar,
  FileText,
  HeartPulse,
  Bell,
  Pill,
  ArrowRight,
  Clock,
  AlertTriangle,
  CheckCircle,
  Plus,
} from 'lucide-react';
import { format, formatDistanceToNow, isToday, isTomorrow, parseISO } from 'date-fns';
import { api } from '../../services/api';
import type { Appointment, MedicalRecord, VitalSigns, Notification, DashboardData } from '../../types';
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
  color?: 'primary' | 'teal' | 'red' | 'green';
  trend?: string;
  link?: string;
}) => {
  const colorClasses = {
    primary: 'bg-primary-100 text-primary-600',
    teal: 'bg-teal-100 text-teal-600',
    red: 'bg-red-100 text-red-600',
    green: 'bg-green-100 text-green-600',
  };

  return (
    <Link to={link} className="card-hover card p-6">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500 mb-1">{title}</p>
          <p className="text-3xl font-bold text-gray-900">{value}</p>
          {trend && <p className="text-sm text-green-600 mt-1">{trend}</p>}
        </div>
        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${colorClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
      </div>
    </Link>
  );
};

const AppointmentCard = ({ appointment }: { appointment: Appointment }) => {
  const date = parseISO(appointment.scheduled_at);
  const isTodayAppointment = isToday(date);
  const isTomorrowAppointment = isTomorrow(date);

  const statusColors: Record<string, string> = {
    scheduled: 'bg-blue-100 text-blue-800',
    confirmed: 'bg-green-100 text-green-800',
    checked_in: 'bg-yellow-100 text-yellow-800',
    in_progress: 'bg-purple-100 text-purple-800',
    completed: 'bg-gray-100 text-gray-800',
    cancelled: 'bg-red-100 text-red-800',
    no_show: 'bg-red-100 text-red-800',
    rescheduled: 'bg-orange-100 text-orange-800',
  };

  const statusIcons: Record<string, React.ComponentType<{ className?: string }>> = {
    scheduled: Calendar,
    confirmed: CheckCircle,
    checked_in: Clock,
    in_progress: HeartPulse,
    completed: CheckCircle,
    cancelled: AlertTriangle,
    no_show: AlertTriangle,
    rescheduled: Clock,
  };

  const StatusIcon = statusIcons[appointment.status] || Calendar;
  const statusColor = statusColors[appointment.status] || 'bg-gray-100 text-gray-800';

  return (
    <Link to={`/patient/appointments/${appointment.id}`} className="card p-4 hover:bg-gray-50 transition-colors">
      <div className="flex items-start gap-4">
        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${statusColor}`}>
          <StatusIcon className="w-5 h-5" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between">
            <h4 className="font-medium text-gray-900 truncate">
              {appointment.doctor?.user?.full_name || 'Dr. Unknown'}
            </h4>
            <span className={`text-xs font-medium px-2 py-1 rounded-full ${statusColor}`}>
              {appointment.status.replace('_', ' ')}
            </span>
          </div>
          <p className="text-sm text-gray-500 mt-1">
            {appointment.appointment_type.replace('_', ' ')} • {appointment.duration_minutes} min
          </p>
          <div className="flex items-center gap-4 mt-2 text-sm text-gray-500">
            <span className="flex items-center gap-1">
              <Calendar className="w-4 h-4" />
              {isTodayAppointment ? 'Today' : isTomorrowAppointment ? 'Tomorrow' : format(date, 'MMM d, yyyy')}
            </span>
            <span className="flex items-center gap-1">
              <Clock className="w-4 h-4" />
              {format(date, 'h:mm a')}
            </span>
            {appointment.location && (
              <span className="flex items-center gap-1">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
                {appointment.location}
              </span>
            )}
          </div>
        </div>
      </div>
    </Link>
  );
};

const MedicalRecordCard = ({ record }: { record: MedicalRecord }) => {
  return (
    <Link to={`/patient/medical-records/${record.id}`} className="card p-4 hover:bg-gray-50 transition-colors">
      <div className="flex items-start gap-4">
        <div className="w-12 h-12 rounded-xl bg-teal-100 flex items-center justify-center">
          <FileText className="w-5 h-5 text-teal-600" />
        </div>
        <div className="flex-1 min-w-0">
          <h4 className="font-medium text-gray-900 truncate">{record.title}</h4>
          <p className="text-sm text-gray-500 mt-1">
            {record.record_type} • {format(parseISO(record.created_at), 'MMM d, yyyy')}
          </p>
          {record.doctor && (
            <p className="text-sm text-gray-400 mt-1">Dr. {record.doctor.user?.full_name || 'Unknown'}</p>
          )}
        </div>
      </div>
    </Link>
  );
};

const VitalSignsCard = ({ vitals }: { vitals: VitalSigns }) => {
  return (
    <div className="card p-4">
      <div className="flex items-center justify-between mb-3">
        <h4 className="font-medium text-gray-900">Vital Signs</h4>
        <span className="text-sm text-gray-500">{format(parseISO(vitals.recorded_at), 'MMM d, h:mm a')}</span>
      </div>
      <div className="grid grid-cols-3 gap-4 text-center">
        {vitals.temperature_celsius && (
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="text-2xl font-bold text-gray-900">{vitals.temperature_celsius}°C</p>
            <p className="text-xs text-gray-500">Temperature</p>
          </div>
        )}
        {vitals.heart_rate_bpm && (
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="text-2xl font-bold text-gray-900">{vitals.heart_rate_bpm}</p>
            <p className="text-xs text-gray-500">Heart Rate (bpm)</p>
          </div>
        )}
        {vitals.systolic_bp_mmhg && vitals.diastolic_bp_mmhg && (
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="text-2xl font-bold text-gray-900">{vitals.systolic_bp_mmhg}/{vitals.diastolic_bp_mmhg}</p>
            <p className="text-xs text-gray-500">Blood Pressure</p>
          </div>
        )}
        {vitals.oxygen_saturation_pct && (
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="text-2xl font-bold text-gray-900">{vitals.oxygen_saturation_pct}%</p>
            <p className="text-xs text-gray-500">O₂ Saturation</p>
          </div>
        )}
        {vitals.weight_kg && (
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="text-2xl font-bold text-gray-900">{vitals.weight_kg} kg</p>
            <p className="text-xs text-gray-500">Weight</p>
          </div>
        )}
        {vitals.pain_scale !== undefined && (
          <div className="p-3 bg-gray-50 rounded-lg">
            <p className="text-2xl font-bold text-gray-900">{vitals.pain_scale}/10</p>
            <p className="text-xs text-gray-500">Pain Scale</p>
          </div>
        )}
      </div>
    </div>
  );
};

const NotificationCard = ({ notification }: { notification: Notification }) => {
  const priorityColors: Record<string, string> = {
    low: 'bg-gray-100 text-gray-800',
    normal: 'bg-blue-100 text-blue-800',
    high: 'bg-orange-100 text-orange-800',
    urgent: 'bg-red-100 text-red-800',
  };

  return (
    <div className={`card p-4 ${!notification.is_read ? 'bg-blue-50 border-blue-200' : ''}`}>
      <div className="flex items-start gap-3">
        <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${priorityColors[notification.priority]}`}>
          <Bell className="w-4 h-4" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between">
            <h4 className="font-medium text-gray-900">{notification.title}</h4>
            {!notification.is_read && (
              <span className="w-2 h-2 rounded-full bg-primary-500 flex-shrink-0 mt-1" />
            )}
          </div>
          <p className="text-sm text-gray-600 mt-1">{notification.message}</p>
          <div className="flex items-center gap-3 mt-2 text-xs text-gray-500">
            <span>{formatDistanceToNow(parseISO(notification.created_at), { addSuffix: true })}</span>
            {notification.action_url && (
              <a href={notification.action_url} className="text-primary-600 hover:text-primary-700">
                {notification.action_label || 'View'}
              </a>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export function PatientDashboard() {
  const { data: dashboardData, isLoading, error } = useQuery({
    queryKey: ['patientDashboard'],
    queryFn: () => api.get<DashboardData>('/patients/dashboard'),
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
        <SkeletonCard />
      </div>
    );
  }

  if (error) {
    return (
      <div className="card p-8 text-center">
        <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load dashboard</h2>
        <p className="text-gray-600 mb-4">Unable to fetch your dashboard data. Please try again later.</p>
        <button onClick={() => window.location.reload()} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const data = dashboardData!;

  return (
    <div className="space-y-6">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Appointments"
          value={data.stats.total_appointments}
          icon={Calendar}
          color="primary"
          link="/patient/appointments"
        />
        <StatCard
          title="Upcoming Appointments"
          value={data.stats.upcoming_appointments}
          icon={Clock}
          color="teal"
          trend={data.stats.upcoming_appointments > 0 ? 'You have upcoming visits' : 'No upcoming appointments'}
          link="/patient/appointments"
        />
        <StatCard
          title="Medical Records"
          value={data.stats.recent_medical_records}
          icon={FileText}
          color="green"
          link="/patient/medical-records"
        />
        <StatCard
          title="Unread Notifications"
          value={data.stats.unread_notifications}
          icon={Bell}
          color="red"
          link="/patient/notifications"
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Upcoming Appointments */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Upcoming Appointments</h3>
            <Link to="/patient/appointments" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="card-body p-0">
            {data.upcoming_appointments.length > 0 ? (
              <div className="divide-y divide-gray-200">
                {data.upcoming_appointments.slice(0, 5).map((appointment) => (
                  <AppointmentCard key={appointment.id} appointment={appointment} />
                ))}
              </div>
            ) : (
              <div className="p-8 text-center text-gray-500">
                <Calendar className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                <p>No upcoming appointments</p>
                <Link to="/patient/appointments" className="btn-primary mt-4 inline-flex">
                  <Plus className="w-4 h-4" />
                  Schedule Appointment
                </Link>
              </div>
            )}
          </div>
        </div>

        {/* Recent Medical Records */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Recent Medical Records</h3>
            <Link to="/patient/medical-records" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="card-body p-0">
            {data.recent_medical_records.length > 0 ? (
              <div className="divide-y divide-gray-200">
                {data.recent_medical_records.slice(0, 5).map((record) => (
                  <MedicalRecordCard key={record.id} record={record} />
                ))}
              </div>
            ) : (
              <div className="p-8 text-center text-gray-500">
                <FileText className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                <p>No medical records yet</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Second Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Vital Signs */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Latest Vital Signs</h3>
            <Link to="/patient/health-insights" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View trends <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="card-body p-0">
            {data.recent_vital_signs.length > 0 ? (
              <div className="divide-y divide-gray-200">
                {data.recent_vital_signs.slice(0, 3).map((vitals) => (
                  <VitalSignsCard key={vitals.id} vitals={vitals} />
                ))}
              </div>
            ) : (
              <div className="p-8 text-center text-gray-500">
                <HeartPulse className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                <p>No vital signs recorded yet</p>
              </div>
            )}
          </div>
        </div>

        {/* Notifications */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">Recent Notifications</h3>
            <Link to="/patient/notifications" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="card-body p-0">
            {data.recent_notifications.length > 0 ? (
              <div className="divide-y divide-gray-200">
                {data.recent_notifications.slice(0, 5).map((notification) => (
                  <NotificationCard key={notification.id} notification={notification} />
                ))}
              </div>
            ) : (
              <div className="p-8 text-center text-gray-500">
                <Bell className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                <p>No notifications</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Health Insights / AI Assessments */}
      {data.health_insights && data.health_insights.length > 0 && (
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">AI Health Insights</h3>
            <Link to="/patient/health-insights" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="card-body">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {data.health_insights.slice(0, 3).map((insight) => (
                <div key={insight.id} className="p-4 bg-gray-50 rounded-lg border border-gray-200">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-xs font-medium px-2 py-1 rounded-full bg-primary-100 text-primary-700">
                      {insight.assessment_type.replace('_', ' ')}
                    </span>
                    {insight.risk_category && (
                      <span className={`text-xs font-medium px-2 py-1 rounded-full ${
                        insight.risk_category === 'high' ? 'bg-red-100 text-red-700' :
                        insight.risk_category === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                        'bg-green-100 text-green-700'
                      }`}>
                        {insight.risk_category} risk
                      </span>
                    )}
                  </div>
                  <p className="text-sm text-gray-600 mb-2">
                    {insight.explanation?.summary || 'AI-generated health insight based on your data'}
                  </p>
                  <div className="flex items-center justify-between text-xs text-gray-500">
                    <span>Model: {insight.model_name} v{insight.model_version}</span>
                    <span>Confidence: {Math.round((insight.confidence_score || 0) * 100)}%</span>
                  </div>
                  <p className="text-xs text-gray-400 mt-2">
                    ⚠ This is an AI-generated insight for informational purposes only. Please consult your healthcare provider for medical advice.
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}