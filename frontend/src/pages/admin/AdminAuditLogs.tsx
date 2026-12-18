/** Admin Audit Logs Page */
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { format, parseISO } from 'date-fns';
import {
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  AlertTriangle,
  CheckCircle,
  X,
  Download,
  Eye,
  Clock,
  User,
  Database,
  Shield,
} from 'lucide-react';
import { api } from '../../services/api';
import type { AuditLog, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const actionIcons: Record<string, React.ComponentType<{ className?: string }>> = {
  login: User,
  logout: User,
  create: Database,
  update: Database,
  delete: X,
  read: Eye,
  register: User,
  verify_email: Shield,
  reset_password: Shield,
  change_password: Shield,
};

const actionColors: Record<string, string> = {
  login: 'bg-green-100 text-green-600',
  logout: 'bg-blue-100 text-blue-600',
  create: 'bg-purple-100 text-purple-600',
  update: 'bg-yellow-100 text-yellow-600',
  delete: 'bg-red-100 text-red-600',
  read: 'bg-gray-100 text-gray-600',
  register: 'bg-primary-100 text-primary-600',
  verify_email: 'bg-teal-100 text-teal-600',
  reset_password: 'bg-orange-100 text-orange-600',
  change_password: 'bg-orange-100 text-orange-600',
};

export function AdminAuditLogs() {
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [actionFilter, setActionFilter] = useState('all');
  const [resourceFilter, setResourceFilter] = useState('all');
  const [successFilter, setSuccessFilter] = useState<'all' | 'success' | 'failed'>('all');
  const [dateRange, setDateRange] = useState<'today' | 'week' | 'month' | 'all'>('all');

  const { data, isLoading, error } = useQuery({
    queryKey: ['adminAuditLogs', page, searchQuery, actionFilter, resourceFilter, successFilter, dateRange],
    queryFn: () => api.getPaginated<AuditLog>('/admin/audit-logs', {
      page,
      page_size: 50,
      search: searchQuery || undefined,
      action: actionFilter !== 'all' ? actionFilter : undefined,
      resource_type: resourceFilter !== 'all' ? resourceFilter : undefined,
      success: successFilter === 'all' ? undefined : successFilter === 'success',
      date_range: dateRange !== 'all' ? dateRange : undefined,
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
                  <th>Time</th>
                  <th>User</th>
                  <th>Action</th>
                  <th>Resource</th>
                  <th>Status</th>
                  <th>IP Address</th>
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
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load audit logs</h2>
        <button onClick={() => window.location.reload()} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const logs = data?.items || [];
  const pagination = data ? {
    page: data.page,
    total_pages: data.total_pages,
    has_next: data.has_next,
    has_prev: data.has_prev,
  } : null;

  // Get unique actions and resources for filters
  const actions = [...new Set(logs.map(l => l.action))];
  const resources = [...new Set(logs.map(l => l.resource_type))];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Audit Logs</h1>
          <p className="text-gray-600">View system activity and security events</p>
        </div>
        <button className="btn-secondary flex items-center gap-2">
          <Download className="w-4 h-4" />
          Export
        </button>
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4 mb-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search logs..."
              value={searchQuery}
              onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
              className="input pl-10"
            />
          </div>
          <div className="flex items-center gap-3 flex-wrap">
            <select
              value={actionFilter}
              onChange={(e) => { setActionFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Actions</option>
              {actions.map((action) => (
                <option key={action} value={action}>{action.replace(/_/g, ' ')}</option>
              ))}
            </select>
            <select
              value={resourceFilter}
              onChange={(e) => { setResourceFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Resources</option>
              {resources.map((resource) => (
                <option key={resource} value={resource}>{resource.replace(/_/g, ' ')}</option>
              ))}
            </select>
            <select
              value={successFilter}
              onChange={(e) => { setSuccessFilter(e.target.value as typeof successFilter); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All</option>
              <option value="success">Success</option>
              <option value="failed">Failed</option>
            </select>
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
          </div>
        </div>
      </div>

      {/* Logs Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="table">
            <thead>
              <tr>
                <th className="w-40">Timestamp</th>
                <th>User</th>
                <th>Action</th>
                <th>Resource</th>
                <th>Details</th>
                <th className="w-24">Status</th>
                <th className="w-40">IP Address</th>
              </tr>
            </thead>
            <tbody>
              {logs.length > 0 ? (
                logs.map((log) => {
                  const ActionIcon = actionIcons[log.action] || Database;
                  const actionColor = actionColors[log.action] || 'bg-gray-100 text-gray-600';
                  const statusColor = log.success ? 'bg-green-100 text-green-600' : 'bg-red-100 text-red-600';

                  return (
                    <tr key={log.id}>
                      <td className="text-sm text-gray-600 font-mono">
                        {format(parseISO(log.created_at), 'MMM d, HH:mm:ss')}
                      </td>
                      <td>
                        {log.user_id ? (
                          <div>
                            <p className="font-medium text-gray-900">{log.user?.full_name || 'Unknown'}</p>
                            <p className="text-xs text-gray-500">{log.user?.email || log.user_id}</p>
                          </div>
                        ) : (
                          <span className="text-gray-500">System</span>
                        )}
                      </td>
                      <td>
                        <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${actionColor}`}>
                          <ActionIcon className="w-3 h-3" />
                          {log.action.replace(/_/g, ' ')}
                        </span>
                      </td>
                      <td className="text-sm text-gray-600">
                        {log.resource_type.replace(/_/g, ' ')}
                        {log.resource_id && (
                          <span className="ml-1 text-xs text-gray-400">#{log.resource_id.slice(0, 8)}</span>
                        )}
                      </td>
                      <td className="text-sm text-gray-500 max-w-xs truncate">
                        {log.description || '—'}
                      </td>
                      <td>
                        <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${statusColor}`}>
                          {log.success ? (
                            <>
                              <CheckCircle className="w-3 h-3" />
                              Success
                            </>
                          ) : (
                            <>
                              <X className="w-3 h-3" />
                              Failed
                            </>
                          )}
                        </span>
                      </td>
                      <td className="text-sm text-gray-500 font-mono">
                        {log.ip_address || '—'}
                      </td>
                    </tr>
                  );
                })
              ) : (
                <tr>
                  <td colSpan={7} className="px-4 py-12 text-center">
                    <Database className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">No audit logs found</h3>
                    <p className="text-gray-500 mb-4">
                      {searchQuery || actionFilter !== 'all' || resourceFilter !== 'all' || successFilter !== 'all'
                        ? 'Try adjusting your filters'
                        : 'No audit logs recorded yet'}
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
              Page {pagination.page} of {pagination.total_pages} ({data?.total} logs)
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