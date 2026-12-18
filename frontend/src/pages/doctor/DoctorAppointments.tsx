/** Doctor Appointments Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO, isToday, isTomorrow, startOfWeek, endOfWeek, addDays } from 'date-fns';
import {
  Calendar,
  Plus,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Clock,
  MapPin,
  User,
  CheckCircle,
  X,
  AlertTriangle,
  MoreVertical,
  LayoutDashboard,
  List,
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
  in_progress: AlertTriangle,
  completed: CheckCircle,
  cancelled: X,
  no_show: AlertTriangle,
  rescheduled: Clock,
};

const viewOptions = [
  { value: 'list', label: 'List', icon: List },
  { value: 'week', label: 'Week', icon: LayoutDashboard },
];

export function DoctorAppointments() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [view, setView] = useState<'list' | 'week'>('list');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [dateFilter, setDateFilter] = useState<'all' | 'today' | 'week' | 'month'>('all');
  const [searchQuery, setSearchQuery] = useState('');

  const { data, isLoading, error } = useQuery({
    queryKey: ['doctorAppointments', page, view, statusFilter, dateFilter, searchQuery],
    queryFn: () => api.getPaginated<Appointment>('/doctors/appointments', {
      page,
      page_size: view === 'list' ? 15 : 50,
      status: statusFilter !== 'all' ? statusFilter : undefined,
      date_range: dateFilter !== 'all' ? dateFilter : undefined,
      search: searchQuery || undefined,
    }),
  });

  const updateStatusMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: AppointmentStatus }) =>
      api.patch(`/appointments/${id}/status`, { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['doctorAppointments'] });
      toast.success('Appointment status updated');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to update status');
    },
  });

  const handleStatusChange = (appointment: Appointment, newStatus: AppointmentStatus) => {
    updateStatusMutation.mutate({ id: appointment.id, status: newStatus });
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <SkeletonCard className="h-12 w-64" />
          <SkeletonCard className="h-10 w-40" />
        </div>
        <div className="card p-4">
          <div className="flex gap-4 mb-4">
            {[1, 2, 3].map((i) => <SkeletonCard key={i} className="w-32 h-10" />)}
          </div>
          {[1, 2, 3, 4, 5].map((i) => <SkeletonCard key={i} />)}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card p-8 text-center">
        <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load appointments</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['doctorAppointments'] })} className="btn-primary">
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

  if (view === 'week') {
    return (
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Weekly Schedule</h1>
            <p className="text-gray-600">View your appointments for the week</p>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex border border-gray-300 rounded-lg overflow-hidden">
              {viewOptions.map((v) => (
                <button
                  key={v.value}
                  onClick={() => setView(v.value as 'list' | 'week')}
                  className={`px-4 py-2 flex items-center gap-2 transition-colors ${
                    view === v.value ? 'bg-primary-600 text-white' : 'text-gray-600 hover:bg-gray-50'
                  }`}
                >
                  <v.icon className="w-4 h-4" />
                  {v.label}
                </button>
              ))}
            </div>
            <Link to="/doctor/appointments/new" className="btn-primary flex items-center gap-2">
              <Plus className="w-4 h-4" />
              New Appointment
            </Link>
          </div>
        </div>

        {/* Week View */}
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="table w-full">
              <thead>
                <tr>
                  <th className="w-32">Time</th>
                  {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((day, i) => (
                    <th key={day} className="text-center">
                      <div className="flex flex-col items-center">
                        <span className="font-medium">{day}</span>
                        <span className="text-sm text-gray-500">
                          {format(addDays(startOfWeek(new Date(), { weekStartsOn: 1 }), i), 'MMM d')}
                        </span>
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {Array.from({ length: 24 }, (_, hour) => (
                  <tr key={hour}>
                    <td className="text-sm text-gray-500 font-medium py-2">
                      {hour.toString().padStart(2, '0')}:00
                    </td>
                    {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((_, dayIndex) => (
                      <td key={dayIndex} className="relative min-h-[80px] border-l border-gray-100 p-1">
                        {appointments
                          .filter(a => {
                            const aptDate = parseISO(a.scheduled_at);
                            const dayStart = addDays(startOfWeek(new Date(), { weekStartsOn: 1 }), dayIndex);
                            const dayEnd = addDays(dayStart, 1);
                            return aptDate >= dayStart && aptDate < dayEnd && aptDate.getHours() === hour;
                          })
                          .map((apt) => (
                            <Link
                              key={apt.id}
                              to={`/doctor/appointments/${apt.id}`}
                              className={`absolute left-1 right-1 mb-1 px-2 py-1 rounded text-xs font-medium truncate ${
                                statusColors[apt.status]
                              }`}
                              style={{ top: `${(aptDate.getMinutes() / 60) * 100}%`, height: `${Math.max(apt.duration_minutes / 60 * 100, 20)}%` }}
                            >
                              {apt.patient?.user?.full_name}
                            </Link>
                          ))}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Appointments</h1>
          <p className="text-gray-600">Manage your appointment schedule</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex border border-gray-300 rounded-lg overflow-hidden">
            {viewOptions.map((v) => (
              <button
                key={v.value}
                onClick={() => setView(v.value as 'list' | 'week')}
                className={`px-4 py-2 flex items-center gap-2 transition-colors ${
                  view === v.value ? 'bg-primary-600 text-white' : 'text-gray-600 hover:bg-gray-50'
                }`}
              >
                <v.icon className="w-4 h-4" />
                {v.label}
              </button>
            ))}
          </div>
          <Link to="/doctor/appointments/new" className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" />
            New Appointment
          </Link>
        </div>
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
              <option value="checked_in">Checked In</option>
              <option value="in_progress">In Progress</option>
              <option value="completed">Completed</option>
              <option value="cancelled">Cancelled</option>
            </select>
            <select
              value={dateFilter}
              onChange={(e) => { setDateFilter(e.target.value as typeof dateFilter); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Dates</option>
              <option value="today">Today</option>
              <option value="week">This Week</option>
              <option value="month">This Month</option>
            </select>
          </div>
        </div>
      </div>

      {/* Appointments List */}
      <div className="space-y-4">
        {appointments.length > 0 ? (
          appointments.map((appointment) => {
            const appointmentDate = parseISO(appointment.scheduled_at);
            const isTodayAppointment = isToday(appointmentDate);
            const isTomorrowAppointment = isTomorrow(appointmentDate);
            const StatusIcon = statusIcons[appointment.status];
            const statusColor = statusColors[appointment.status];

            return (
              <Link
                key={appointment.id}
                to={`/doctor/appointments/${appointment.id}`}
                className="card p-4 hover:bg-gray-50 transition-colors flex flex-col sm:flex-row sm:items-center gap-4"
              >
                <div className="flex items-center gap-4 sm:w-48 flex-shrink-0">
                  <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${statusColor}`}>
                    <StatusIcon className="w-5 h-5" />
                  </div>
                  <div>
                    <p className="font-medium text-gray-900">
                      {isTodayAppointment ? 'Today' : isTomorrowAppointment ? 'Tomorrow' : format(appointmentDate, 'MMM d, yyyy')}
                    </p>
                    <p className="text-sm text-gray-500">{format(appointmentDate, 'h:mm a')}</p>
                  </div>
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between sm:justify-start sm:gap-4 flex-wrap gap-2">
                    <h3 className="font-medium text-gray-900 truncate">
                      {appointment.patient?.user?.full_name || 'Unknown Patient'}
                    </h3>
                    <span className={`text-xs font-medium px-2 py-1 rounded-full ${statusColor}`}>
                      {appointment.status.replace('_', ' ')}
                    </span>
                  </div>
                  <div className="flex flex-wrap items-center gap-4 mt-2 text-sm text-gray-500">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-4 h-4" />
                      {appointment.appointment_type.replace('_', ' ')}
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
                </div>

                <div className="flex items-center gap-2 sm:ml-auto">
                  <select
                    value={appointment.status}
                    onChange={(e) => {
                      e.stopPropagation();
                      handleStatusChange(appointment, e.target.value as AppointmentStatus);
                    }}
                    className={`text-xs font-medium px-2 py-1 rounded-full ${statusColor} border-0 bg-transparent cursor-pointer`}
                  >
                    {[
                      'scheduled',
                      'confirmed',
                      'checked_in',
                      'in_progress',
                      'completed',
                      'cancelled',
                      'no_show',
                    ].map((s) => (
                      <option key={s} value={s}>{s.replace('_', ' ')}</option>
                    ))}
                  </select>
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
              {searchQuery || statusFilter !== 'all' || dateFilter !== 'all'
                ? 'Try adjusting your filters'
                : 'You don\'t have any appointments yet'}
            </p>
            <Link to="/doctor/appointments/new" className="btn-primary inline-flex">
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