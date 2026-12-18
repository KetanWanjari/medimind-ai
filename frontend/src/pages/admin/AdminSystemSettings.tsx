/** Admin System Settings Page */
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import {
  Save,
  Shield,
  Bell,
  Database,
  Mail,
  Globe,
  Lock,
  RefreshCw,
  AlertTriangle,
  CheckCircle,
} from 'lucide-react';
import { toast } from 'react-hot-toast';

const settingsSchema = z.object({
  // General
  site_name: z.string().min(1, 'Site name is required'),
  site_url: z.string().url('Valid URL required'),
  timezone: z.string().min(1, 'Timezone is required'),
  language: z.string().min(1, 'Language is required'),
  maintenance_mode: z.boolean(),

  // Security
  session_timeout: z.number().min(5, 'Minimum 5 minutes').max(1440, 'Maximum 24 hours'),
  max_login_attempts: z.number().min(3, 'Minimum 3').max(10, 'Maximum 10'),
  lockout_duration: z.number().min(5, 'Minimum 5 minutes').max(1440, 'Maximum 24 hours'),
  password_min_length: z.number().min(8, 'Minimum 8').max(128, 'Maximum 128'),
  require_2fa: z.boolean(),
  api_rate_limit: z.number().min(10, 'Minimum 10').max(10000, 'Maximum 10000'),

  // Email
  smtp_host: z.string().min(1, 'SMTP host is required'),
  smtp_port: z.number().min(1).max(65535),
  smtp_user: z.string().email('Valid email required'),
  smtp_password: z.string().min(1, 'Password is required'),
  smtp_from_email: z.string().email('Valid email required'),
  smtp_from_name: z.string().min(1, 'From name is required'),
  smtp_use_tls: z.boolean(),

  // Notifications
  email_notifications: z.boolean(),
  sms_notifications: z.boolean(),
  push_notifications: z.boolean(),
  appointment_reminders: z.boolean(),
  lab_result_notifications: z.boolean(),
  prescription_notifications: z.boolean(),

  // Storage
  max_file_size: z.number().min(1, 'Minimum 1 MB').max(100, 'Maximum 100 MB'),
  allowed_file_types: z.string().min(1, 'At least one file type required'),
  storage_retention_days: z.number().min(30, 'Minimum 30 days').max(3650, 'Maximum 10 years'),

  // AI/ML
  ai_enabled: z.boolean(),
  ai_model_version: z.string().min(1, 'Model version required'),
  ai_confidence_threshold: z.number().min(0).max(1),
  ai_require_review: z.boolean(),
});

type SettingsForm = z.infer<typeof settingsSchema>;

const timezones = ['UTC', 'America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles', 'Europe/London', 'Europe/Paris', 'Asia/Tokyo', 'Australia/Sydney'];
const languages = ['en', 'es', 'fr', 'de', 'zh', 'ja', 'pt', 'it'];

