/** Patient Appointments Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO, isPast, addDays } from 'date-fns';
import {
  Calendar,
  Plus,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  X,
  Clock,
  MapPin,
  User,
  AlertCircle,
  CheckCircle,
  MoreVertical,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { Appointment, AppointmentStatus, AppointmentType, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const statusColors: Record<AppointmentStatus, string> = {
  scheduled: 'bg-blue-100 text-blue-800',
  confirmed: 'bg-green-100 text-green-800',
  checked_in: 'bg-yellow-100 text-yellow-800',
  in_progress: 'bg-purple-100 text-purple-800',
  completed: 'bg-gray-100 text-gray-800',
  cancelled: 'bg-red-100 text-red-800',
  no_show: 'bg-red-100 text-red-800',
  rescheduled: 'bg-orange-100 text-orange-800',
};

const statusIcons: Record<AppointmentStatus, React.ComponentType<{ className?: string }>> = {
  scheduled: Calendar,
  confirmed: CheckCircle,
  checked_in: Clock,
  in_progress: AlertCircle,
  completed: CheckCircle,
  cancelled: X,
  no_show: AlertCircle,
  rescheduled: Clock,
};

const typeLabels: Record<AppointmentType, string> = {
  consultation: 'Consultation',
  follow_up: 'Follow-up',
  routine_checkup: 'Routine Checkup',
  emergency: 'Emergency',
  telehealth: 'Telehealth',
  procedure: 'Procedure',
  lab_work: 'Lab Work',
  imaging: 'Imaging',
  vaccination: 'Vaccination',
  pre_operative: 'Pre-operative',
  post_operative: 'Post-operative',
};

export function PatientAppointments() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [showCancelled, setShowCancelled] = useState(false);

  const { data, isLoading, error } = useQuery({
    queryKey: ['patientAppointments', page, statusFilter, searchQuery, showCancelled],
    queryFn: () => api.getPaginated<Appointment>('/appointments', {
      page,
      page_size: 10,
      status: statusFilter !== 'all' ? statusFilter : undefined,
      search: searchQuery || undefined,
      include_cancelled: showCancelled,
    }),
  });

  const cancelMutation = useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) =>
      api.patch(`/appointments/${id}/cancel`, { cancellation_reason: reason }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['patientAppointments'] });
      toast.success('Appointment cancelled');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to cancel appointment');
    },
  });

  const handleCancel = (appointment: Appointment) => {
    const reason = prompt('Please provide a reason for cancellation:');
    if (reason) {
      cancelMutation.mutate({ id: appointment.id, reason });
    }
  };

  const canCancel = (appointment: Appointment) => {
    const appointmentDate = parseISO(appointment.scheduled_at);
    return (
      !isPast(appointmentDate) &&
      ['scheduled', 'confirmed'].includes(appointment.status)
    );
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <SkeletonCard className="h-12 w-64" />
          <SkeletonCard className="h-10 w-40" />
        </div>
        {[1, 2, 3, 4, 5].map((i) => <SkeletonCard key={i} />)}
      </div>
    );
  }

  if (error) {
    return (
      <div className="card p-8 text-center">
        <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load appointments</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['patientAppointments'] })} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const appointments = data?.items || [];
  const pagination = data ? {
    page: data.page,
    total_pages: data.total_pages,
    has_next: data.has_next,
    has_prev: data.has_prev,
  } : null;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Appointments</h1>
          <p className="text-gray-600">Manage your upcoming and past appointments</p>
        </div>
        <Link to="/patient/appointments/new" className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Schedule Appointment
        </Link>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search appointments..."
              value={searchQuery}
              onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
              className="input pl-10"
            />
          </div>
          <div className="flex items-center gap-3">
            <select
              value={statusFilter}
              onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Statuses</option>
              <option value="scheduled">Scheduled</option>
              <option value="confirmed">Confirmed</option>
              <option value="completed">Completed</option>
              <option value="cancelled">Cancelled</option>
              <option value="no_show">No Show</option>
            </select>
            <label className="flex items-center gap-2 text-sm text-gray-600">
              <input
                type="checkbox"
                checked={showCancelled}
                onChange={(e) => { setShowCancelled(e.target.checked); setPage(1); }}
                className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
              />
              Show cancelled
            </label>
          </div>
        </div>
      </div>

      {/* Appointments List */}
      <div className="space-y-4">
        {appointments.length > 0 ? (
          appointments.map((appointment) => {
            const appointmentDate = parseISO(appointment.scheduled_at);
            const StatusIcon = statusIcons[appointment.status];
            const statusColor = statusColors[appointment.status];

            return (
              <Link
                key={appointment.id}
                to={`/patient/appointments/${appointment.id}`}
                className="card-hover card p-4 flex flex-col sm:flex-row sm:items-center gap-4 group"
              >
                {/* Status & Date */}
                <div className="flex items-center gap-4 sm:w-48 flex-shrink-0">
                  <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${statusColor}`}>
                    <StatusIcon className="w-5 h-5" />
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">
                      {format(appointmentDate, 'MMM d, yyyy')}
                    </p>
                    <p className="text-sm text-gray-500">
                      {format(appointmentDate, 'h:mm a')}
                    </p>
                  </div>
                </div>

                {/* Details */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between sm:justify-start sm:gap-4 flex-wrap gap-2">
                    <h3 className="font-medium text-gray-900 truncate">
                      {appointment.doctor?.user?.full_name || 'Dr. Unknown'}
                    </h3>
                    <span className={`text-xs font-medium px-2 py-1 rounded-full ${statusColor}`}>
                      {appointment.status.replace('_', ' ')}
                    </span>
                  </div>
                  <div className="flex flex-wrap items-center gap-4 mt-2 text-sm text-gray-500">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-4 h-4" />
                      {typeLabels[appointment.appointment_type]}
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock className="w-4 h-4" />
                      {appointment.duration_minutes} min
                    </span>
                    {appointment.location && (
                      <span className="flex items-center gap-1">
                        <MapPin className="w-4 h-4" />
                        {appointment.location}
                      </span>
                    )}
                    {appointment.is_telehealth && (
                      <span className="flex items-center gap-1 text-primary-600">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                        </svg>
                        Telehealth
                      </span>
                    )}
                  </div>
                  {appointment.chief_complaint && (
                    <p className="text-sm text-gray-600 mt-2 line-clamp-1">{appointment.chief_complaint}</p>
                  )}
                </div>

                {/* Actions */}
                <div className="flex items-center gap-2 sm:ml-auto">
                  {canCancel(appointment) && (
                    <button
                      onClick={(e) => { e.preventDefault(); handleCancel(appointment); }}
                      className="btn-ghost text-red-600 hover:bg-red-50 p-2"
                      title="Cancel appointment"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  )}
                  <MoreVertical className="w-5 h-5 text-gray-400" />
                </div>
              </Link>
            );
          })
        ) : (
          <div className="card p-12 text-center">
            <Calendar className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No appointments found</h3>
            <p className="text-gray-500 mb-6">
              {searchQuery || statusFilter !== 'all' ? 'Try adjusting your filters' : 'You don\'t have any appointments yet'}
            </p>
            <Link to="/patient/appointments/new" className="btn-primary inline-flex">
              <Plus className="w-4 h-4" />
              Schedule Appointment
            </Link>
          </div>
        )}

        {/* Pagination */}
        {pagination && pagination.total_pages > 1 && (
          <div className="flex items-center justify-center gap-2">
            <button
              onClick={() => setPage(p => Math.max(1, p - 1))}
              disabled={!pagination.has_prev}
              className="btn-secondary btn-icon"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <span className="px-4 text-sm text-gray-600">
              Page {pagination.page} of {pagination.total_pages}
            </span>
            <button
              onClick={() => setPage(p => p + 1)}
              disabled={!pagination.has_next}
              className="btn-secondary btn-icon"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
}