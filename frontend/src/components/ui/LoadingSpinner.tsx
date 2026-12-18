/** Loading spinner component */
import { clsx } from 'clsx';

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg' | 'xl';
  className?: string;
  color?: 'primary' | 'teal' | 'white';
}

const sizeClasses = {
  sm: 'h-4 w-4',
  md: 'h-8 w-8',
  lg: 'h-12 w-12',
  xl: 'h-16 w-16',
};

const colorClasses = {
  primary: 'border-primary-600 border-t-transparent',
  teal: 'border-teal-600 border-t-transparent',
  white: 'border-white border-t-transparent',
};

export function LoadingSpinner({ size = 'md', className = '', color = 'primary' }: LoadingSpinnerProps) {
  return (
    <div
      className={clsx(
        'animate-spin rounded-full border-4',
        sizeClasses[size],
        colorClasses[color],
        className
      )}
      role="status"
      aria-label="Loading"
    >
      <span className="sr-only">Loading...</span>
    </div>
  );
}

export function LoadingOverlay({ className = '' }: { className?: string }) {
  return (
    <div
      className={clsx(
        'fixed inset-0 bg-white/80 backdrop-blur-sm flex items-center justify-center z-50',
        className
      )}
      role="status"
      aria-label="Loading"
    >
      <LoadingSpinner size="lg" color="primary" />
    </div>
  );
}

export function LoadingSkeleton({ className = '' }: { className?: string }) {
  return (
    <div className={clsx('animate-pulse bg-gray-200 rounded', className)} />
  );
}

export function SkeletonCard() {
  return (
    <div className="card p-6 space-y-4">
      <div className="flex items-center gap-4">
        <LoadingSkeleton className="h-12 w-12 rounded-full" />
        <div className="space-y-2">
          <LoadingSkeleton className="h-4 w-3/4" />
          <LoadingSkeleton className="h-3 w-1/2" />
        </div>
      </div>
      <div className="grid grid-cols-3 gap-4">
        <LoadingSkeleton className="h-20 rounded-lg" />
        <LoadingSkeleton className="h-20 rounded-lg" />
        <LoadingSkeleton className="h-20 rounded-lg" />
      </div>
      <LoadingSkeleton className="h-32 rounded-lg" />
    </div>
  );
}

export function SkeletonTable(rows = 5) {
  return (
    <div className="card overflow-hidden">
      <div className="table-container">
        <table className="table">
          <thead>
            <tr>
              <th><LoadingSkeleton className="h-4 w-full" /></th>
              <th><LoadingSkeleton className="h-4 w-full" /></th>
              <th><LoadingSkeleton className="h-4 w-full" /></th>
              <th><LoadingSkeleton className="h-4 w-full" /></th>
            </tr>
          </thead>
          <tbody>
            {Array.from({ length: rows }).map((_, i) => (
              <tr key={i}>
                <td><LoadingSkeleton className="h-4 w-full" /></td>
                <td><LoadingSkeleton className="h-4 w-full" /></td>
                <td><LoadingSkeleton className="h-4 w-full" /></td>
                <td><LoadingSkeleton className="h-4 w-full" /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}