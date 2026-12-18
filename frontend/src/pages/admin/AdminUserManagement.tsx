/** Admin User Management Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { format, parseISO } from 'date-fns';
import {
  Users,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  Plus,
  Eye,
  Edit2,
  MoreVertical,
  Shield,
  UserCheck,
  UserX,
  AlertTriangle,
  Mail,
  Phone,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { User, UserRole, UserStatus, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const roleColors: Record<UserRole, string> = {
  patient: 'bg-blue-100 text-blue-800',
  doctor: 'bg-green-100 text-green-800',
  nurse: 'bg-teal-100 text-teal-800',
  admin: 'bg-purple-100 text-purple-800',
};

const statusColors: Record<UserStatus, string> = {
  active: 'bg-green-100 text-green-800',
  inactive: 'bg-gray-100 text-gray-800',
  suspended: 'bg-red-100 text-red-800',
  pending_verification: 'bg-yellow-100 text-yellow-800',
};

export function AdminUserManagement() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [roleFilter, setRoleFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');

  const { data, isLoading, error } = useQuery({
    queryKey: ['adminUsers', page, searchQuery, roleFilter, statusFilter],
    queryFn: () => api.getPaginated<User>('/admin/users', {
      page,
      page_size: 20,
      search: searchQuery || undefined,
      role: roleFilter !== 'all' ? roleFilter : undefined,
      status: statusFilter !== 'all' ? statusFilter : undefined,
    }),
  });

  const activateMutation = useMutation({
    mutationFn: (id: string) => api.patch(`/admin/users/${id}/activate`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['adminUsers'] });
      toast.success('User activated');
    },
    onError: (error: Error) => toast.error(error.message || 'Failed to activate user'),
  });

  const deactivateMutation = useMutation({
    mutationFn: (id: string) => api.patch(`/admin/users/${id}/deactivate`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['adminUsers'] });
      toast.success('User deactivated');
    },
    onError: (error: Error) => toast.error(error.message || 'Failed to deactivate user'),
  });

  const suspendMutation = useMutation({
    mutationFn: (id: string) => api.patch(`/admin/users/${id}/suspend`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['adminUsers'] });
      toast.success('User suspended');
    },
    onError: (error: Error) => toast.error(error.message || 'Failed to suspend user'),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/admin/users/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['adminUsers'] });
      toast.success('User deleted');
    },
    onError: (error: Error) => toast.error(error.message || 'Failed to delete user'),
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
                  <th>User</th>
                  <th>Role</th>
                  <th>Status</th>
                  <th>Last Login</th>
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
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load users</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['adminUsers'] })} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const users = data?.items || [];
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
          <h1 className="text-2xl font-bold text-gray-900">User Management</h1>
          <p className="text-gray-600">Manage system users and their access</p>
        </div>
        <Link to="/admin/users/new" className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          Add User
        </Link>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search users..."
              value={searchQuery}
              onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
              className="input pl-10"
            />
          </div>
          <div className="flex items-center gap-3">
            <select
              value={roleFilter}
              onChange={(e) => { setRoleFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Roles</option>
              <option value="patient">Patient</option>
              <option value="doctor">Doctor</option>
              <option value="nurse">Nurse</option>
              <option value="admin">Admin</option>
            </select>
            <select
              value={statusFilter}
              onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Statuses</option>
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
              <option value="suspended">Suspended</option>
              <option value="pending_verification">Pending Verification</option>
            </select>
          </div>
        </div>
      </div>

      {/* Users Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th>User</th>
                <th>Role</th>
                <th>Status</th>
                <th>Email Verified</th>
                <th>Last Login</th>
                <th>Created</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.length > 0 ? (
                users.map((user) => (
                  <tr key={user.id}>
                    <td>
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center">
                          <Users className="w-5 h-5 text-primary-600" />
                        </div>
                        <div>
                          <Link to={`/admin/users/${user.id}`} className="font-medium text-gray-900 hover:text-primary-600">
                            {user.full_name}
                          </Link>
                          <p className="text-sm text-gray-500">@{user.username}</p>
                        </div>
                      </div>
                    </td>
                    <td>
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${roleColors[user.role]}`}>
                        {user.role}
                      </span>
                    </td>
                    <td>
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${statusColors[user.status]}`}>
                        {user.status.replace('_', ' ')}
                      </span>
                    </td>
                    <td>
                      {user.email_verified ? (
                        <span className="inline-flex items-center gap-1 text-green-600">
                          <UserCheck className="w-4 h-4" />
                          Verified
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-yellow-600">
                          <AlertTriangle className="w-4 h-4" />
                          Pending
                        </span>
                      )}
                    </td>
                    <td className="text-sm text-gray-600">
                      {user.last_login_at ? format(parseISO(user.last_login_at), 'MMM d, yyyy h:mm a') : 'Never'}
                    </td>
                    <td className="text-sm text-gray-600">
                      {format(parseISO(user.created_at), 'MMM d, yyyy')}
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <Link to={`/admin/users/${user.id}`} className="btn-ghost btn-icon" title="View">
                          <Eye className="w-4 h-4" />
                        </Link>
                        <Link to={`/admin/users/${user.id}/edit`} className="btn-ghost btn-icon" title="Edit">
                          <Edit2 className="w-4 h-4" />
                        </Link>
                        <div className="relative">
                          <button className="btn-ghost btn-icon" title="More actions">
                            <MoreVertical className="w-4 h-4" />
                          </button>
                          <div className="absolute right-0 mt-1 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-1 z-50 hidden group-hover:block">
                            {user.status !== 'active' && (
                              <button
                                onClick={() => activateMutation.mutate(user.id)}
                                disabled={activateMutation.isPending}
                                className="w-full px-4 py-2 text-left text-sm text-green-600 hover:bg-green-50 flex items-center gap-2"
                              >
                                <UserCheck className="w-4 h-4" />
                                Activate
                              </button>
                            )}
                            {user.status === 'active' && (
                              <button
                                onClick={() => deactivateMutation.mutate(user.id)}
                                disabled={deactivateMutation.isPending}
                                className="w-full px-4 py-2 text-left text-sm text-yellow-600 hover:bg-yellow-50 flex items-center gap-2"
                              >
                                <UserX className="w-4 h-4" />
                                Deactivate
                              </button>
                            )}
                            {user.status !== 'suspended' && (
                              <button
                                onClick={() => suspendMutation.mutate(user.id)}
                                disabled={suspendMutation.isPending}
                                className="w-full px-4 py-2 text-left text-sm text-red-600 hover:bg-red-50 flex items-center gap-2"
                              >
                                <Shield className="w-4 h-4" />
                                Suspend
                              </button>
                            )}
                            <hr className="my-1 border-gray-200" />
                            <button
                              onClick={() => { if (confirm('Delete this user?')) deleteMutation.mutate(user.id); }}
                              disabled={deleteMutation.isPending}
                              className="w-full px-4 py-2 text-left text-sm text-red-600 hover:bg-red-50 flex items-center gap-2"
                            >
                              <AlertTriangle className="w-4 h-4" />
                              Delete
                            </button>
                          </div>
                        </div>
                      </div>
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={7} className="px-4 py-12 text-center">
                    <Users className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">No users found</h3>
                    <p className="text-gray-500 mb-4">
                      {searchQuery || roleFilter !== 'all' || statusFilter !== 'all' ? 'Try adjusting your filters' : 'No users in the system yet'}
                    </p>
                    <Link to="/admin/users/new" className="btn-primary inline-flex">
                      <Plus className="w-4 h-4" />
                      Add First User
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
              Page {pagination.page} of {pagination.total_pages} ({data?.total} users)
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