/** Patient Profile Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { Loader2, User, Mail, Phone, Calendar, MapPin, Heart, Shield, Save, Edit2, Camera } from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { PatientProfile, User as UserType, BloodType } from '../../types';
import { LoadingSpinner } from '../../components/ui/LoadingSpinner';

const profileSchema = z.object({
  full_name: z.string().min(1, 'Full name is required').max(255),
  phone: z.string().max(20).optional().or(z.literal('')),
  date_of_birth: z.string().optional().or(z.literal('')),
  gender: z.string().optional().or(z.literal('')),
  address: z.string().max(500).optional().or(z.literal('')),
  emergency_contact: z.string().max(255).optional().or(z.literal('')),
  emergency_phone: z.string().max(20).optional().or(z.literal('')),
  // Patient-specific fields
  blood_type: z.enum(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-', 'unknown']).optional(),
  height_cm: z.number().min(30).max(300).optional().nullable(),
  weight_kg: z.number().min(1).max(500).optional().nullable(),
  insurance_provider: z.string().max(255).optional().or(z.literal('')),
  insurance_policy_number: z.string().max(100).optional().or(z.literal('')),
  insurance_group_number: z.string().max(100).optional().or(z.literal('')),
  preferred_pharmacy: z.string().max(255).optional().or(z.literal('')),
  preferred_hospital: z.string().max(255).optional().or(z.literal('')),
  consent_share_data: z.boolean().optional(),
  consent_research: z.boolean().optional(),
  consent_marketing: z.boolean().optional(),
});

type ProfileForm = z.infer<typeof profileSchema>;

const bloodTypes: BloodType[] = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-', 'unknown'];
const genders = ['male', 'female', 'other', 'prefer_not_to_say'];

export function PatientProfile() {
  const queryClient = useQueryClient();
  const [isEditing, setIsEditing] = useState(false);
  const [activeTab, setActiveTab] = useState<'profile' | 'medical' | 'preferences' | 'security'>('profile');

  const { data: user, isLoading: userLoading } = useQuery({
    queryKey: ['currentUser'],
    queryFn: () => api.get<UserType>('/auth/me'),
  });

  const { data: patientProfile, isLoading: profileLoading } = useQuery({
    queryKey: ['patientProfile'],
    queryFn: () => api.get<PatientProfile>('/patients/profile'),
    enabled: !!user,
  });

  const {
    register,
    handleSubmit,
    setValue,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      consent_share_data: false,
      consent_research: false,
      consent_marketing: false,
    },
  });

  // Populate form when data loads
  const formData = { ...user, ...patientProfile };
  if (formData && !isEditing) {
    reset(formData as ProfileForm);
  }

  const updateProfileMutation = useMutation({
    mutationFn: (data: ProfileForm) => api.patch('/patients/profile', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['currentUser'] });
      queryClient.invalidateQueries({ queryKey: ['patientProfile'] });
      toast.success('Profile updated successfully');
      setIsEditing(false);
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to update profile');
    },
  });

  const updateUserMutation = useMutation({
    mutationFn: (data: Partial<UserType>) => api.patch('/users/me', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['currentUser'] });
      toast.success('Account updated successfully');
      setIsEditing(false);
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to update account');
    },
  });

  const onSubmit = (data: ProfileForm) => {
    const userData = {
      full_name: data.full_name,
      phone: data.phone || undefined,
      date_of_birth: data.date_of_birth || undefined,
      gender: data.gender || undefined,
      address: data.address || undefined,
      emergency_contact: data.emergency_contact || undefined,
      emergency_phone: data.emergency_phone || undefined,
    };

    const profileData = {
      blood_type: data.blood_type,
      height_cm: data.height_cm,
      weight_kg: data.weight_kg,
      insurance_provider: data.insurance_provider || undefined,
      insurance_policy_number: data.insurance_policy_number || undefined,
      insurance_group_number: data.insurance_group_number || undefined,
      preferred_pharmacy: data.preferred_pharmacy || undefined,
      preferred_hospital: data.preferred_hospital || undefined,
      consent_share_data: data.consent_share_data,
      consent_research: data.consent_research,
      consent_marketing: data.consent_marketing,
    };

    updateUserMutation.mutate(userData);
    updateProfileMutation.mutate(profileData);
  };

  if (userLoading || profileLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Profile</h1>
          <p className="text-gray-600">Manage your personal and medical information</p>
        </div>
        <button
          onClick={() => setIsEditing(!isEditing)}
          className={`btn-secondary flex items-center gap-2 ${isEditing ? 'bg-primary-600 text-white' : ''}`}
        >
          {isEditing ? (
            <>
              <Save className="w-4 h-4" />
              Save Changes
            </>
          ) : (
            <>
              <Edit2 className="w-4 h-4" />
              Edit Profile
            </>
          )}
        </button>
      </div>

      {/* Tabs */}
      <div className="card">
        <div className="border-b border-gray-200">
          <nav className="flex gap-8 px-6" aria-label="Profile tabs">
            {[
              { id: 'profile', label: 'Personal Info', icon: User },
              { id: 'medical', label: 'Medical Info', icon: Heart },
              { id: 'preferences', label: 'Preferences', icon: Shield },
              { id: 'security', label: 'Security', icon: Shield },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as typeof activeTab)}
                className={`flex items-center gap-2 py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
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
          {activeTab === 'profile' && (
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
              {/* Avatar Section */}
              <div className="flex items-center gap-6">
                <div className="relative">
                  <div className="w-24 h-24 rounded-full bg-primary-100 flex items-center justify-center">
                    <User className="w-12 h-12 text-primary-600" />
                  </div>
                  {isEditing && (
                    <label className="absolute bottom-0 right-0 w-8 h-8 rounded-full bg-primary-600 text-white flex items-center justify-center cursor-pointer hover:bg-primary-700">
                      <Camera className="w-4 h-4" />
                      <input type="file" accept="image/*" className="sr-only" />
                    </label>
                  )}
                </div>
                <div>
                  <h2 className="text-xl font-semibold text-gray-900">{user?.full_name}</h2>
                  <p className="text-gray-500">{user?.email}</p>
                  <span className="inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium bg-primary-100 text-primary-700 mt-2 capitalize">
                    {user?.role_name}
                  </span>
                </div>
              </div>

              <hr className="border-gray-200" />

              {/* Personal Information */}
              <h3 className="text-lg font-semibold text-gray-900">Personal Information</h3>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="full_name" className="label">Full Name</label>
                  <input
                    id="full_name"
                    {...register('full_name')}
                    className={`input ${errors.full_name ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                  {errors.full_name && <p className="form-error">{errors.full_name.message}</p>}
                </div>

                <div>
                  <label htmlFor="email" className="label">Email</label>
                  <input
                    id="email"
                    type="email"
                    value={user?.email}
                    className="input bg-gray-50"
                    disabled
                  />
                  <p className="form-hint">Email cannot be changed here. Contact support if needed.</p>
                </div>

                <div>
                  <label htmlFor="phone" className="label">Phone</label>
                  <input
                    id="phone"
                    {...register('phone')}
                    className={`input ${errors.phone ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>

                <div>
                  <label htmlFor="date_of_birth" className="label">Date of Birth</label>
                  <input
                    id="date_of_birth"
                    type="date"
                    {...register('date_of_birth', { valueAsDate: undefined })}
                    className={`input ${errors.date_of_birth ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>

                <div>
                  <label htmlFor="gender" className="label">Gender</label>
                  <select
                    id="gender"
                    {...register('gender')}
                    className={`input ${errors.gender ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  >
                    <option value="">Select</option>
                    {genders.map((g) => (
                      <option key={g} value={g}>{g.replace('_', ' ')}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor="address" className="label">Address</label>
                  <textarea
                    id="address"
                    {...register('address')}
                    rows={3}
                    className={`input ${errors.address ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>
              </div>

              {/* Emergency Contact */}
              <h3 className="text-lg font-semibold text-gray-900">Emergency Contact</h3>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="emergency_contact" className="label">Contact Name</label>
                  <input
                    id="emergency_contact"
                    {...register('emergency_contact')}
                    className={`input ${errors.emergency_contact ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>
                <div>
                  <label htmlFor="emergency_phone" className="label">Contact Phone</label>
                  <input
                    id="emergency_phone"
                    {...register('emergency_phone')}
                    className={`input ${errors.emergency_phone ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>
              </div>

              {isEditing && (
                <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                  <button type="button" onClick={() => { reset(formData as ProfileForm); setIsEditing(false); }} className="btn-secondary">
                    Cancel
                  </button>
                  <button type="submit" disabled={isSubmitting} className="btn-primary">
                    {isSubmitting ? (
                      <span className="flex items-center gap-2"><Loader2 className="w-4 h-4 animate-spin" />Saving...</span>
                    ) : (
                      'Save Changes'
                    )}
                  </button>
                </div>
              )}
            </form>
          )}

          {activeTab === 'medical' && (
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
              <h3 className="text-lg font-semibold text-gray-900">Medical Information</h3>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
                <div>
                  <label htmlFor="blood_type" className="label">Blood Type</label>
                  <select
                    id="blood_type"
                    {...register('blood_type')}
                    className={`input ${errors.blood_type ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  >
                    {bloodTypes.map((bt) => (
                      <option key={bt} value={bt}>{bt}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor="height_cm" className="label">Height (cm)</label>
                  <input
                    id="height_cm"
                    type="number"
                    min="30"
                    max="300"
                    step="0.1"
                    {...register('height_cm', { valueAsNumber: true })}
                    className={`input ${errors.height_cm ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>

                <div>
                  <label htmlFor="weight_kg" className="label">Weight (kg)</label>
                  <input
                    id="weight_kg"
                    type="number"
                    min="1"
                    max="500"
                    step="0.1"
                    {...register('weight_kg', { valueAsNumber: true })}
                    className={`input ${errors.weight_kg ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>

                {patientProfile?.bmi && (
                  <div className="sm:col-span-2">
                    <label className="label">BMI (calculated)</label>
                    <input
                      type="text"
                      value={patientProfile.bmi.toFixed(1)}
                      className="input bg-gray-50"
                      disabled
                    />
                  </div>
                )}
              </div>

              <hr className="border-gray-200" />

              <h3 className="text-lg font-semibold text-gray-900">Insurance Information</h3>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
                <div>
                  <label htmlFor="insurance_provider" className="label">Provider</label>
                  <input
                    id="insurance_provider"
                    {...register('insurance_provider')}
                    className={`input ${errors.insurance_provider ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>
                <div>
                  <label htmlFor="insurance_policy_number" className="label">Policy Number</label>
                  <input
                    id="insurance_policy_number"
                    {...register('insurance_policy_number')}
                    className={`input ${errors.insurance_policy_number ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>
                <div>
                  <label htmlFor="insurance_group_number" className="label">Group Number</label>
                  <input
                    id="insurance_group_number"
                    {...register('insurance_group_number')}
                    className={`input ${errors.insurance_group_number ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>
              </div>

              <hr className="border-gray-200" />

              <h3 className="text-lg font-semibold text-gray-900">Preferred Providers</h3>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label htmlFor="preferred_pharmacy" className="label">Preferred Pharmacy</label>
                  <input
                    id="preferred_pharmacy"
                    {...register('preferred_pharmacy')}
                    className={`input ${errors.preferred_pharmacy ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>
                <div>
                  <label htmlFor="preferred_hospital" className="label">Preferred Hospital</label>
                  <input
                    id="preferred_hospital"
                    {...register('preferred_hospital')}
                    className={`input ${errors.preferred_hospital ? 'input-error' : ''}`}
                    disabled={!isEditing}
                  />
                </div>
              </div>

              {isEditing && (
                <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
                  <button type="button" onClick={() => { reset(formData as ProfileForm); setIsEditing(false); }} className="btn-secondary">
                    Cancel
                  </button>
                  <button type="submit" disabled={isSubmitting} className="btn-primary">
                    {isSubmitting ? 'Saving...' : 'Save Changes'}
                  </button>
                </div>
              )}
            </form>
          )}

          {activeTab === 'preferences' && (
            <div className="space-y-6">
              <h3 className="text-lg font-semibold text-gray-900">Data Sharing & Consent</h3>
              <div className="space-y-4">
                {[
                  { key: 'consent_share_data', label: 'Share my data with healthcare providers', description: 'Allow your medical information to be shared with your care team for treatment purposes' },
                  { key: 'consent_research', label: 'Participate in medical research', description: 'Allow anonymized data to be used for medical research studies' },
                  { key: 'consent_marketing', label: 'Receive marketing communications', description: 'Receive updates about new features, services, and health tips' },
                ].map((item) => (
                  <label key={item.key} className="flex items-start gap-4 p-4 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50">
                    <input
                      type="checkbox"
                      {...register(item.key as keyof ProfileForm)}
                      className="w-4 h-4 mt-0.5 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                      disabled={!isEditing}
                    />
                    <div>
                      <p className="font-medium text-gray-900">{item.label}</p>
                      <p className="text-sm text-gray-500">{item.description}</p>
                    </div>
                  </label>
                ))}
              </div>

              <hr className="border-gray-200" />

              <h3 className="text-lg font-semibold text-gray-900">Communication Preferences</h3>
              <div className="grid sm:grid-cols-2 gap-6">
                <div>
                  <label className="label">Language</label>
                  <select className="input" disabled>
                    <option>English</option>
                    <option>Spanish</option>
                    <option>French</option>
                  </select>
                </div>
                <div>
                  <label className="label">Timezone</label>
                  <select className="input" disabled>
                    <option>UTC</option>
                    <option>America/New_York</option>
                    <option>America/Los_Angeles</option>
                  </select>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'security' && (
            <div className="space-y-6">
              <h3 className="text-lg font-semibold text-gray-900">Password & Security</h3>
              <div className="card p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium text-gray-900">Change Password</h4>
                    <p className="text-sm text-gray-500">Update your password regularly for security</p>
                  </div>
                  <button onClick={() => navigate('/patient/profile?tab=security&action=change-password')} className="btn-primary">
                    Change Password
                  </button>
                </div>
              </div>

              <div className="card p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium text-gray-900">Two-Factor Authentication</h4>
                    <p className="text-sm text-gray-500">Add an extra layer of security to your account</p>
                  </div>
                  <button className="btn-secondary" disabled={user?.two_factor_enabled}>
                    {user?.two_factor_enabled ? 'Enabled' : 'Enable 2FA'}
                  </button>
                </div>
              </div>

              <div className="card p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium text-gray-900">Active Sessions</h4>
                    <p className="text-sm text-gray-500">Manage your active login sessions</p>
                  </div>
                  <button className="btn-secondary">View Sessions</button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// Need to import navigate
import { useNavigate } from 'react-router-dom';