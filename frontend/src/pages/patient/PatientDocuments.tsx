/** Patient Documents Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { format, parseISO } from 'date-fns';
import {
  FileText,
  Upload,
  Download,
  Eye,
  Search,
  Filter,
  ChevronLeft,
  ChevronRight,
  X,
  CheckCircle,
  AlertCircle,
  Clock,
  MoreVertical,
  Trash2,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { UploadedDocument, DocumentType, DocumentStatus, PaginatedResponse } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const typeLabels: Record<DocumentType, string> = {
  lab_result: 'Lab Result',
  imaging_report: 'Imaging Report',
  discharge_summary: 'Discharge Summary',
  referral_letter: 'Referral Letter',
  insurance_card: 'Insurance Card',
  consent_form: 'Consent Form',
  advance_directive: 'Advance Directive',
  vaccination_record: 'Vaccination Record',
  prescription: 'Prescription',
  medical_certificate: 'Medical Certificate',
  other: 'Other',
};

const statusColors: Record<DocumentStatus, string> = {
  uploaded: 'bg-gray-100 text-gray-800',
  processing: 'bg-blue-100 text-blue-800',
  processed: 'bg-green-100 text-green-800',
  failed: 'bg-red-100 text-red-800',
  archived: 'bg-gray-100 text-gray-600',
};

const typeIcons: Record<DocumentType, React.ComponentType<{ className?: string }>> = {
  lab_result: FileText,
  imaging_report: FileText,
  discharge_summary: FileText,
  referral_letter: FileText,
  insurance_card: FileText,
  consent_form: FileText,
  advance_directive: FileText,
  vaccination_record: FileText,
  prescription: FileText,
  medical_certificate: FileText,
  other: FileText,
};

export function PatientDocuments() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [searchQuery, setSearchQuery] = useState('');
  const [typeFilter, setTypeFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const { data, isLoading, error } = useQuery({
    queryKey: ['patientDocuments', page, searchQuery, typeFilter, statusFilter],
    queryFn: () => api.getPaginated<UploadedDocument>('/patients/documents', {
      page,
      page_size: 10,
      search: searchQuery || undefined,
      document_type: typeFilter !== 'all' ? typeFilter : undefined,
      status: statusFilter !== 'all' ? statusFilter : undefined,
    }),
  });

  const uploadMutation = useMutation({
    mutationFn: ({ file, onProgress }: { file: File; onProgress?: (progress: number) => void }) =>
      api.uploadFile<UploadedDocument>('/patients/documents/upload', file, onProgress),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['patientDocuments'] });
      toast.success('Document uploaded successfully');
      setIsUploading(false);
      setUploadProgress(0);
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Upload failed');
      setIsUploading(false);
      setUploadProgress(0);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/patients/documents/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['patientDocuments'] });
      toast.success('Document deleted');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to delete document');
    },
  });

  const onDrop = (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;
    const file = acceptedFiles[0];

    // Validate file size (10MB)
    if (file.size > 10 * 1024 * 1024) {
      toast.error('File size must be less than 10MB');
      return;
    }

    // Validate file type
    const allowedTypes = [
      'application/pdf',
      'image/jpeg',
      'image/png',
      'image/tiff',
      'application/dicom',
    ];
    if (!allowedTypes.includes(file.type)) {
      toast.error('File type not allowed. Allowed: PDF, JPEG, PNG, TIFF, DICOM');
      return;
    }

    setIsUploading(true);
    uploadMutation.mutate({
      file,
      onProgress: (progress) => setUploadProgress(progress),
    });
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
      'image/tiff': ['.tiff', '.tif'],
      'application/dicom': ['.dcm', '.dicom'],
    },
    maxFiles: 1,
    disabled: isUploading,
  });

  const handleDelete = (document: UploadedDocument) => {
    if (confirm(`Are you sure you want to delete "${document.original_filename}"?`)) {
      deleteMutation.mutate(document.id);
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
        <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Failed to load documents</h2>
        <button onClick={() => queryClient.invalidateQueries({ queryKey: ['patientDocuments'] })} className="btn-primary">
          Retry
        </button>
      </div>
    );
  }

  const documents = data?.items || [];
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
          <h1 className="text-2xl font-bold text-gray-900">Documents</h1>
          <p className="text-gray-600">Upload and manage your medical documents</p>
        </div>
      </div>

      {/* Upload Zone */}
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center transition-colors ${
          isDragActive ? 'border-primary-500 bg-primary-50' : 'border-gray-300 hover:border-gray-400'
        } ${isUploading ? 'opacity-50 pointer-events-none' : ''}`}
      >
        <input {...getInputProps()} />
        {isUploading ? (
          <div className="space-y-4">
            <Upload className="w-12 h-12 mx-auto text-primary-600 animate-spin" />
            <p className="text-lg font-medium text-gray-900">Uploading... {uploadProgress}%</p>
            <div className="w-64 mx-auto h-2 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-primary-600 transition-all duration-300"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          </div>
        ) : (
          <>
            <Upload className="w-12 h-12 mx-auto text-gray-400 mb-4" />
            <p className="text-lg font-medium text-gray-900 mb-1">
              Drag & drop a document here, or click to browse
            </p>
            <p className="text-sm text-gray-500 mb-4">
              PDF, JPEG, PNG, TIFF, DICOM • Max 10MB
            </p>
            <p className="text-xs text-gray-400">
              Files are encrypted and stored securely. AI processing will extract text and generate summaries.
            </p>
          </>
        )}
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search documents..."
              value={searchQuery}
              onChange={(e) => { setSearchQuery(e.target.value); setPage(1); }}
              className="input pl-10"
            />
          </div>
          <div className="flex items-center gap-3">
            <select
              value={typeFilter}
              onChange={(e) => { setTypeFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Types</option>
              {Object.entries(typeLabels).map(([key, label]) => (
                <option key={key} value={key}>{label}</option>
              ))}
            </select>
            <select
              value={statusFilter}
              onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
              className="input w-auto"
            >
              <option value="all">All Statuses</option>
              <option value="uploaded">Uploaded</option>
              <option value="processing">Processing</option>
              <option value="processed">Processed</option>
              <option value="failed">Failed</option>
            </select>
          </div>
        </div>
      </div>

      {/* Documents List */}
      <div className="space-y-4">
        {documents.length > 0 ? (
          documents.map((document) => {
            const TypeIcon = typeIcons[document.document_type];
            const statusColor = statusColors[document.document_status];

            return (
              <div
                key={document.id}
                className="card p-4 flex flex-col sm:flex-row sm:items-center gap-4"
              >
                <div className="w-12 h-12 rounded-xl bg-teal-100 flex items-center justify-center flex-shrink-0">
                  <TypeIcon className="w-5 h-5 text-teal-600" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between sm:justify-start sm:gap-4 flex-wrap gap-2">
                    <h3 className="font-medium text-gray-900 truncate">{document.original_filename}</h3>
                    <span className={`text-xs font-medium px-2 py-1 rounded-full ${statusColor}`}>
                      {document.status}
                    </span>
                  </div>
                  <div className="flex flex-wrap items-center gap-4 mt-2 text-sm text-gray-500">
                    <span className="flex items-center gap-1">
                      <FileText className="w-4 h-4" />
                      {typeLabels[document.document_type]}
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock className="w-4 h-4" />
                      {format(parseISO(document.created_at), 'MMM d, yyyy')}
                    </span>
                    <span className="flex items-center gap-1">
                      {(document.file_size_bytes / 1024 / 1024).toFixed(2)} MB
                    </span>
                    {document.verified && (
                      <span className="flex items-center gap-1 text-green-600">
                        <CheckCircle className="w-4 h-4" />
                        Verified
                      </span>
                    )}
                    {document.requires_verification && !document.verified && (
                      <span className="flex items-center gap-1 text-yellow-600">
                        <Clock className="w-4 h-4" />
                        Pending verification
                      </span>
                    )}
                  </div>
                  {document.ai_summary && (
                    <p className="text-sm text-gray-600 mt-2 line-clamp-2 bg-gray-50 p-3 rounded">
                      {document.ai_summary}
                    </p>
                  )}
                </div>
                <div className="flex items-center gap-2 sm:ml-auto">
                  <button className="btn-ghost btn-icon" title="View">
                    <Eye className="w-4 h-4" />
                  </button>
                  <button className="btn-ghost btn-icon" title="Download">
                    <Download className="w-4 h-4" />
                  </button>
                  <button
                    onClick={(e) => { e.stopPropagation(); handleDelete(document); }}
                    className="btn-ghost btn-icon text-red-600 hover:bg-red-50"
                    title="Delete"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                  <MoreVertical className="w-5 h-5 text-gray-400" />
                </div>
              </div>
            );
          })
        ) : (
          <div className="card p-12 text-center">
            <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No documents found</h3>
            <p className="text-gray-500 mb-6">
              {searchQuery || typeFilter !== 'all' || statusFilter !== 'all'
                ? 'Try adjusting your filters'
                : 'Upload your first medical document to get started'}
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