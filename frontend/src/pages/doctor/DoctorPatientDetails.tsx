/** Doctor Patient Details Page */
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { format, parseISO } from 'date-fns';
import {
  ArrowLeft,
  User,
  Calendar,
  FileText,
  HeartPulse,
  Pill,
  AlertTriangle,
  Plus,
  Edit2,
  MoreVertical,
  Stethoscope,
  Mail,
  Phone,
  MapPin,
  Shield,
} from 'lucide-react';
import { api } from '../../services/api';
import { toast } from 'react-hot-toast';
import type { PatientProfile, Appointment, MedicalRecord, Medication, Allergy, VitalSigns } from '../../types';
import { LoadingSpinner, SkeletonCard } from '../../components/ui/LoadingSpinner';

const bloodTypeLabels: Record<string, string> = {
  'A+': 'A+', 'A-': 'A-', 'B+': 'B+', 'B-': 'B-',
  'AB+': 'AB+', 'AB-': 'AB-', 'O+': 'O+', 'O-': 'O-', 'unknown': 'Unknown',
};

const allergySeverityColors: Record<string, string> = {
  mild: 'bg-green-100 text-green-800',
  moderate: 'bg-yellow-100 text-yellow-800',
  severe: 'bg-orange-100 text-orange-800',
  life_threatening: 'bg-red-100 text-red-800',
  unknown: 'bg-gray-100 text-gray-800',
};

