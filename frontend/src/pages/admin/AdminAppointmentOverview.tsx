/** Admin Appointment Overview Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO } from 'date-fns';
import {
  Calendar,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Eye,
  Edit2,
  MoreVertical,
  AlertTriangle,
  CheckCircle,
  X,
  Clock,
  Users,
  Stethoscope,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { Appointment, AppointmentStatus, PaginatedResponse } from '../../types';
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

export function AdminAppointmentOverview() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [dateFilter, setDateFilter] = useState<'all' | 'today' | 'week' | 'month'>('all');

  const { data, isLoading, error } = useQuery({
    queryKey: ['adminAppointments', page, searchQuery, statusFilter, dateFilter],
    queryFn: () => api.getPaginated<Appointment>('/admin/appointments', {
      page,
      page_size: 20,
      search: searchQuery || undefined,
      status: statusFilter !== 'all' ? statusFilter : undefined,
      date_range: dateFilter !== 'all' ? dateFilter : undefined,
    }),
  });

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <SkeletonCard className="h-12 w-64" />
        </div>
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="table">
              <thead>
                <tr>
                  <th>Patient</th>
                  <th>Doctor</th>
                  <th>Date/Time</th>
                  <th>Type</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {[1, 2, 3, 4, 5].map((i) => <SkeletonCard key={i} className="h-16" />)}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card p-8 text-center">
        <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load appointments</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['adminAppointments'] })} className="btn-primary">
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
          <h1 className="text-2xl font-bold text-gray-900">Appointment Overview</h1>
          <p className="text-gray-600">View and manage all system appointments</p>
        </div>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {[
          { label: 'Total', value: data?.stats?.total || appointments.length, color: 'bg-primary-100 text-primary-600' },
          { label: 'Scheduled', value: data?.stats?.scheduled || 0, color: 'bg-blue-100 text-blue-600' },
          { label: 'Completed', value: data?.stats?.completed || 0, color: 'bg-green-100 text-green-600' },
          { label: 'Cancelled', value: data?.stats?.cancelled || 0, color: 'bg-red-100 text-red-600' },
        ].map((stat) => (
          <div key={stat.label} className="card p-4">
            <p className="text-sm text-gray-500">{stat.label}</p>
            <p className="text-3xl font-bold text-gray-900">{stat.value}</p>
          </div>
        ))}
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
              <option value="no_show">No Show</option>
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

      {/* Appointments Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Patient</th>
                <th>Doctor</th>
                <th>Date / Time</th>
                <th>Type</th>
                <th>Status</th>
                <th>Location</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {appointments.length > 0 ? (
                appointments.map((appointment) => {
                  const statusColor = statusColors[appointment.status];
                  const appointmentDate = parseISO(appointment.scheduled_at);

                  return (
                    <tr key={appointment.id}>
                      <td>
                        <Link to={`/admin/patients/${appointment.patient_id}`} className="font-medium text-gray-900 hover:text-primary-600">
                          {appointment.patient?.user?.full_name}
                        </Link>
                        <p className="text-sm text-gray-500">#{appointment.patient?.patient_number}</p>
                      </td>
                      <td>
                        <Link to={`/admin/doctors/${appointment.doctor_id}`} className="font-medium text-gray-900 hover:text-primary-600">
                          Dr. {appointment.doctor?.user?.full_name}
                        </Link>
                        <p className="text-sm text-gray-500">{appointment.doctor?.primary_specialization?.replace('_', ' ')}</p>
                      </td>
                      <td className="text-sm text-gray-600">
                        {format(appointmentDate, 'MMM d, yyyy')}<br />
                        {format(appointmentDate, 'h:mm a')} ({appointment.duration_minutes} min)
                      </td>
                      <td>
                        <span className="px-2 py-1 text-xs font-medium bg-gray-100 text-gray-700 rounded">
                          {appointment.appointment_type.replace('_', ' ')}
                        </span>
                      </td>
                      <td>
                        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${statusColor}`}>
                          {appointment.status.replace('_', ' ')}
                        </span>
                      </td>
                      <td className="text-sm text-gray-500">
                        {appointment.location || '—'}
                        {appointment.is_telehealth && <span className="ml-1 text-primary-600">📹</span>}
                      </td>
                      <td>
                        <div className="flex items-center gap-2">
                          <Link to={`/admin/appointments/${appointment.id}`} className="btn-ghost btn-icon" title="View">
                            <Eye className="w-4 h-4" />
                          </Link>
                          <MoreVertical className="w-5 h-5 text-gray-400" />
                        </div>
                      </td>
                    </tr>
                  );
                })
              ) : (
                <tr>
                  <td colSpan={7} className="px-4 py-12 text-center">
                    <Calendar className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">No appointments found</h3>
                    <p className="text-gray-500 mb-4">
                      {searchQuery || statusFilter !== 'all' || dateFilter !== 'all'
                        ? 'Try adjusting your filters'
                        : 'No appointments in the system yet'}
                    </p>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {pagination && pagination.total_pages > 1 && (
          <div className="px-6 py-4 border-t border-gray-200 flex items-center justify-between">
            <span className="text-sm text-gray-600">
              Page {pagination.page} of {pagination.total_pages} ({data?.total} appointments)
            </span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={!pagination.has_prev}
                className="btn-secondary btn-icon"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                onClick={() => setPage(p => p + 1)}
                disabled={!pagination.has_next}
                className="btn-secondary btn-icon"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}