/** Nurse Vital Signs Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO } from 'date-fns';
import {
  Activity,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Plus,
  Eye,
  Edit2,
  MoreVertical,
  HeartPulse,
  AlertTriangle,
  Download,
  Clock,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { VitalSigns, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const vitalFields = [
  { key: 'temperature_celsius', label: 'Temp (°C)', color: '#f59e0b' },
  { key: 'heart_rate_bpm', label: 'HR (bpm)', color: '#ef4444' },
  { key: 'respiratory_rate_bpm', label: 'RR (bpm)', color: '#8b5cf6' },
  { key: 'systolic_bp_mmhg', label: 'Sys BP', color: '#3b82f6' },
  { key: 'diastolic_bp_mmhg', label: 'Dia BP', color: '#06b6d4' },
  { key: 'oxygen_saturation_pct', label: 'O₂ Sat (%)', color: '#14b8a6' },
  { key: 'weight_kg', label: 'Weight (kg)', color: '#8b5cf6' },
  { key: 'pain_scale', label: 'Pain (0-10)', color: '#ec4899' },
];

export function NurseVitalSigns() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [patientFilter, setPatientFilter] = useState('all');
  const [dateRange, setDateRange] = useState<'today' | 'week' | 'month' | 'all'>('today');

  const { data, isLoading, error } = useQuery({
    queryKey: ['nurseVitalSigns', page, searchQuery, patientFilter, dateRange],
    queryFn: () => api.getPaginated<VitalSigns>('/nurses/vital-signs', {
      page,
      page_size: 20,
      search: searchQuery || undefined,
      patient_id: patientFilter !== 'all' ? patientFilter : undefined,
      date_range: dateRange,
    }),
  });

  const { data: patients } = useQuery({
    queryKey: ['nursePatientsForFilter'],
    queryFn: () => api.get<{ id: string; user: { full_name: string }; patient_number: string }[]>('/nurses/assigned-patients/list'),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/nurses/vital-signs/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['nurseVitalSigns'] });
      toast.success('Vital signs entry deleted');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to delete entry');
    },
  });

  const handleDelete = (id: string) => {
    if (confirm('Are you sure you want to delete this vital signs entry?')) {
      deleteMutation.mutate(id);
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
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load vital signs</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['nurseVitalSigns'] })} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const vitals = data?.items || [];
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
            <Activity className="w-6 h-6 text-red-600" />
            Vital Signs
          </h1>
          <p className="text-gray-600">Record and view patient vital signs</p>
        </div>
        <Link to="/nurse/vital-signs/new" className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Record Vitals
        </Link>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search vital signs..."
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

      {/* Vitals Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>Patient</th>
                <th>Date/Time</th>
                {vitalFields.map((field) => (
                  <th key={field.key} className="text-center">
                    <div className="flex items-center justify-center gap-1">
                      <span style={{ color: field.color }}>{field.label}</span>
                    </div>
                  </th>
                ))}
                <th>Recorded By</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {vitals.length > 0 ? (
                vitals.map((vital) => (
                  <tr key={vital.id}>
                    <td>
                      <Link to={`/nurse/patients/${vital.patient_id}`} className="font-medium text-gray-900 hover:text-primary-600">
                        {vital.patient?.user?.full_name}
                      </Link>
                      <p className="text-sm text-gray-500">#{vital.patient?.patient_number}</p>
                    </td>
                    <td className="text-sm text-gray-600">
                      {format(parseISO(vital.recorded_at), 'MMM d, yyyy h:mm a')}
                    </td>
                    {vitalFields.map((field) => (
                      <td key={field.key} className="text-center">
                        {vital[field.key as keyof VitalSigns] !== null && vital[field.key as keyof VitalSigns] !== undefined ? (
                          <span className="font-medium" style={{ color: field.color }}>
                            {field.key === 'systolic_bp_mmhg' && vital.diastolic_bp_mmhg
                              ? `${vital.systolic_bp_mmhg}/${vital.diastolic_bp_mmhg}`
                              : vital[field.key as keyof VitalSigns]}
                          </span>
                        ) : (
                          <span className="text-gray-300">—</span>
                        )}
                      </td>
                    ))}
                    <td className="text-sm text-gray-500">
                      {vital.recorded_by_nurse?.user?.full_name
                        ? `${vital.recorded_by_nurse.user.full_name}`
                        : 'Unknown'}
                    </td>
                    <td>
                      <div className="flex items-center justify-center gap-2">
                        <Link to={`/nurse/vital-signs/${vital.id}`} className="btn-ghost btn-icon" title="View">
                          <Eye className="w-4 h-4" />
                        </Link>
                        <Link to={`/nurse/vital-signs/${vital.id}/edit`} className="btn-ghost btn-icon" title="Edit">
                          <Edit2 className="w-4 h-4" />
                        </Link>
                        <button
                          onClick={() => handleDelete(vital.id)}
                          className="btn-ghost btn-icon text-red-600 hover:bg-red-50"
                          title="Delete"
                        >
                          <MoreVertical className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={vitalFields.length + 4} className="px-4 py-12 text-center">
                    <Activity className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">No vital signs found</h3>
                    <p className="text-gray-500 mb-4">
                      {searchQuery || patientFilter !== 'all' ? 'Try adjusting your filters' : 'No vital signs recorded yet'}
                    </p>
                    <Link to="/nurse/vital-signs/new" className="btn-primary inline-flex">
                      <Plus className="w-4 h-4" />
                      Record First Vitals
                    </Link>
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