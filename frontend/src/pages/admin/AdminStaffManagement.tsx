/** Admin Staff Management Page */
import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Search, Stethoscope, UserCheck } from 'lucide-react';
import { api } from '../../services/api';
import { LoadingSpinner } from '../../components/ui/LoadingSpinner';
import type { DoctorProfile, NurseProfile } from '../../types';

export function AdminStaffManagement() {
  const [activeTab, setActiveTab] = useState<'doctors' | 'nurses'>('doctors');
  const [searchQuery, setSearchQuery] = useState('');

  const { data: doctors, isLoading: doctorsLoading } = useQuery({
    queryKey: ['adminDoctors', searchQuery],
    queryFn: () =>
      api.get<DoctorProfile[]>('/admin/doctors', {
        search: searchQuery || undefined,
      }),
    enabled: activeTab === 'doctors',
  });

  const { data: nurses, isLoading: nursesLoading } = useQuery({
    queryKey: ['adminNurses', searchQuery],
    queryFn: () =>
      api.get<NurseProfile[]>('/admin/nurses', {
        search: searchQuery || undefined,
      }),
    enabled: activeTab === 'nurses',
  });

  const isLoading = activeTab === 'doctors' ? doctorsLoading : nursesLoading;
  const staff = activeTab === 'doctors' ? doctors || [] : nurses || [];

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Staff Management</h1>
          <p className="text-gray-600 mt-1">Manage doctors and nursing staff across departments</p>
        </div>
      </div>

      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex gap-2">
          <button
            onClick={() => setActiveTab('doctors')}
            className={`px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 ${
              activeTab === 'doctors'
                ? 'bg-primary-600 text-white'
                : 'bg-white text-gray-700 border border-gray-200 hover:bg-gray-50'
            }`}
          >
            <Stethoscope className="w-4 h-4" />
            Doctors
          </button>
          <button
            onClick={() => setActiveTab('nurses')}
            className={`px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 ${
              activeTab === 'nurses'
                ? 'bg-primary-600 text-white'
                : 'bg-white text-gray-700 border border-gray-200 hover:bg-gray-50'
            }`}
          >
            <UserCheck className="w-4 h-4" />
            Nurses
          </button>
        </div>

        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by name, employee ID..."
            className="input pl-9 w-full"
          />
        </div>
      </div>

      <div className="card overflow-hidden">
        {isLoading ? (
          <div className="p-12 flex justify-center">
            <LoadingSpinner size="lg" />
          </div>
        ) : staff.length === 0 ? (
          <div className="p-12 text-center text-gray-500">
            No {activeTab} found.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Employee ID</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">License</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Department</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {staff.map((member) => (
                  <tr key={member.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                      {member.employee_id}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {member.license_number} ({member.license_state})
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {member.department || 'General'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span
                        className={`px-2 py-1 text-xs font-medium rounded-full ${
                          member.on_leave
                            ? 'bg-yellow-100 text-yellow-800'
                            : member.is_active
                            ? 'bg-green-100 text-green-800'
                            : 'bg-gray-100 text-gray-800'
                        }`}
                      >
                        {member.on_leave ? 'On Leave' : member.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