export function DoctorPatientDetails() {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<'overview' | 'appointments' | 'records' | 'medications' | 'allergies' | 'vitals'>('overview');

  const { data: patient, isLoading: patientLoading } = useQuery({
    queryKey: ['patient', id],
    queryFn: () => api.get<PatientProfile>(`/patients/${id}`),
    enabled: !!id,
  });

  const { data: appointments, isLoading: appointmentsLoading } = useQuery({
    queryKey: ['patientAppointments', id],
    queryFn: () => api.get<Appointment[]>(`/patients/${id}/appointments`),
    enabled: !!id,
  });

  const { data: records, isLoading: recordsLoading } = useQuery({
    queryKey: ['patientRecords', id],
    queryFn: () => api.get<MedicalRecord[]>(`/patients/${id}/medical-records`),
    enabled: !!id,
  });

  const { data: medications, isLoading: medicationsLoading } = useQuery({
    queryKey: ['patientMedications', id],
    queryFn: () => api.get<Medication[]>(`/patients/${id}/medications`),
    enabled: !!id,
  });

  const { data: allergies, isLoading: allergiesLoading } = useQuery({
    queryKey: ['patientAllergies', id],
    queryFn: () => api.get<Allergy[]>(`/patients/${id}/allergies`),
    enabled: !!id,
  });

  const { data: vitals, isLoading: vitalsLoading } = useQuery({
    queryKey: ['patientVitals', id],
    queryFn: () => api.get<VitalSigns[]>(`/patients/${id}/vitals`),
    enabled: !!id,
  });

  if (patientLoading) {
    return <div className="flex items-center justify-center h-64"><LoadingSpinner size="lg" /></div>;
  }

  if (!patient) {
    return (
      <div className="card p-8 text-center">
        <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-900 mb-2">Patient not found</h2>
        <Link to="/doctor/patients" className="btn-primary">Back to Patients</Link>
      </div>
    );
  }

  const calculateAge = (dob: string) => {
    return Math.floor((Date.now() - new Date(dob).getTime()) / (365.25 * 24 * 60 * 60 * 1000));
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link to="/doctor/patients" className="btn-ghost btn-icon">
          <ArrowLeft className="w-4 h-4" />
        </Link>
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-gray-900">{patient.user?.full_name}</h1>
            <span className="px-2 py-1 text-xs font-medium bg-primary-100 text-primary-700 rounded-full">
              #{patient.patient_number}
            </span>
          </div>
          <p className="text-gray-500">Patient Details</p>
        </div>
        <div className="flex items-center gap-2">
          <Link to={`/doctor/patients/${id}/appointments/new`} className="btn-secondary btn-sm flex items-center gap-1">
            <Calendar className="w-4 h-4" />
            Schedule
          </Link>
          <Link to={`/doctor/patients/${id}/records/new`} className="btn-secondary btn-sm flex items-center gap-1">
            <FileText className="w-4 h-4" />
            New Record
          </Link>
          <Link to={`/doctor/patients/${id}/prescriptions/new`} className="btn-primary btn-sm flex items-center gap-1">
            <Pill className="w-4 h-4" />
            Prescribe
          </Link>
        </div>
      </div>

      {/* Patient Info Card */}
      <div className="card">
        <div className="card-body">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div>
              <p className="text-sm text-gray-500">Age</p>
              <p className="text-2xl font-bold text-gray-900">
                {patient.user?.date_of_birth ? calculateAge(patient.user.date_of_birth) : 'N/A'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Gender</p>
              <p className="text-lg font-medium text-gray-900 capitalize">
                {patient.user?.gender || 'Not specified'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Blood Type</p>
              <p className="text-lg font-medium text-gray-900">
                {bloodTypeLabels[patient.blood_type] || 'Unknown'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Primary Care</p>
              <p className="text-lg font-medium text-gray-900">
                {patient.primary_care_doctor?.user?.full_name ? `Dr. ${patient.primary_care_doctor.user.full_name}` : 'Not assigned'}
              </p>
            </div>
          </div>

          <hr className="my-6 border-gray-200" />

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <p className="text-sm text-gray-500">Contact</p>
              <div className="space-y-1 text-sm text-gray-600">
                {patient.user?.email && (
                  <div className="flex items-center gap-2">
                    <Mail className="w-4 h-4 text-gray-400" />
                    {patient.user.email}
                  </div>
                )}
                {patient.user?.phone && (
                  <div className="flex items-center gap-2">
                    <Phone className="w-4 h-4 text-gray-400" />
                    {patient.user.phone}
                  </div>
                )}
              </div>
            </div>
            <div>
              <p className="text-sm text-gray-500">Address</p>
              <p className="text-sm text-gray-600">
                {patient.user?.address || 'Not provided'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Emergency Contact</p>
              <div className="space-y-1 text-sm text-gray-600">
                {patient.emergency_contact_name && (
                  <div className="flex items-center gap-2">
                    <User className="w-4 h-4 text-gray-400" />
                    {patient.emergency_contact_name}
                  </div>
                )}
                {patient.emergency_contact_phone && (
                  <div className="flex items-center gap-2">
                    <Phone className="w-4 h-4 text-gray-400" />
                    {patient.emergency_contact_phone}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="card">
        <div className="border-b border-gray-200 overflow-x-auto">
          <nav className="flex gap-1 px-6 min-w-max" aria-label="Patient tabs">
            {[
              { id: 'overview', label: 'Overview', icon: User, count: undefined },
              { id: 'appointments', label: 'Appointments', icon: Calendar, count: appointments?.length },
              { id: 'records', label: 'Medical Records', icon: FileText, count: records?.length },
              { id: 'medications', label: 'Medications', icon: Pill, count: medications?.filter(m => m.is_active).length },
              { id: 'allergies', label: 'Allergies', icon: AlertTriangle, count: allergies?.filter(a => a.is_active).length },
              { id: 'vitals', label: 'Vital Signs', icon: HeartPulse, count: vitals?.length },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as typeof activeTab)}
                className={`flex items-center gap-2 py-4 px-3 border-b-2 font-medium text-sm whitespace-nowrap transition-colors ${
                  activeTab === tab.id
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                <tab.icon className="w-4 h-4" />
                {tab.label}
                {tab.count !== undefined && tab.count > 0 && (
                  <span className="px-2 py-0.5 text-xs font-medium bg-primary-100 text-primary-700 rounded-full">
                    {tab.count}
                  </span>
                )}
              </button>
            ))}
          </nav>
        </div>

        <div className="p-6">
          {activeTab === 'overview' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Upcoming Appointments */}
              <div>
                <h3 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                  <Calendar className="w-5 h-5 text-primary-600" />
                  Upcoming Appointments
                </h3>
                {appointments?.filter(a => new Date(a.scheduled_at) > new Date() && !['cancelled', 'completed', 'no_show'].includes(a.status)).length > 0 ? (
                  <div className="space-y-3 max-h-64 overflow-y-auto">
                    {appointments
                      .filter(a => new Date(a.scheduled_at) > new Date() && !['cancelled', 'completed', 'no_show'].includes(a.status))
                      .sort((a, b) => new Date(a.scheduled_at).getTime() - new Date(b.scheduled_at).getTime())
                      .slice(0, 5)
                      .map((apt) => (
                        <Link key={apt.id} to={`/doctor/appointments/${apt.id}`} className="card p-3 hover:bg-gray-50">
                          <div className="flex items-center justify-between">
                            <div>
                              <p className="font-medium text-gray-900">{format(parseISO(apt.scheduled_at), 'MMM d, h:mm a')}</p>
                              <p className="text-sm text-gray-500">{apt.appointment_type.replace('_', ' ')} • {apt.duration_minutes}min</p>
                            </div>
                            <span className="text-xs px-2 py-1 rounded-full bg-blue-100 text-blue-700">
                              {apt.status}
                            </span>
                          </div>
                        </Link>
                      ))}
                  </div>
                ) : (
                  <p className="text-gray-500 text-center py-8">No upcoming appointments</p>
                )}
              </div>

              {/* Latest Vital Signs */}
              <div>
                <h3 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
                  <HeartPulse className="w-5 h-5 text-teal-600" />
                  Latest Vital Signs
                </h3>
                {vitals && vitals.length > 0 ? (
                  <div className="space-y-3 max-h-64 overflow-y-auto">
                    {vitals.slice(0, 5).map((v) => (
                      <div key={v.id} className="card p-3">
                        <div className="flex items-center justify-between">
                          <p className="font-medium text-gray-900">{format(parseISO(v.recorded_at), 'MMM d, h:mm a')}</p>
                          <p className="text-sm text-gray-500">Recorded by nurse</p>
                        </div>
                        <div className="grid grid-cols-3 gap-2 mt-2 text-sm">
                          {v.temperature_celsius && (
                            <div className="text-center p-2 bg-gray-50 rounded">
                              <p className="font-bold">{v.temperature_celsius}°C</p>
                              <p className="text-xs text-gray-500">Temp</p>
                            </div>
                          )}
                          {v.heart_rate_bpm && (
                            <div className="text-center p-2 bg-gray-50 rounded">
                              <p className="font-bold">{v.heart_rate_bpm}</p>
                              <p className="text-xs text-gray-500">HR</p>
                            </div>
                          )}
                          {v.systolic_bp_mmhg && v.diastolic_bp_mmhg && (
                            <div className="text-center p-2 bg-gray-50 rounded">
                              <p className="font-bold">{v.systolic_bp_mmhg}/{v.diastolic_bp_mmhg}</p>
                              <p className="text-xs text-gray-500">BP</p>
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-gray-500 text-center py-8">No vital signs recorded</p>
                )}
              </div>
            </div>
          )}

          {activeTab === 'appointments' && (
            <div className="space-y-3">
              {appointments?.length > 0 ? (
                appointments.map((apt) => (
                  <Link key={apt.id} to={`/doctor/appointments/${apt.id}`} className="card p-4 hover:bg-gray-50">
                    <div className="flex items-center gap-4">
                      <div className="w-12 h-12 rounded-xl bg-primary-100 flex items-center justify-center">
                        <Calendar className="w-5 h-5 text-primary-600" />
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center justify-between">
                          <h4 className="font-medium text-gray-900">
                            {format(parseISO(apt.scheduled_at), 'MMM d, yyyy')} at {format(parseISO(apt.scheduled_at), 'h:mm a')}
                          </h4>
                          <span className={`text-xs font-medium px-2 py-1 rounded-full bg-blue-100 text-blue-700`}>
                            {apt.status}
                          </span>
                        </div>
                        <p className="text-sm text-gray-500">{apt.appointment_type.replace('_', ' ')} • {apt.duration_minutes} min</p>
                      </div>
                    </div>
                  </Link>
                ))
              ) : (
                <div className="card p-12 text-center">
                  <Calendar className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                  <p className="text-gray-500">No appointments found</p>
                </div>
              )}
            </div>
          )}

          {activeTab === 'records' && (
            <div className="space-y-3">
              {records?.length > 0 ? (
                records.map((record) => (
                  <Link key={record.id} to={`/doctor/records/${record.id}`} className="card p-4 hover:bg-gray-50">
                    <div className="flex items-start gap-4">
                      <div className="w-12 h-12 rounded-xl bg-teal-100 flex items-center justify-center">
                        <FileText className="w-5 h-5 text-teal-600" />
                      </div>
                      <div className="flex-1">
                        <h4 className="font-medium text-gray-900">{record.title}</h4>
                        <p className="text-sm text-gray-500">{record.record_type} • {format(parseISO(record.created_at), 'MMM d, yyyy')}</p>
                        {record.icd10_codes.length > 0 && (
                          <div className="flex flex-wrap gap-1 mt-2">
                            {record.icd10_codes.slice(0, 3).map((code) => (
                              <span key={code} className="text-xs px-2 py-1 rounded bg-gray-100 text-gray-700">{code}</span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  </Link>
                ))
              ) : (
                <div className="card p-12 text-center">
                  <FileText className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                  <p className="text-gray-500">No medical records found</p>
                </div>
              )}
            </div>
          )}

          {activeTab === 'medications' && (
            <div className="space-y-3">
              {medications?.filter(m => m.is_active).length > 0 ? (
                medications!.filter(m => m.is_active).map((med) => (
                  <div key={med.id} className="card p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="font-medium text-gray-900">{med.medication_name}</h4>
                        <p className="text-sm text-gray-500">{med.strength} {med.dosage_form} • {med.route} • {med.frequency}</p>
                      </div>
                      <span className="text-xs px-2 py-1 rounded-full bg-green-100 text-green-700">Active</span>
                    </div>
                  </div>
                ))
              ) : (
                <div className="card p-12 text-center">
                  <Pill className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                  <p className="text-gray-500">No active medications</p>
                </div>
              )}
            </div>
          )}

          {activeTab === 'allergies' && (
            <div className="space-y-3">
              {allergies?.filter(a => a.is_active).length > 0 ? (
                allergies!.filter(a => a.is_active).map((allergy) => (
                  <div key={allergy.id} className="card p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="font-medium text-gray-900">{allergy.allergen}</h4>
                        <p className="text-sm text-gray-500">{allergy.allergen_type} • {allergy.severity}</p>
                      </div>
                      <span className={`text-xs px-2 py-1 rounded-full ${allergySeverityColors[allergy.severity]}`}>
                        {allergy.severity}
                      </span>
                    </div>
                    {allergy.reaction && <p className="text-sm text-gray-600 mt-1">Reaction: {allergy.reaction}</p>}
                  </div>
                ))
              ) : (
                <div className="card p-12 text-center">
                  <AlertTriangle className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                  <p className="text-gray-500">No known allergies</p>
                </div>
              )}
            </div>
          )}

          {activeTab === 'vitals' && (
            <div className="space-y-3">
              {vitals?.length > 0 ? (
                vitals.slice(0, 20).map((v) => (
                  <div key={v.id} className="card p-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-4">
                        <div className="w-10 h-10 rounded-lg bg-teal-100 flex items-center justify-center">
                          <HeartPulse className="w-4 h-4 text-teal-600" />
                        </div>
                        <div>
                          <p className="font-medium text-gray-900">{format(parseISO(v.recorded_at), 'MMM d, yyyy h:mm a')}</p>
                          <p className="text-sm text-gray-500">Recorded by nurse</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-4 text-sm">
                        {v.temperature_celsius && <span className="px-2 py-1 bg-gray-100 rounded">{v.temperature_celsius}°C</span>}
                        {v.heart_rate_bpm && <span className="px-2 py-1 bg-gray-100 rounded">{v.heart_rate_bpm} bpm</span>}
                        {v.systolic_bp_mmhg && v.diastolic_bp_mmhg && <span className="px-2 py-1 bg-gray-100 rounded">{v.systolic_bp_mmhg}/{v.diastolic_bp_mmhg}</span>}
                        {v.oxygen_saturation_pct && <span className="px-2 py-1 bg-gray-100 rounded">{v.oxygen_saturation_pct}% O₂</span>}
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="card p-12 text-center">
                  <HeartPulse className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                  <p className="text-gray-500">No vital signs recorded</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}