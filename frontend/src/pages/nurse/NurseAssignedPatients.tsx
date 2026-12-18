/** Nurse Assigned Patients Page */
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO } from 'date-fns';
import {
  Users,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  HeartPulse,
  Pill,
  ClipboardList,
  Calendar,
  AlertTriangle,
  Stethoscope,
  Eye,
} from 'lucide-react';
import { api } from '../../services/api';
import type { PatientProfile, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

export function NurseAssignedPatients() {
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');

  const { data, isLoading, error } = useQuery({
    queryKey: ['nurseAssignedPatients', page, searchQuery],
    queryFn: () => api.getPaginated<PatientProfile>('/nurses/assigned-patients', {
      page,
      page_size: 20,
      search: searchQuery || undefined,
    }),
  });

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <SkeletonCard className="h-12 w-64" />
        </div>
        {[1, 2, 3, 4, 5].map((i) => <SkeletonCard key={i} />)}
      </div>
    );
  }

  if (error) {
    return (
      <div className="card p-8 text-center">
        <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load patients</h2>
        <button onClick={() => window.location.reload()} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const patients = data?.items || [];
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
          <h1 className="text-2xl font-bold text-gray-900">Assigned Patients</h1>
          <p className="text-gray-600">View and manage your assigned patients</p>
        </div>
      </div>

      {/* Search */}
      <div className="card p-4">
        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            placeholder="Search patients..."
            value={searchQuery}
            onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
            className="input pl-10 w-full"
          />
        </div>
      </div>

      {/* Patients Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {patients.length > 0 ? (
          patients.map((patient) => (
            <Link
              key={patient.id}
              to={`/nurse/patients/${patient.id}`}
              className="card p-4 hover:bg-gray-50 transition-colors h-full"
            >
              <div className="flex items-start gap-4">
                <div className="w-14 h-14 rounded-full bg-teal-100 flex items-center justify-center flex-shrink-0">
                  <Users className="w-6 h-6 text-teal-600" />
                </div>
                <div className="flex-1 min-w-0">
                  <h3 className="font-medium text-gray-900 truncate">{patient.user?.full_name}</h3>
                  <p className="text-sm text-gray-500">#{patient.patient_number}</p>
                  <div className="flex flex-wrap items-center gap-3 mt-2 text-xs text-gray-500">
                    <span>{patient.user?.date_of_birth ? `Age: ${Math.floor((Date.now() - new Date(patient.user.date_of_birth).getTime()) / (365.25 * 24 * 60 * 60 * 1000))}` : ''}</span>
                    {patient.blood_type !== 'unknown' && <span>Blood: {patient.blood_type}</span>}
                    {patient.user?.gender && <span>{patient.user.gender}</span>}
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-4 border-t border-gray-200 space-y-2">
                <Link to={`/nurse/vital-signs/patient/${patient.id}`} className="flex items-center gap-2 text-sm text-primary-600 hover:text-primary-700">
                  <HeartPulse className="w-4 h-4" />
                  Vital Signs
                </Link>
                <Link to={`/nurse/nursing-assessments/patient/${patient.id}`} className="flex items-center gap-2 text-sm text-teal-600 hover:text-teal-700">
                  <ClipboardList className="w-4 h-4" />
                  Assessments
                </Link>
                <Link to={`/nurse/medication-administration/patient/${patient.id}`} className="flex items-center gap-2 text-sm text-purple-600 hover:text-purple-700">
                  <Pill className="w-4 h-4" />
                  Medications
                </Link>
              </div>
            </Link>
          ))
        ) : (
          <div className="col-span-full card p-12 text-center">
            <Users className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No assigned patients</h3>
            <p className="text-gray-500 mb-6">
              {searchQuery ? 'Try adjusting your search' : 'You don\'t have any assigned patients yet'}
            </p>
          </div>
        )}
      </div>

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
  );
}