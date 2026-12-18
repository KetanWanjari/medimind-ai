/** Doctor Clinical Records Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO } from 'date-fns';
import {
  FileText,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Plus,
  Eye,
  Edit2,
  MoreVertical,
  Stethoscope,
  Calendar,
  AlertTriangle,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { MedicalRecord, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

export function DoctorClinicalRecords() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [recordTypeFilter, setRecordTypeFilter] = useState('all');
  const [patientFilter, setPatientFilter] = useState('all');

  const { data, isLoading, error } = useQuery({
    queryKey: ['doctorClinicalRecords', page, searchQuery, recordTypeFilter, patientFilter],
    queryFn: () => api.getPaginated<MedicalRecord>('/doctors/clinical-records', {
      page,
      page_size: 15,
      search: searchQuery || undefined,
      record_type: recordTypeFilter !== 'all' ? recordTypeFilter : undefined,
      patient_id: patientFilter !== 'all' ? patientFilter : undefined,
    }),
  });

  const { data: patients } = useQuery({
    queryKey: ['doctorPatientsForFilter'],
    queryFn: () => api.get<{ id: string; user: { full_name: string }; patient_number: string }[]>('/doctors/patients/list'),
  });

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
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load records</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['doctorClinicalRecords'] })} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const records = data?.items || [];
  const pagination = data ? {
    page: data.page,
    total_pages: data.total_pages,
    has_next: data.has_next,
    has_prev: data.has_prev,
  } : null;

  const recordTypes = [...new Set(records.map(r => r.record_type))];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Clinical Records</h1>
          <p className="text-gray-600">View and manage clinical records for your patients</p>
        </div>
        <Link to="/doctor/clinical-records/new" className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Create Record
        </Link>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search records..."
              value={searchQuery}
              onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
              className="input pl-10"
            />
          </div>
          <div className="flex items-center gap-3">
            <select
              value={recordTypeFilter}
              onChange={(e) => { setRecordTypeFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Types</option>
              {recordTypes.map((type) => (
                <option key={type} value={type}>{type.replace('_', ' ')}</option>
              ))}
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

      {/* Records List */}
      <div className="space-y-4">
        {records.length > 0 ? (
          records.map((record) => (
            <Link
              key={record.id}
              to={`/doctor/records/${record.id}`}
              className="card p-4 hover:bg-gray-50 transition-colors flex flex-col sm:flex-row sm:items-center gap-4"
            >
              <div className="w-12 h-12 rounded-xl bg-teal-100 flex items-center justify-center flex-shrink-0">
                <FileText className="w-5 h-5 text-teal-600" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between sm:justify-start sm:gap-4 flex-wrap gap-2">
                  <h3 className="font-medium text-gray-900 truncate">{record.title}</h3>
                  <span className="text-xs text-gray-500 px-2 py-1 rounded-full bg-gray-100">
                    {record.record_type.replace('_', ' ')}
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-4 mt-2 text-sm text-gray-500">
                  <span>{format(parseISO(record.created_at), 'MMM d, yyyy')}</span>
                  {record.patient && (
                    <span>{record.patient.user?.full_name} (#{record.patient.patient_number})</span>
                  )}
                  {record.appointment && (
                    <span>Appt: {format(parseISO(record.appointment.scheduled_at), 'MMM d, yyyy')}</span>
                  )}
                </div>
                {record.description && (
                  <p className="text-sm text-gray-600 mt-2 line-clamp-2">{record.description}</p>
                )}
                {record.icd10_codes.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-2">
                    {record.icd10_codes.slice(0, 3).map((code) => (
                      <span key={code} className="text-xs px-2 py-1 rounded bg-gray-100 text-gray-700">{code}</span>
                    ))}
                    {record.icd10_codes.length > 3 && (
                      <span className="text-xs text-gray-500">+{record.icd10_codes.length - 3} more</span>
                    )}
                  </div>
                )}
              </div>
              <div className="flex items-center gap-2 sm:ml-auto">
                <button className="btn-ghost btn-icon" title="View">
                  <Eye className="w-4 h-4" />
                </button>
                <button className="btn-ghost btn-icon" title="Edit">
                  <Edit2 className="w-4 h-4" />
                </button>
                <MoreVertical className="w-5 h-5 text-gray-400" />
              </div>
            </Link>
          ))
        ) : (
          <div className="card p-12 text-center">
            <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No clinical records found</h3>
            <p className="text-gray-500 mb-6">
              {searchQuery || recordTypeFilter !== 'all' || patientFilter !== 'all'
                ? 'Try adjusting your filters'
                : 'You haven\'t created any clinical records yet'}
            </p>
            <Link to="/doctor/clinical-records/new" className="btn-primary inline-flex">
              <Plus className="w-4 h-4" />
              Create Your First Record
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