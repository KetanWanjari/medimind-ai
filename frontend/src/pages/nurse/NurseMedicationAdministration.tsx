/** Nurse Medication Administration Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO } from 'date-fns';
import {
  Pill,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Plus,
  Eye,
  Edit2,
  MoreVertical,
  AlertTriangle,
  CheckCircle,
  X,
  Clock,
  AlertCircle,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { MedicationAdministration, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const statusColors: Record<string, string> = {
  scheduled: 'bg-blue-100 text-blue-800',
  administered: 'bg-green-100 text-green-800',
  missed: 'bg-red-100 text-red-800',
  refused: 'bg-orange-100 text-orange-800',
  held: 'bg-yellow-100 text-yellow-800',
};

const statusIcons: Record<string, React.ComponentType<{ className?: string }>> = {
  scheduled: Clock,
  administered: CheckCircle,
  missed: AlertCircle,
  refused: X,
  held: AlertTriangle,
};

export function NurseMedicationAdministration() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [patientFilter, setPatientFilter] = useState('all');
  const [dateRange, setDateRange] = useState<'today' | 'week' | 'month' | 'all'>('today');

  const { data, isLoading, error } = useQuery({
    queryKey: ['nurseMedicationAdministration', page, searchQuery, statusFilter, patientFilter, dateRange],
    queryFn: () => api.getPaginated<MedicationAdministration>('/nurses/medication-administration', {
      page,
      page_size: 20,
      search: searchQuery || undefined,
      status: statusFilter !== 'all' ? statusFilter : undefined,
      patient_id: patientFilter !== 'all' ? patientFilter : undefined,
      date_range: dateRange,
    }),
  });

  const { data: patients } = useQuery({
    queryKey: ['nursePatientsForFilter'],
    queryFn: () => api.get<{ id: string; user: { full_name: string }; patient_number: string }[]>('/nurses/assigned-patients/list'),
  });

  const administerMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: { administered_at: string; notes?: string; site?: string; method?: string } }) =>
      api.patch(`/nurses/medication-administration/${id}/administer`, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['nurseMedicationAdministration'] });
      toast.success('Medication recorded as administered');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to record administration');
    },
  });

  const holdMutation = useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) =>
      api.patch(`/nurses/medication-administration/${id}/hold`, { hold_reason: reason }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['nurseMedicationAdministration'] });
      toast.success('Medication held');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to hold medication');
    },
  });

  const refuseMutation = useMutation({
    mutationFn: ({ id, reason }: { id: string; reason: string }) =>
      api.patch(`/nurses/medication-administration/${id}/refuse`, { refusal_reason: reason }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['nurseMedicationAdministration'] });
      toast.success('Medication refusal recorded');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to record refusal');
    },
  });

  const handleAdminister = (med: MedicationAdministration) => {
    const notes = prompt('Administration notes (optional):');
    const site = prompt('Administration site (optional):');
    const method = prompt('Administration method (optional):');
    administerMutation.mutate({
      id: med.id,
      data: {
        administered_at: new Date().toISOString(),
        notes,
        site,
        method,
      },
    });
  };

  const handleHold = (med: MedicationAdministration) => {
    const reason = prompt('Reason for holding medication:');
    if (reason) {
      holdMutation.mutate({ id: med.id, reason });
    }
  };

  const handleRefuse = (med: MedicationAdministration) => {
    const reason = prompt('Reason for refusal:');
    if (reason) {
      refuseMutation.mutate({ id: med.id, reason });
    }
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
        <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load medication administration</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['nurseMedicationAdministration'] })} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const medications = data?.items || [];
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
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Pill className="w-6 h-6 text-purple-600" />
            Medication Administration
          </h1>
          <p className="text-gray-600">Record and track medication administration</p>
        </div>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search medications..."
              value={searchQuery}
              onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
              className="input pl-10"
            />
          </div>
          <div className="flex items-center gap-3">
            <select
              value={dateRange}
              onChange={(e) => { setDateRange(e.target.value as typeof dateRange); setPage(1); }}
              className="input w-auto"
            >
              <option value="today">Today</option>
              <option value="week">This Week</option>
              <option value="month">This Month</option>
              <option value="all">All Time</option>
            </select>
            <select
              value={statusFilter}
              onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Statuses</option>
              <option value="scheduled">Scheduled</option>
              <option value="administered">Administered</option>
              <option value="missed">Missed</option>
              <option value="refused">Refused</option>
              <option value="held">Held</option>
            </select>
            <select
              value={patientFilter}
              onChange={(e) => { setPatientFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Patients</option>
              {patients?.map((p) => (
                <option key={p.id} value={p.id}>{p.user.full_name} (#{p.patient_number})</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Medications Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Patient</th>
                <th>Medication</th>
                <th>Dose</th>
                <th>Route</th>
                <th>Scheduled</th>
                <th>Status</th>
                <th>Administered</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {medications.length > 0 ? (
                medications.map((med) => {
                  const StatusIcon = statusIcons[med.status] || Clock;
                  const statusColor = statusColors[med.status] || 'bg-gray-100 text-gray-800';
                  const isOverdue = med.status === 'scheduled' && new Date(med.scheduled_at) < new Date();

                  return (
                    <tr key={med.id} className={isOverdue && med.status === 'scheduled' ? 'bg-red-50' : ''}>
                      <td>
                        <Link to={`/nurse/patients/${med.patient_id}`} className="font-medium text-gray-900 hover:text-primary-600">
                          {med.patient?.user?.full_name}
                        </Link>
                        <p className="text-sm text-gray-500">#{med.patient?.patient_number}</p>
                      </td>
                      <td>
                        <p className="font-medium text-gray-900">{med.medication_name}</p>
                        <p className="text-sm text-gray-500">{med.strength} {med.dosage_form}</p>
                      </td>
                      <td className="text-sm text-gray-600">{med.dose_given}</td>
                      <td className="text-sm text-gray-600">{med.route}</td>
                      <td className="text-sm text-gray-600">
                        {format(parseISO(med.scheduled_at), 'MMM d, h:mm a')}
                        {isOverdue && med.status === 'scheduled' && (
                          <span className="ml-2 text-xs px-1.5 py-0.5 rounded bg-red-100 text-red-700">Overdue</span>
                        )}
                      </td>
                      <td>
                        <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${statusColor}`}>
                          <StatusIcon className="w-3 h-3" />
                          {med.status}
                        </span>
                      </td>
                      <td className="text-sm text-gray-600">
                        {med.administered_at
                          ? format(parseISO(med.administered_at), 'MMM d, h:mm a')
                          : med.status === 'scheduled'
                            ? 'Pending'
                            : '—'}
                      </td>
                      <td>
                        <div className="flex items-center gap-2">
                          {med.status === 'scheduled' && (
                            <>
                              <button
                                onClick={() => handleAdminister(med)}
                                disabled={administerMutation.isPending}
                                className="btn-ghost btn-icon text-green-600 hover:bg-green-50"
                                title="Mark as administered"
                              >
                                <CheckCircle className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() => handleHold(med)}
                                disabled={holdMutation.isPending}
                                className="btn-ghost btn-icon text-yellow-600 hover:bg-yellow-50"
                                title="Hold medication"
                              >
                                <AlertTriangle className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() => handleRefuse(med)}
                                disabled={refuseMutation.isPending}
                                className="btn-ghost btn-icon text-orange-600 hover:bg-orange-50"
                                title="Patient refused"
                              >
                                <X className="w-4 h-4" />
                              </button>
                            </>
                          )}
                          {med.status === 'administered' && (
                            <Link to={`/nurse/medication-administration/${med.id}`} className="btn-ghost btn-icon" title="View details">
                              <Eye className="w-4 h-4" />
                            </Link>
                          )}
                          <MoreVertical className="w-5 h-5 text-gray-400" />
                        </div>
                      </td>
                    </tr>
                  );
                })
              ) : (
                <tr>
                  <td colSpan={8} className="px-4 py-12 text-center">
                    <Pill className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">No medication administrations found</h3>
                    <p className="text-gray-500 mb-4">
                      {searchQuery || statusFilter !== 'all' || patientFilter !== 'all' ? 'Try adjusting your filters' : 'No scheduled medications for this period'}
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
              Page {pagination.page} of {pagination.total_pages}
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