export function AdminSystemSettings() {
  const [activeTab, setActiveTab] = useState<'general' | 'security' | 'email' | 'notifications' | 'storage' | 'ai'>('general');
  const [isSaving, setIsSaving] = useState(false);
  const [saved, setSaved] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors, isDirty },
    reset,
  } = useForm<SettingsForm>({
    resolver: zodResolver(settingsSchema),
    defaultValues: {
      site_name: 'MediMind AI',
      site_url: 'https://medimind.ai',
      timezone: 'UTC',
      language: 'en',
      maintenance_mode: false,
      session_timeout: 30,
      max_login_attempts: 5,
      lockout_duration: 15,
      password_min_length: 12,
      require_2fa: false,
      api_rate_limit: 100,
      smtp_host: 'smtp.example.com',
      smtp_port: 587,
      smtp_user: 'noreply@medimind.ai',
      smtp_password: '********',
      smtp_from_email: 'noreply@medimind.ai',
      smtp_from_name: 'MediMind AI',
      smtp_use_tls: true,
      email_notifications: true,
      sms_notifications: false,
      push_notifications: true,
      appointment_reminders: true,
      lab_result_notifications: true,
      prescription_notifications: true,
      max_file_size: 10,
      allowed_file_types: 'pdf,jpg,jpeg,png,tiff,dcm',
      storage_retention_days: 2555,
      ai_enabled: true,
      ai_model_version: '1.0.0',
      ai_confidence_threshold: 0.7,
      ai_require_review: true,
    },
  });

  const onSubmit = async (data: SettingsForm) => {
    setIsSaving(true);
    try {
      // In a real app, this would call the API
      // await api.patch('/admin/settings', data);
      await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate API call
      toast.success('Settings saved successfully');
      setSaved(activeTab);
      setTimeout(() => setSaved(null), 3000);
      reset(data);
    } catch (error) {
      toast.error('Failed to save settings');
    } finally {
      setIsSaving(false);
    }
  };

  const tabs = [
    { id: 'general', label: 'General', icon: Globe },
    { id: 'security', label: 'Security', icon: Shield },
    { id: 'email', label: 'Email', icon: Mail },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'storage', label: 'Storage', icon: Database },
    { id: 'ai', label: 'AI/ML', icon: RefreshCw },
  ];

  const renderTabContent = () => {
    switch (activeTab) {
      case 'general':
        return (
          <div className="space-y-6">
            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Globe className="w-5 h-5 text-primary-600" />
                General Settings
              </h3>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="site_name" className="label">Site Name</label>
                  <input id="site_name" {...register('site_name')} className={`input ${errors.site_name ? 'input-error' : ''}`} />
                  {errors.site_name && <p className="form-error">{errors.site_name.message}</p>}
                </div>
                <div>
                  <label htmlFor="site_url" className="label">Site URL</label>
                  <input id="site_url" type="url" {...register('site_url')} className={`input ${errors.site_url ? 'input-error' : ''}`} />
                  {errors.site_url && <p className="form-error">{errors.site_url.message}</p>}
                </div>
                <div>
                  <label htmlFor="timezone" className="label">Default Timezone</label>
                  <select id="timezone" {...register('timezone')} className={`input ${errors.timezone ? 'input-error' : ''}`}>
                    {timezones.map(tz => <option key={tz} value={tz}>{tz}</option>)}
                  </select>
                </div>
                <div>
                  <label htmlFor="language" className="label">Default Language</label>
                  <select id="language" {...register('language')} className={`input ${errors.language ? 'input-error' : ''}`}>
                    {languages.map(lang => <option key={lang} value={lang}>{lang.toUpperCase()}</option>)}
                  </select>
                </div>
                <div className="sm:col-span-2">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input type="checkbox" {...register('maintenance_mode')} className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500" />
                    <span className="text-sm text-gray-700">Maintenance Mode</span>
                  </label>
                  <p className="form-hint ml-6">Enable to put the site in maintenance mode (admins only)</p>
                </div>
              </div>
            </div>
          </div>
        );

      case 'security':
        return (
          <div className="space-y-6">
            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Shield className="w-5 h-5 text-primary-600" />
                Security Settings
              </h3>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
                <div>
                  <label htmlFor="session_timeout" className="label">Session Timeout (minutes)</label>
                  <input id="session_timeout" type="number" {...register('session_timeout', { valueAsNumber: true })} className={`input ${errors.session_timeout ? 'input-error' : ''}`} min="5" max="1440" />
                  {errors.session_timeout && <p className="form-error">{errors.session_timeout.message}</p>}
                </div>
                <div>
                  <label htmlFor="max_login_attempts" className="label">Max Login Attempts</label>
                  <input id="max_login_attempts" type="number" {...register('max_login_attempts', { valueAsNumber: true })} className={`input ${errors.max_login_attempts ? 'input-error' : ''}`} min="3" max="10" />
                  {errors.max_login_attempts && <p className="form-error">{errors.max_login_attempts.message}</p>}
                </div>
                <div>
                  <label htmlFor="lockout_duration" className="label">Lockout Duration (minutes)</label>
                  <input id="lockout_duration" type="number" {...register('lockout_duration', { valueAsNumber: true })} className={`input ${errors.lockout_duration ? 'input-error' : ''}`} min="5" max="1440" />
                  {errors.lockout_duration && <p className="form-error">{errors.lockout_duration.message}</p>}
                </div>
                <div>
                  <label htmlFor="password_min_length" className="label">Min Password Length</label>
                  <input id="password_min_length" type="number" {...register('password_min_length', { valueAsNumber: true })} className={`input ${errors.password_min_length ? 'input-error' : ''}`} min="8" max="128" />
                  {errors.password_min_length && <p className="form-error">{errors.password_min_length.message}</p>}
                </div>
                <div>
                  <label htmlFor="api_rate_limit" className="label">API Rate Limit (req/min)</label>
                  <input id="api_rate_limit" type="number" {...register('api_rate_limit', { valueAsNumber: true })} className={`input ${errors.api_rate_limit ? 'input-error' : ''}`} min="10" max="10000" />
                  {errors.api_rate_limit && <p className="form-error">{errors.api_rate_limit.message}</p>}
                </div>
                <div className="flex items-center">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input type="checkbox" {...register('require_2fa')} className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500" />
                    <span className="text-sm text-gray-700">Require 2FA for all users</span>
                  </label>
                </div>
              </div>
            </div>

            <div className="card p-6 border-l-4 border-yellow-500">
              <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-yellow-600" />
                Security Notes
              </h4>
              <ul className="space-y-1 text-sm text-gray-600">
                <li>• Argon2id password hashing is used by default</li>
                <li>• JWT tokens expire in 15 minutes (access) / 7 days (refresh)</li>
                <li>• Rate limiting: 100 requests per minute per IP</li>
                <li>• Audit logging enabled for all sensitive operations</li>
              </ul>
            </div>
          </div>
        );

      case 'email':
        return (
          <div className="space-y-6">
            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Mail className="w-5 h-5 text-primary-600" />
                SMTP Configuration
              </h3>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="smtp_host" className="label">SMTP Host</label>
                  <input id="smtp_host" {...register('smtp_host')} className={`input ${errors.smtp_host ? 'input-error' : ''}`} />
                  {errors.smtp_host && <p className="form-error">{errors.smtp_host.message}</p>}
                </div>
                <div>
                  <label htmlFor="smtp_port" className="label">SMTP Port</label>
                  <input id="smtp_port" type="number" {...register('smtp_port', { valueAsNumber: true })} className={`input ${errors.smtp_port ? 'input-error' : ''}`} min="1" max="65535" />
                  {errors.smtp_port && <p className="form-error">{errors.smtp_port.message}</p>}
                </div>
                <div>
                  <label htmlFor="smtp_user" className="label">SMTP Username</label>
                  <input id="smtp_user" type="email" {...register('smtp_user')} className={`input ${errors.smtp_user ? 'input-error' : ''}`} />
                  {errors.smtp_user && <p className="form-error">{errors.smtp_user.message}</p>}
                </div>
                <div>
                  <label htmlFor="smtp_password" className="label">SMTP Password</label>
                  <input id="smtp_password" type="password" {...register('smtp_password')} className={`input ${errors.smtp_password ? 'input-error' : ''}`} />
                  {errors.smtp_password && <p className="form-error">{errors.smtp_password.message}</p>}
                  <p className="form-hint">Leave as ******** to keep current password</p>
                </div>
                <div>
                  <label htmlFor="smtp_from_email" className="label">From Email</label>
                  <input id="smtp_from_email" type="email" {...register('smtp_from_email')} className={`input ${errors.smtp_from_email ? 'input-error' : ''}`} />
                  {errors.smtp_from_email && <p className="form-error">{errors.smtp_from_email.message}</p>}
                </div>
                <div>
                  <label htmlFor="smtp_from_name" className="label">From Name</label>
                  <input id="smtp_from_name" {...register('smtp_from_name')} className={`input ${errors.smtp_from_name ? 'input-error' : ''}`} />
                  {errors.smtp_from_name && <p className="form-error">{errors.smtp_from_name.message}</p>}
                </div>
                <div className="flex items-center">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input type="checkbox" {...register('smtp_use_tls')} className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500" />
                    <span className="text-sm text-gray-700">Use TLS</span>
                  </label>
                </div>
              </div>
            </div>

            <div className="card p-6">
              <button
                type="button"
                className="btn-secondary flex items-center gap-2"
                onClick={() => toast.success('Test email sent! (Simulated)')}
              >
                <Mail className="w-4 h-4" />
                Send Test Email
              </button>
            </div>
          </div>
        );

      case 'notifications':
        return (
          <div className="space-y-6">
            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Bell className="w-5 h-5 text-primary-600" />
                Notification Channels
              </h3>
              <div className="space-y-4">
                {[
                  { key: 'email_notifications', label: 'Email Notifications', desc: 'Send notifications via email' },
                  { key: 'sms_notifications', label: 'SMS Notifications', desc: 'Send notifications via SMS (requires Twilio)' },
                  { key: 'push_notifications', label: 'Push Notifications', desc: 'Send push notifications to mobile app' },
                ].map((item) => (
                  <label key={item.key} className="flex items-start gap-4 p-4 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50">
                    <input type="checkbox" {...register(item.key as keyof SettingsForm)} className="w-4 h-4 mt-0.5 text-primary-600 border-gray-300 rounded focus:ring-primary-500" />
                    <div>
                      <p className="font-medium text-gray-900">{item.label}</p>
                      <p className="text-sm text-gray-500">{item.desc}</p>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Bell className="w-5 h-5 text-primary-600" />
                Notification Types
              </h3>
              <div className="space-y-4">
                {[
                  { key: 'appointment_reminders', label: 'Appointment Reminders', desc: 'Remind patients of upcoming appointments' },
                  { key: 'lab_result_notifications', label: 'Lab Result Notifications', desc: 'Notify when lab results are ready' },
                  { key: 'prescription_notifications', label: 'Prescription Notifications', desc: 'Notify when prescriptions are ready or need refill' },
                ].map((item) => (
                  <label key={item.key} className="flex items-start gap-4 p-4 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50">
                    <input type="checkbox" {...register(item.key as keyof SettingsForm)} className="w-4 h-4 mt-0.5 text-primary-600 border-gray-300 rounded focus:ring-primary-500" />
                    <div>
                      <p className="font-medium text-gray-900">{item.label}</p>
                      <p className="text-sm text-gray-500">{item.desc}</p>
                    </div>
                  </label>
                ))}
              </div>
            </div>
          </div>
        );

      case 'storage':
        return (
          <div className="space-y-6">
            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <Database className="w-5 h-5 text-primary-600" />
                File Upload Settings
              </h3>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="max_file_size" className="label">Max File Size (MB)</label>
                  <input id="max_file_size" type="number" {...register('max_file_size', { valueAsNumber: true })} className={`input ${errors.max_file_size ? 'input-error' : ''}`} min="1" max="100" />
                  {errors.max_file_size && <p className="form-error">{errors.max_file_size.message}</p>}
                </div>
                <div>
                  <label htmlFor="allowed_file_types" className="label">Allowed File Types</label>
                  <input id="allowed_file_types" {...register('allowed_file_types')} className={`input ${errors.allowed_file_types ? 'input-error' : ''}`} placeholder="pdf,jpg,jpeg,png,tiff,dcm" />
                  {errors.allowed_file_types && <p className="form-error">{errors.allowed_file_types.message}</p>}
                  <p className="form-hint">Comma-separated list of extensions</p>
                </div>
                <div>
                  <label htmlFor="storage_retention_days" className="label">Storage Retention (days)</label>
                  <input id="storage_retention_days" type="number" {...register('storage_retention_days', { valueAsNumber: true })} className={`input ${errors.storage_retention_days ? 'input-error' : ''}`} min="30" max="3650" />
                  {errors.storage_retention_days && <p className="form-error">{errors.storage_retention_days.message}</p>}
                </div>
              </div>
            </div>

            <div className="card p-6 border-l-4 border-blue-500">
              <h4 className="font-medium text-gray-900 mb-2">Current Storage Usage</h4>
              <div className="grid grid-cols-3 gap-4 text-center">
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-2xl font-bold text-gray-900">2.4 GB</p>
                  <p className="text-sm text-gray-500">Used</p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-2xl font-bold text-gray-900">47.6 GB</p>
                  <p className="text-sm text-gray-500">Available</p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-2xl font-bold text-gray-900">4.8%</p>
                  <p className="text-sm text-gray-500">Utilization</p>
                </div>
              </div>
            </div>
          </div>
        );

      case 'ai':
        return (
          <div className="space-y-6">
            <div className="card p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <RefreshCw className="w-5 h-5 text-primary-600" />
                AI/ML Configuration
              </h3>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="ai_model_version" className="label">Model Version</label>
                  <input id="ai_model_version" {...register('ai_model_version')} className={`input ${errors.ai_model_version ? 'input-error' : ''}`} />
                  {errors.ai_model_version && <p className="form-error">{errors.ai_model_version.message}</p>}
                </div>
                <div>
                  <label htmlFor="ai_confidence_threshold" className="label">Confidence Threshold</label>
                  <input id="ai_confidence_threshold" type="number" step="0.01" {...register('ai_confidence_threshold', { valueAsNumber: true })} className={`input ${errors.ai_confidence_threshold ? 'input-error' : ''}`} min="0" max="1" />
                  {errors.ai_confidence_threshold && <p className="form-error">{errors.ai_confidence_threshold.message}</p>}
                </div>
                <div className="flex items-center">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input type="checkbox" {...register('ai_enabled')} className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500" />
                    <span className="text-sm text-gray-700">Enable AI Features</span>
                  </label>
                </div>
                <div className="flex items-center">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input type="checkbox" {...register('ai_require_review')} className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500" />
                    <span className="text-sm text-gray-700">Require Clinical Review</span>
                  </label>
                </div>
              </div>
            </div>

            <div className="card p-6 border-l-4 border-yellow-500">
              <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-yellow-600" />
                AI Safety & Compliance
              </h4>
              <ul className="space-y-2 text-sm text-gray-600">
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0 mt-0.5" />
                  <span>All AI outputs include medical disclaimers</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0 mt-0.5" />
                  <span>Clinical review required for risk assessments</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0 mt-0.5" />
                  <span>Models marked as "research only" - not for clinical diagnosis</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0 mt-0.5" />
                  <span>Explainable AI: feature contributions shown for all predictions</span>
                </li>
                <li className="flex items-start gap-2">
                  <CheckCircle className="w-4 h-4 text-green-500 flex-shrink-0 mt-0.5" />
                  <span>Audit logging for all AI model invocations</span>
                </li>
              </ul>
            </div>

            <div className="card p-6">
              <h4 className="font-medium text-gray-900 mb-4">Model Management</h4>
              <div className="overflow-x-auto">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>Version</th>
                      <th>Type</th>
                      <th>Status</th>
                      <th>Accuracy</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td>Health Risk Assessment</td>
                      <td>1.0.0</td>
                      <td>Classification</td>
                      <td><span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-700">Active</span></td>
                      <td>87.3%</td>
                      <td><button className="btn-ghost btn-icon text-primary-600" title="View details"><RefreshCw className="w-4 h-4" /></button></td>
                    </tr>
                    <tr>
                      <td>Health Insights</td>
                      <td>1.0.0</td>
                      <td>Time Series</td>
                      <td><span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-700">Active</span></td>
                      <td>91.2%</td>
                      <td><button className="btn-ghost btn-icon text-primary-600" title="View details"><RefreshCw className="w-4 h-4" /></button></td>
                    </tr>
                    <tr>
                      <td>Document Summarizer</td>
                      <td>0.9.0</td>
                      <td>NLP</td>
                      <td><span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-700">Beta</span></td>
                      <td>84.7%</td>
                      <td><button className="btn-ghost btn-icon text-primary-600" title="View details"><RefreshCw className="w-4 h-4" /></button></td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">System Settings</h1>
          <p className="text-gray-600">Configure system-wide settings and preferences</p>
        </div>
        <button
          onClick={handleSubmit(onSubmit)}
          disabled={isSaving || !isDirty}
          className={`btn-primary flex items-center gap-2 ${!isDirty ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          <Save className="w-4 h-4" />
          {isSaving ? 'Saving...' : 'Save Changes'}
        </button>
      </div>

      {saved && (
        <div className="fixed bottom-4 right-4 z-50 animate-slide-in bg-green-600 text-white px-6 py-3 rounded-lg shadow-lg flex items-center gap-2">
          <CheckCircle className="w-5 h-5" />
          {saved} settings saved successfully
        </div>
      )}

      {/* Tabs */}
      <div className="card">
        <div className="border-b border-gray-200 overflow-x-auto">
          <nav className="flex min-w-max px-6" aria-label="Settings tabs">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 py-4 px-3 border-b-2 font-medium text-sm whitespace-nowrap transition-colors ${
                  activeTab === tab.id
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                <tab.icon className="w-4 h-4" />
                {tab.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="p-6">
          <form onSubmit={handleSubmit(onSubmit)}>
            {renderTabContent()}

            <div className="mt-8 pt-6 border-t border-gray-200 flex justify-end gap-3">
              <button type="button" onClick={() => reset()} className="btn-secondary" disabled={!isDirty}>
                Reset
              </button>
              <button type="submit" disabled={isSaving || !isDirty} className="btn-primary">
                <Save className="w-4 h-4" />
                {isSaving ? 'Saving...' : 'Save Changes'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}