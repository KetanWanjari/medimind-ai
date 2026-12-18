/** Doctor Patient Directory Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { format, parseISO } from 'date-fns';
import {
  Users,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  MoreVertical,
  Stethoscope,
  Pill,
  FileText,
  Calendar,
  AlertTriangle,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { PatientProfile, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

export function DoctorPatientDirectory() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState('name');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc');

  const { data, isLoading, error } = useQuery({
    queryKey: ['doctorPatients', page, searchQuery, sortBy, sortOrder],
    queryFn: () => api.getPaginated<PatientProfile>('/doctors/patients', {
      page,
      page_size: 20,
      search: searchQuery || undefined,
      sort_by: sortBy,
      sort_order: sortOrder,
    }),
  });

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <SkeletonCard className="h-12 w-64" />
          <SkeletonCard className="h-10 w-40" />
        </div>
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="table">
              <thead>
                <tr>
                  <th>Patient</th>
                  <th>Age</th>
                  <th>Last Visit</th>
                  <th>Next Appointment</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {[1, 2, 3, 4, 5].map((i) => (
                  <SkeletonCard key={i} className="h-16" />
                ))}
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
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load patients</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['doctorPatients'] })} className="btn-primary">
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

  const sortableColumns = ['name', 'last_visit', 'next_appointment'];

  const handleSort = (column: string) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('asc');
    }
  };

  const getSortIcon = (column: string) => {
    if (sortBy !== column) return (
      <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16V4m0 0L3 8m4-4l4 4M17 8v12m0 0l4-4m-4 4l-4-4" />
      </svg>
    );
    return sortOrder === 'asc' ? (
      <svg className="w-4 h-4 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" />
      </svg>
    ) : (
      <svg className="w-4 h-4 text-primary-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
      </svg>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Patient Directory</h1>
          <p className="text-gray-600">Manage and view your assigned patients</p>
        </div>
        <Link to="/doctor/patients/new" className="btn-primary flex items-center gap-2">
          <Users className="w-4 h-4" />
          Add Patient
        </Link>
      </div>

      {/* Search & Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search patients..."
              value={searchQuery}
              onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
              className="input pl-10"
            />
          </div>
        </div>
      </div>

      {/* Patients Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th className="cursor-pointer" onClick={() => handleSort('name')}>
                  <div className="flex items-center gap-2">
                    Patient
                    {getSortIcon('name')}
                  </div>
                </th>
                <th>Age / Gender</th>
                <th className="cursor-pointer" onClick={() => handleSort('last_visit')}>
                  <div className="flex items-center gap-2">
                    Last Visit
                    {getSortIcon('last_visit')}
                  </div>
                </th>
                <th className="cursor-pointer" onClick={() => handleSort('next_appointment')}>
                  <div className="flex items-center gap-2">
                    Next Appointment
                    {getSortIcon('next_appointment')}
                  </div>
                </th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {patients.length > 0 ? (
                patients.map((patient) => (
                  <tr key={patient.id}>
                    <td>
                      <Link to={`/doctor/patients/${patient.id}`} className="font-medium text-gray-900 hover:text-primary-600">
                        {patient.user?.full_name}
                      </Link>
                      <p className="text-sm text-gray-500">#{patient.patient_number}</p>
                    </td>
                    <td>
                      <div className="text-sm text-gray-600">
                        {patient.user?.date_of_birth ? (
                          <>
                            Age: {Math.floor((Date.now() - new Date(patient.user.date_of_birth).getTime()) / (365.25 * 24 * 60 * 60 * 1000))}
                            <br />
                            {patient.user?.gender || 'Not specified'}
                          </>
                        ) : (
                          'Not available'
                        )}
                      </div>
                    </td>
                    <td className="text-sm text-gray-600">
                      {patient.user?.last_login_at
                        ? format(parseISO(patient.user.last_login_at), 'MMM d, yyyy')
                        : 'Never'}
                    </td>
                    <td className="text-sm text-gray-600">
                      {/* Would need next appointment data */}
                      <span className="text-gray-400">No upcoming</span>
                    </td>
                    <td>
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                        Active
                      </span>
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <Link to={`/doctor/patients/${patient.id}`} className="btn-ghost btn-icon" title="View details">
                          <Stethoscope className="w-4 h-4" />
                        </Link>
                        <Link to={`/doctor/patients/${patient.id}/records/new`} className="btn-ghost btn-icon" title="New record">
                          <FileText className="w-4 h-4" />
                        </Link>
                        <Link to={`/doctor/patients/${patient.id}/appointments/new`} className="btn-ghost btn-icon" title="Schedule appointment">
                          <Calendar className="w-4 h-4" />
                        </Link>
                        <Link to={`/doctor/patients/${patient.id}/prescriptions/new`} className="btn-ghost btn-icon" title="New prescription">
                          <Pill className="w-4 h-4" />
                        </Link>
                      </div>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={6} className="px-4 py-12 text-center">
                    <Users className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">No patients found</h3>
                    <p className="text-gray-500 mb-4">
                      {searchQuery ? 'Try adjusting your search' : 'You don\'t have any assigned patients yet'}
                    </p>
                    {!searchQuery && (
                      <Link to="/doctor/patients/new" className="btn-primary inline-flex">
                        <Users className="w-4 h-4" />
                        Add Your First Patient
                      </Link>
                    )}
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
              Page {pagination.page} of {pagination.total_pages} ({data?.total} patients)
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