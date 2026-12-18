/** Nurse Dashboard */
import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { format, parseISO, isToday, isTomorrow } from 'date-fns';
import {
  Users,
  Calendar,
  Activity,
  ClipboardList,
  Pill,
  Plus,
  ArrowRight,
  CheckCircle,
  HeartPulse,
  AlertTriangle,
  Clock,
} from 'lucide-react';
import { api } from '../../services/api';
import type { Appointment, PatientProfile, DashboardData } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const StatCard = ({
  title,
  value,
  icon: Icon,
  color = 'primary',
  link,
}: {
  title: string;
  value: string | number;
  icon: React.ComponentType<{ className?: string }>;
  color?: 'primary' | 'teal' | 'red' | 'green' | 'blue' | 'purple';
  link?: string;
}) => {
  const colorClasses = {
    primary: 'bg-primary-100 text-primary-600',
    teal: 'bg-teal-100 text-teal-600',
    red: 'bg-red-100 text-red-600',
    green: 'bg-green-100 text-green-600',
    blue: 'bg-blue-100 text-blue-600',
    purple: 'bg-purple-100 text-purple-600',
  };

  return (
    <Link to={link} className="card-hover card p-6">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500 mb-1">{title}</p>
          <p className="text-3xl font-bold text-gray-900">{value}</p>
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
    in_progress: AlertTriangle,
    completed: CheckCircle,
    cancelled: AlertTriangle,
    no_show: AlertTriangle,
    rescheduled: Clock,
  };

  const StatusIcon = statusIcons[appointment.status] || Calendar;
  const statusColor = statusColors[appointment.status] || 'bg-gray-100 text-gray-800';

  return (
    <Link to={`/nurse/appointments/${appointment.id}`} className="card p-4 hover:bg-gray-50 transition-colors">
      <div className="flex items-start gap-4">
        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${statusColor}`}>
          <StatusIcon className="w-5 h-5" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between">
            <h4 className="font-medium text-gray-900 truncate">
              {appointment.patient?.user?.full_name || 'Unknown Patient'}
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

const PatientCard = ({ patient }: { patient: PatientProfile }) => {
  return (
    <Link to={`/nurse/patients/${patient.id}`} className="card p-4 hover:bg-gray-50 transition-colors">
      <div className="flex items-center gap-4">
        <div className="w-12 h-12 rounded-full bg-teal-100 flex items-center justify-center">
          <Users className="w-5 h-5 text-teal-600" />
        </div>
        <div className="flex-1 min-w-0">
          <h4 className="font-medium text-gray-900 truncate">{patient.user?.full_name}</h4>
          <p className="text-sm text-gray-500">Patient #{patient.patient_number}</p>
          <div className="flex items-center gap-3 mt-2 text-xs text-gray-500">
            <span>{patient.user?.date_of_birth ? `Age: ${Math.floor((Date.now() - new Date(patient.user.date_of_birth).getTime()) / (365.25 * 24 * 60 * 60 * 1000))}` : ''}</span>
            {patient.blood_type !== 'unknown' && <span>Blood: {patient.blood_type}</span>}
          </div>
        </div>
      </div>
    </Link>
  );
};

export function NurseDashboard() {
  const { data: dashboardData, isLoading, error } = useQuery({
    queryKey: ['nurseDashboard'],
    queryFn: () => api.get<DashboardData>('/nurses/dashboard'),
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

  return (
    <div className="space-y-6">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Assigned Patients"
          value={data.stats.assigned_patients || 0}
          icon={Users}
          color="primary"
          link="/nurse/assigned-patients"
        />
        <StatCard
          title="Today's Appointments"
          value={data.stats.todays_appointments || 0}
          icon={Calendar}
          color="teal"
          link="/nurse/appointments"
        />
        <StatCard
          title="Vitals Due Today"
          value={data.stats.vitals_due_today || 0}
          icon={HeartPulse}
          color="red"
          link="/nurse/vital-signs"
        />
        <StatCard
          title="Meds Due This Shift"
          value={data.stats.meds_due_this_shift || 0}
          icon={Pill}
          color="purple"
          link="/nurse/medication-administration"
        />
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Today's Appointments */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <Calendar className="w-5 h-5 text-primary-600" />
              Today's Appointments
            </h3>
            <Link to="/nurse/appointments" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="card-body p-0">
            {data.todays_appointments?.length > 0 ? (
              <div className="divide-y divide-gray-200">
                {data.todays_appointments.slice(0, 5).map((appointment) => (
                  <AppointmentCard key={appointment.id} appointment={appointment} />
                ))}
              </div>
            ) : (
              <div className="p-8 text-center text-gray-500">
                <Calendar className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                <p>No appointments today</p>
              </div>
            )}
          </div>
        </div>

        {/* Assigned Patients */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <Users className="w-5 h-5 text-teal-600" />
              Assigned Patients
            </h3>
            <Link to="/nurse/assigned-patients" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="card-body p-0">
            {data.assigned_patients?.length > 0 ? (
              <div className="divide-y divide-gray-200">
                {data.assigned_patients.slice(0, 5).map((patient) => (
                  <PatientCard key={patient.id} patient={patient} />
                ))}
              </div>
            ) : (
              <div className="p-8 text-center text-gray-500">
                <Users className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                <p>No assigned patients</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Second Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Vital Signs Due */}
        <div className="card">
          <div className="card-header flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <HeartPulse className="w-5 h-5 text-red-600" />
              Vital Signs Due
            </h3>
            <Link to="/nurse/vital-signs" className="text-sm text-primary-600 hover:text-primary-700 flex items-center gap-1">
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          <div className="card-body p-0">
            {data.vitals_due?.length > 0 ? (
              <div className="divide-y divide-gray-200">
                {data.vitals_due.slice(0, 5).map((vital) => (
                  <div key={vital.id} className="card p-4 hover:bg-gray-50">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="font-medium text-gray-900">{vital.patient?.user?.full_name}</p>
                        <p className="text-sm text-gray-500">Due: {format(parseISO(vital.scheduled_at), 'h:mm a')}</p>
                      </div>
                      <Link to={`/nurse/vital-signs/${vital.id}`} className="btn-primary btn-sm">
                        Record
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="p-8 text-center text-gray-500">
                <HeartPulse className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                <p>No vital signs due</p>
              </div>
            )}
          </div>
        </div>

        {/* Quick Actions */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold text-gray-900">Quick Actions</h3>
          </div>
          <div className="card-body">
            <div className="grid grid-cols-2 gap-4">
              <Link to="/nurse/vital-signs/new" className="card p-6 text-center hover:bg-red-50 border-red-200 transition-colors">
                <HeartPulse className="w-10 h-10 text-red-600 mx-auto mb-3" />
                <h4 className="font-medium text-gray-900">Record Vitals</h4>
                <p className="text-sm text-gray-500 mt-1">Enter vital signs</p>
              </Link>
              <Link to="/nurse/nursing-assessments/new" className="card p-6 text-center hover:bg-teal-50 border-teal-200 transition-colors">
                <ClipboardList className="w-10 h-10 text-teal-600 mx-auto mb-3" />
                <h4 className="font-medium text-gray-900">Nursing Assessment</h4>
                <p className="text-sm text-gray-500 mt-1">Create assessment</p>
              </Link>
              <Link to="/nurse/medication-administration/new" className="card p-6 text-center hover:bg-purple-50 border-purple-200 transition-colors">
                <Pill className="w-10 h-10 text-purple-600 mx-auto mb-3" />
                <h4 className="font-medium text-gray-900">Med Administration</h4>
                <p className="text-sm text-gray-500 mt-1">Record medication</p>
              </Link>
              <Link to="/nurse/assigned-patients" className="card p-6 text-center hover:bg-primary-50 border-primary-200 transition-colors">
                <Users className="w-10 h-10 text-primary-600 mx-auto mb-3" />
                <h4 className="font-medium text-gray-900">View Patients</h4>
                <p className="text-sm text-gray-500 mt-1">Patient overview</p>
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}