/** Patient Notifications Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { format, parseISO, formatDistanceToNow } from 'date-fns';
import {
  Bell,
  CheckCircle,
  Mail,
  Shield,
  Calendar,
  FileText,
  Pill,
  AlertTriangle,
  ChevronLeft,
  ChevronRight,
  X,
  Filter,
  Eye,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { Notification, NotificationType, NotificationPriority, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const typeIcons: Record<NotificationType, React.ComponentType<{ className?: string }>> = {
  appointment_reminder: Calendar,
  appointment_confirmed: CheckCircle,
  appointment_cancelled: X,
  appointment_rescheduled: Calendar,
  lab_result_ready: FileText,
  prescription_ready: Pill,
  prescription_refill: Pill,
  message_received: Mail,
  document_uploaded: FileText,
  document_verified: CheckCircle,
  vital_signs_alert: AlertTriangle,
  follow_up_required: Calendar,
  ai_assessment_ready: Brain,
  system_alert: Shield,
  account_update: Shield,
  password_changed: Shield,
  login_alert: AlertTriangle,
};

const priorityColors: Record<NotificationPriority, string> = {
  low: 'bg-gray-100 text-gray-800 border-gray-200',
  normal: 'bg-blue-100 text-blue-800 border-blue-200',
  high: 'bg-orange-100 text-orange-800 border-orange-200',
  urgent: 'bg-red-100 text-red-800 border-red-200',
};

import { Brain } from 'lucide-react';

export function PatientNotifications() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [typeFilter, setTypeFilter] = useState('all');
  const [priorityFilter, setPriorityFilter] = useState('all');
  const [readFilter, setReadFilter] = useState<'all' | 'read' | 'unread'>('all');

  const { data, isLoading, error } = useQuery({
    queryKey: ['patientNotifications', page, typeFilter, priorityFilter, readFilter],
    queryFn: () => api.getPaginated<Notification>('/patients/notifications', {
      page,
      page_size: 20,
      type: typeFilter !== 'all' ? typeFilter : undefined,
      priority: priorityFilter !== 'all' ? priorityFilter : undefined,
      is_read: readFilter === 'all' ? undefined : readFilter === 'unread' ? false : true,
    }),
  });

  const markReadMutation = useMutation({
    mutationFn: (id: string) => api.patch(`/patients/notifications/${id}/read`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['patientNotifications'] });
    },
  });

  const markAllReadMutation = useMutation({
    mutationFn: () => api.patch('/patients/notifications/read-all'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['patientNotifications'] });
      toast.success('All notifications marked as read');
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/patients/notifications/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['patientNotifications'] });
      toast.success('Notification deleted');
    },
  });

  const handleMarkRead = (notification: Notification) => {
    if (!notification.is_read) {
      markReadMutation.mutate(notification.id);
    }
  };

  const handleDelete = (id: string) => {
    deleteMutation.mutate(id);
  };

  if (isLoading) {
    return (
      <div className="space-y-4">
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
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load notifications</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['patientNotifications'] })} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const notifications = data?.items || [];
  const pagination = data ? {
    page: data.page,
    total_pages: data.total_pages,
    has_next: data.has_next,
    has_prev: data.has_prev,
  } : null;

  const unreadCount = notifications.filter(n => !n.is_read).length;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Bell className="w-6 h-6 text-primary-600" />
            Notifications
            {unreadCount > 0 && (
              <span className="bg-primary-600 text-white text-xs font-medium px-2 py-1 rounded-full">
                {unreadCount}
              </span>
            )}
          </h1>
          <p className="text-gray-600">Stay updated with your health notifications</p>
        </div>
        {unreadCount > 0 && (
          <button
            onClick={() => markAllReadMutation.mutate()}
            disabled={markAllReadMutation.isPending}
            className="btn-secondary flex items-center gap-2"
          >
            <CheckCircle className="w-4 h-4" />
            Mark all as read
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Filter className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <select
              value={readFilter}
              onChange={(e) => { setReadFilter(e.target.value as typeof readFilter); setPage(1); }}
              className="input pl-10"
            >
              <option value="all">All Notifications</option>
              <option value="unread">Unread Only</option>
              <option value="read">Read Only</option>
            </select>
          </div>
          <div className="flex items-center gap-3">
            <select
              value={typeFilter}
              onChange={(e) => { setTypeFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Types</option>
              {Object.keys(typeIcons).map((key) => (
                <option key={key} value={key}>{key.replace(/_/g, ' ')}</option>
              ))}
            </select>
            <select
              value={priorityFilter}
              onChange={(e) => { setPriorityFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Priorities</option>
              <option value="urgent">Urgent</option>
              <option value="high">High</option>
              <option value="normal">Normal</option>
              <option value="low">Low</option>
            </select>
          </div>
        </div>
      </div>

      {/* Notifications List */}
      <div className="space-y-3">
        {notifications.length > 0 ? (
          notifications.map((notification) => {
            const TypeIcon = typeIcons[notification.type];
            const priorityColor = priorityColors[notification.priority];
            const isUrgent = notification.priority === 'urgent' || notification.priority === 'high';

            return (
              <div
                key={notification.id}
                onClick={() => handleMarkRead(notification)}
                className={`card p-4 cursor-pointer transition-colors ${
                  !notification.is_read ? 'bg-blue-50 border-blue-200' : 'hover:bg-gray-50'
                } ${isUrgent ? 'border-l-4 border-red-500' : ''}`}
              >
                <div className="flex items-start gap-4">
                  <div className={`w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0 ${priorityColor}`}>
                    <TypeIcon className="w-5 h-5" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 flex-wrap">
                          <h3 className={`font-medium text-gray-900 ${!notification.is_read ? 'font-semibold' : ''}`}>
                            {notification.title}
                          </h3>
                          {!notification.is_read && (
                            <span className="w-2 h-2 rounded-full bg-primary-500 flex-shrink-0" />
                          )}
                          <span className={`text-xs font-medium px-2 py-1 rounded-full ${priorityColor}`}>
                            {notification.priority}
                          </span>
                          <span className="text-xs text-gray-500 px-2 py-1 rounded-full bg-gray-100">
                            {notification.type.replace(/_/g, ' ')}
                          </span>
                        </div>
                        <p className="text-sm text-gray-600 mt-2">{notification.message}</p>
                      </div>
                      <div className="flex items-center gap-2 text-sm text-gray-500 flex-shrink-0">
                        <span>{formatDistanceToNow(parseISO(notification.created_at), { addSuffix: true })}</span>
                        {notification.action_url && (
                          <a
                            href={notification.action_url}
                            onClick={(e) => e.stopPropagation()}
                            className="text-primary-600 hover:text-primary-700 font-medium"
                          >
                            {notification.action_label || 'View'}
                          </a>
                        )}
                        <button
                          onClick={(e) => { e.stopPropagation(); handleDelete(notification.id); }}
                          className="text-gray-400 hover:text-red-600 p-1"
                          title="Delete"
                        >
                          <X className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                    {notification.related_entity_type && (
                      <p className="text-xs text-gray-400 mt-2">
                        Related: {notification.related_entity_type} ({notification.related_entity_id?.slice(0, 8)})
                      </p>
                    )}
                  </div>
                </div>
              </div>
            );
          })
        ) : (
          <div className="card p-12 text-center">
            <Bell className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No notifications</h3>
            <p className="text-gray-500 mb-6">
              {readFilter === 'unread' ? 'You\'re all caught up!' : 'No notifications found'}
            </p>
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