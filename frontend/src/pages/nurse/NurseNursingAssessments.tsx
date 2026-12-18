/** Nurse Nursing Assessments Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO } from 'date-fns';
import {
  ClipboardList,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Plus,
  Eye,
  Edit2,
  MoreVertical,
  AlertTriangle,
  FileText,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { NursingAssessment, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const statusColors: Record<string, string> = {
  draft: 'bg-gray-100 text-gray-800',
  completed: 'bg-green-100 text-green-800',
  in_progress: 'bg-blue-100 text-blue-800',
  reviewed: 'bg-purple-100 text-purple-800',
};

export function NurseNursingAssessments() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [patientFilter, setPatientFilter] = useState('all');

  const { data, isLoading, error } = useQuery({
    queryKey: ['nurseNursingAssessments', page, searchQuery, statusFilter, patientFilter],
    queryFn: () => api.getPaginated<NursingAssessment>('/nurses/nursing-assessments', {
      page,
      page_size: 15,
      search: searchQuery || undefined,
      status: statusFilter !== 'all' ? statusFilter : undefined,
      patient_id: patientFilter !== 'all' ? patientFilter : undefined,
    }),
  });

  const { data: patients } = useQuery({
    queryKey: ['nursePatientsForFilter'],
    queryFn: () => api.get<{ id: string; user: { full_name: string }; patient_number: string }[]>('/nurses/assigned-patients/list'),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/nurses/nursing-assessments/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['nurseNursingAssessments'] });
      toast.success('Assessment deleted');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to delete assessment');
    },
  });

  const handleDelete = (id: string) => {
    if (confirm('Are you sure you want to delete this assessment?')) {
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
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load assessments</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['nurseNursingAssessments'] })} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const assessments = data?.items || [];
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
            <ClipboardList className="w-6 h-6 text-teal-600" />
            Nursing Assessments
          </h1>
          <p className="text-gray-600">Create and manage nursing assessments</p>
        </div>
        <Link to="/nurse/nursing-assessments/new" className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          New Assessment
        </Link>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search assessments..."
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
              <option value="draft">Draft</option>
              <option value="in_progress">In Progress</option>
              <option value="completed">Completed</option>
              <option value="reviewed">Reviewed</option>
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

      {/* Assessments List */}
      <div className="space-y-4">
        {assessments.length > 0 ? (
          assessments.map((assessment) => (
            <Link
              key={assessment.id}
              to={`/nurse/nursing-assessments/${assessment.id}`}
              className="card p-4 hover:bg-gray-50 transition-colors flex flex-col sm:flex-row sm:items-center gap-4"
            >
              <div className="w-12 h-12 rounded-xl bg-teal-100 flex items-center justify-center flex-shrink-0">
                <ClipboardList className="w-5 h-5 text-teal-600" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between sm:justify-start sm:gap-4 flex-wrap gap-2">
                  <h3 className="font-medium text-gray-900 truncate">{assessment.assessment_type}</h3>
                  <span className={`text-xs font-medium px-2 py-1 rounded-full ${statusColors[assessment.status] || 'bg-gray-100 text-gray-800'}`}>
                    {assessment.status}
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-4 mt-2 text-sm text-gray-500">
                  <span>{format(parseISO(assessment.created_at), 'MMM d, yyyy')}</span>
                  {assessment.patient && (
                    <span>{assessment.patient.user?.full_name} (#{assessment.patient.patient_number})</span>
                  )}
                  {assessment.nurse && (
                    <span>By {assessment.nurse.user?.full_name}</span>
                  )}
                </div>
                {assessment.subjective && (
                  <p className="text-sm text-gray-600 mt-2 line-clamp-2">S: {assessment.subjective}</p>
                )}
              </div>
              <div className="flex items-center gap-2 sm:ml-auto">
                <button className="btn-ghost btn-icon" title="View">
                  <Eye className="w-4 h-4" />
                </button>
                <button className="btn-ghost btn-icon" title="Edit">
                  <Edit2 className="w-4 h-4" />
                </button>
                <button
                  onClick={(e) => { e.preventDefault(); handleDelete(assessment.id); }}
                  className="btn-ghost btn-icon text-red-600 hover:bg-red-50"
                  title="Delete"
                >
                  <MoreVertical className="w-4 h-4" />
                </button>
              </div>
            </Link>
          ))
        ) : (
          <div className="card p-12 text-center">
            <ClipboardList className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No assessments found</h3>
            <p className="text-gray-500 mb-6">
              {searchQuery || statusFilter !== 'all' || patientFilter !== 'all'
                ? 'Try adjusting your filters'
                : 'No nursing assessments created yet'}
            </p>
            <Link to="/nurse/nursing-assessments/new" className="btn-primary inline-flex">
              <Plus className="w-4 h-4" />
              Create First Assessment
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