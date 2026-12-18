/** Type definitions for MediMind AI frontend */

// Common types
export type UUID = string;
export type ISODateTime = string;

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface PaginationParams {
  page?: number;
  page_size?: number;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}

export interface FilterParams {
  [key: string]: string | number | boolean | undefined;
}

export interface ApiError {
  code: number;
  message: string;
  type: string;
  details?: unknown;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  meta?: Record<string, unknown>;
}

export interface ErrorResponse {
  success: false;
  error: ApiError;
}

// Auth types
export type UserRole = 'patient' | 'doctor' | 'nurse' | 'admin';
export type UserStatus = 'active' | 'inactive' | 'suspended' | 'pending_verification';

export interface User {
  id: UUID;
  email: string;
  username: string;
  full_name: string;
  phone?: string;
  date_of_birth?: ISODateTime;
  gender?: string;
  address?: string;
  emergency_contact?: string;
  emergency_phone?: string;
  role_id: UUID;
  role_name?: string;
  status: UserStatus;
  email_verified: boolean;
  phone_verified: boolean;
  last_login_at?: ISODateTime;
  last_login_ip?: string;
  failed_login_attempts: number;
  locked_until?: ISODateTime;
  two_factor_enabled: boolean;
  preferences: Record<string, unknown>;
  timezone: string;
  language: string;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

export interface Role {
  id: UUID;
  name: string;
  description?: string;
  permissions: Record<string, unknown>;
  is_system: boolean;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface AuthStatus {
  authenticated: boolean;
  user?: User;
  permissions: string[];
}

export interface LoginRequest {
  email: string;
  password: string;
  remember_me?: boolean;
}

export interface RegisterRequest {
  email: string;
  username: string;
  password: string;
  full_name: string;
  phone?: string;
  date_of_birth?: ISODateTime;
  gender?: string;
  role: UserRole;
}

export interface RefreshTokenRequest {
  refresh_token: string;
}

export interface ForgotPasswordRequest {
  email: string;
}

export interface ResetPasswordRequest {
  token: string;
  password: string;
  confirm_password: string;
}

export interface VerifyEmailRequest {
  token: string;
}

export interface ChangePasswordRequest {
  current_password: string;
  new_password: string;
  confirm_password: string;
}

// Patient types
export type BloodType = 'A+' | 'A-' | 'B+' | 'B-' | 'AB+' | 'AB-' | 'O+' | 'O-' | 'unknown';

export interface PatientProfile {
  id: UUID;
  user_id: UUID;
  patient_number: string;
  blood_type: BloodType;
  height_cm?: number;
  weight_kg?: number;
  bmi?: number;
  emergency_contact_name?: string;
  emergency_contact_relationship?: string;
  emergency_contact_phone?: string;
  insurance_provider?: string;
  insurance_policy_number?: string;
  insurance_group_number?: string;
  primary_care_doctor_id?: UUID;
  preferred_pharmacy?: string;
  preferred_hospital?: string;
  consent_share_data: boolean;
  consent_research: boolean;
  consent_marketing: boolean;
  communication_preferences: Record<string, unknown>;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Doctor types
export type Specialization =
  | 'cardiology' | 'dermatology' | 'endocrinology' | 'gastroenterology'
  | 'general_practice' | 'gynecology' | 'neurology' | 'oncology'
  | 'orthopedics' | 'pediatrics' | 'psychiatry' | 'radiology'
  | 'urology' | 'internal_medicine' | 'emergency_medicine'
  | 'family_medicine' | 'geriatrics' | 'nephrology' | 'pulmonology'
  | 'rheumatology';

export interface DoctorProfile {
  id: UUID;
  user_id: UUID;
  employee_id: string;
  license_number: string;
  license_state: string;
  license_expiry: ISODateTime;
  dea_number?: string;
  npi_number?: string;
  primary_specialization: Specialization;
  secondary_specializations: Specialization[];
  sub_specializations: string[];
  years_of_experience: number;
  medical_school?: string;
  graduation_year?: number;
  residency_program?: string;
  fellowship_program?: string;
  board_certifications: string[];
  department?: string;
  office_location?: string;
  office_phone?: string;
  accepts_new_patients: boolean;
  telehealth_available: boolean;
  availability_schedule: Record<string, unknown>;
  appointment_duration_minutes: number;
  is_active: boolean;
  on_leave: boolean;
  leave_reason?: string;
  leave_until?: ISODateTime;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Nurse types
export interface NurseProfile {
  id: UUID;
  user_id: UUID;
  employee_id: string;
  license_number: string;
  license_state: string;
  license_expiry: ISODateTime;
  nursing_degree?: string;
  graduation_year?: number;
  certifications: string[];
  specializations: string[];
  department?: string;
  unit?: string;
  shift?: string;
  years_of_experience: number;
  is_active: boolean;
  on_leave: boolean;
  leave_reason?: string;
  leave_until?: ISODateTime;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Appointment types
export type AppointmentStatus =
  | 'scheduled' | 'confirmed' | 'checked_in' | 'in_progress'
  | 'completed' | 'cancelled' | 'no_show' | 'rescheduled';

export type AppointmentType =
  | 'consultation' | 'follow_up' | 'routine_checkup' | 'emergency'
  | 'telehealth' | 'procedure' | 'lab_work' | 'imaging'
  | 'vaccination' | 'pre_operative' | 'post_operative';

export interface Appointment {
  id: UUID;
  appointment_number: string;
  patient_id: UUID;
  doctor_id: UUID;
  nurse_id?: UUID;
  appointment_type: AppointmentType;
  status: AppointmentStatus;
  scheduled_at: ISODateTime;
  duration_minutes: number;
  check_in_at?: ISODateTime;
  started_at?: ISODateTime;
  completed_at?: ISODateTime;
  cancelled_at?: ISODateTime;
  cancelled_by?: UUID;
  cancellation_reason?: string;
  location?: string;
  room_number?: string;
  is_telehealth: boolean;
  telehealth_link?: string;
  chief_complaint?: string;
  reason_for_visit?: string;
  notes?: string;
  follow_up_required: boolean;
  follow_up_notes?: string;
  follow_up_within_days?: number;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
  // Relations
  patient?: PatientProfile;
  doctor?: DoctorProfile;
  nurse?: NurseProfile;
}

// Medical Record types
export interface MedicalRecord {
  id: UUID;
  record_number: string;
  patient_id: UUID;
  doctor_id: UUID;
  appointment_id?: UUID;
  record_type: string;
  title: string;
  description?: string;
  symptoms: string[];
  findings?: string;
  assessment?: string;
  plan?: string;
  icd10_codes: string[];
  is_confidential: boolean;
  reviewed_at?: ISODateTime;
  reviewed_by?: UUID;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
  // Relations
  patient?: PatientProfile;
  doctor?: DoctorProfile;
  appointment?: Appointment;
}

// Diagnosis types
export type DiagnosisStatus = 'provisional' | 'confirmed' | 'ruled_out' | 'chronic' | 'resolved';

export interface Diagnosis {
  id: UUID;
  medical_record_id: UUID;
  patient_id: UUID;
  doctor_id: UUID;
  icd10_code: string;
  icd10_description: string;
  diagnosis_name: string;
  status: DiagnosisStatus;
  onset_date?: ISODateTime;
  resolved_date?: ISODateTime;
  severity?: string;
  notes?: string;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Prescription types
export type PrescriptionStatus = 'active' | 'completed' | 'cancelled' | 'expired' | 'on_hold';

export interface Prescription {
  id: UUID;
  prescription_number: string;
  medical_record_id: UUID;
  patient_id: UUID;
  doctor_id: UUID;
  medication_name: string;
  generic_name?: string;
  strength: string;
  dosage_form: string;
  route: string;
  frequency: string;
  duration_days?: number;
  quantity: number;
  refills_allowed: number;
  refills_remaining: number;
  instructions?: string;
  special_instructions?: string;
  prescribed_at: ISODateTime;
  start_date?: ISODateTime;
  end_date?: ISODateTime;
  status: PrescriptionStatus;
  is_controlled_substance: boolean;
  dea_schedule?: string;
  pharmacy_name?: string;
  pharmacy_phone?: string;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Medication types
export interface Medication {
  id: UUID;
  patient_id: UUID;
  prescription_id?: UUID;
  medication_name: string;
  generic_name?: string;
  strength: string;
  dosage_form: string;
  route: string;
  frequency: string;
  is_active: boolean;
  started_at: ISODateTime;
  stopped_at?: ISODateTime;
  stop_reason?: string;
  prescribed_by?: UUID;
  prescribing_doctor_id?: UUID;
  notes?: string;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Allergy types
export type AllergySeverity = 'mild' | 'moderate' | 'severe' | 'life_threatening' | 'unknown';
export type AllergyType = 'drug' | 'food' | 'environmental' | 'latex' | 'other';

export interface Allergy {
  id: UUID;
  patient_id: UUID;
  allergen: string;
  allergen_type: AllergyType;
  severity: AllergySeverity;
  reaction?: string;
  symptoms: string[];
  onset_date?: ISODateTime;
  diagnosed_at?: ISODateTime;
  is_active: boolean;
  verified: boolean;
  verified_by?: UUID;
  verified_at?: ISODateTime;
  notes?: string;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Vital Signs types
export interface VitalSigns {
  id: UUID;
  patient_id: UUID;
  recorded_by_nurse_id?: UUID;
  appointment_id?: UUID;
  temperature_celsius?: number;
  heart_rate_bpm?: number;
  respiratory_rate_bpm?: number;
  systolic_bp_mmhg?: number;
  diastolic_bp_mmhg?: number;
  oxygen_saturation_pct?: number;
  weight_kg?: number;
  height_cm?: number;
  bmi?: number;
  pain_scale?: number;
  glasgow_coma_scale?: number;
  position?: string;
  site?: string;
  notes?: string;
  recorded_at: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
  // Relations
  patient?: PatientProfile;
  recorded_by_nurse?: NurseProfile;
  appointment?: Appointment;
}

// Nursing Assessment types
export interface NursingAssessment {
  id: UUID;
  assessment_number: string;
  patient_id: UUID;
  nurse_id: UUID;
  appointment_id?: UUID;
  assessment_type: string;
  subjective?: string;
  objective?: string;
  assessment?: string;
  plan?: string;
  fall_risk_score?: number;
  pressure_ulcer_risk_score?: number;
  nutritional_risk_score?: number;
  status: string;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Clinical Note types
export interface ClinicalNote {
  id: UUID;
  note_number: string;
  medical_record_id: UUID;
  patient_id: UUID;
  doctor_id: UUID;
  note_type: string;
  title: string;
  content: string;
  subjective?: string;
  objective?: string;
  assessment?: string;
  plan?: string;
  is_confidential: boolean;
  signed_at?: ISODateTime;
  signed_by?: UUID;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Medication Administration types
export interface MedicationAdministration {
  id: UUID;
  administration_number: string;
  prescription_id?: UUID;
  patient_id: UUID;
  administered_by_nurse_id: UUID;
  medication_name: string;
  strength: string;
  dosage_form: string;
  route: string;
  dose_given: string;
  scheduled_at: ISODateTime;
  administered_at?: ISODateTime;
  status: string;
  site?: string;
  method?: string;
  verified_by?: UUID;
  verified_at?: ISODateTime;
  notes?: string;
  refusal_reason?: string;
  hold_reason?: string;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Document types
export type DocumentType =
  | 'lab_result' | 'imaging_report' | 'discharge_summary' | 'referral_letter'
  | 'insurance_card' | 'consent_form' | 'advance_directive' | 'vaccination_record'
  | 'prescription' | 'medical_certificate' | 'other';

export type DocumentStatus = 'uploaded' | 'processing' | 'processed' | 'failed' | 'archived';

export interface UploadedDocument {
  id: UUID;
  document_number: string;
  patient_id: UUID;
  uploaded_by_user_id: UUID;
  original_filename: string;
  stored_filename: string;
  file_path: string;
  file_size_bytes: number;
  mime_type: string;
  file_extension: string;
  file_hash: string;
  document_type: DocumentType;
  document_category?: string;
  status: DocumentStatus;
  processing_started_at?: ISODateTime;
  processing_completed_at?: ISODateTime;
  processing_error?: string;
  extracted_text?: string;
  extracted_metadata: Record<string, unknown>;
  ai_summary?: string;
  ai_key_findings: string[];
  requires_verification: boolean;
  verified: boolean;
  verified_by?: UUID;
  verified_at?: ISODateTime;
  is_confidential: boolean;
  access_level: string;
  is_deleted: boolean;
  deleted_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Notification types
export type NotificationType =
  | 'appointment_reminder' | 'appointment_confirmed' | 'appointment_cancelled'
  | 'appointment_rescheduled' | 'lab_result_ready' | 'prescription_ready'
  | 'prescription_refill' | 'message_received' | 'document_uploaded'
  | 'document_verified' | 'vital_signs_alert' | 'follow_up_required'
  | 'ai_assessment_ready' | 'system_alert' | 'account_update'
  | 'password_changed' | 'login_alert';

export type NotificationPriority = 'low' | 'normal' | 'high' | 'urgent';

export interface Notification {
  id: UUID;
  patient_id: UUID;
  type: NotificationType;
  priority: NotificationPriority;
  title: string;
  message: string;
  related_entity_type?: string;
  related_entity_id?: UUID;
  is_read: boolean;
  read_at?: ISODateTime;
  delivered_at?: ISODateTime;
  delivery_method?: string;
  action_url?: string;
  action_label?: string;
  expires_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// AI Assessment types
export type AIAssessmentType = 'health_risk' | 'trend_analysis' | 'document_summary' | 'medication_review';
export type AIAssessmentStatus = 'pending' | 'processing' | 'completed' | 'failed' | 'review_required';

export interface AIAssessment {
  id: UUID;
  assessment_number: string;
  patient_id: UUID;
  requested_by_user_id?: UUID;
  assessment_type: AIAssessmentType;
  status: AIAssessmentStatus;
  input_data: Record<string, unknown>;
  input_data_hash: string;
  model_name: string;
  model_version: string;
  result?: Record<string, unknown>;
  risk_score?: number;
  risk_category?: string;
  confidence_score?: number;
  explanation?: Record<string, unknown>;
  feature_contributions?: Record<string, unknown>;
  processing_started_at?: ISODateTime;
  processing_completed_at?: ISODateTime;
  processing_error?: string;
  requires_clinical_review: boolean;
  reviewed: boolean;
  reviewed_by?: UUID;
  reviewed_at?: ISODateTime;
  clinical_notes?: string;
  clinician_agreement?: boolean;
  disclaimer_shown: boolean;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Model Version types
export interface ModelVersion {
  id: UUID;
  name: string;
  version: string;
  model_type: string;
  framework: string;
  model_path: string;
  config_path?: string;
  preprocessing_path?: string;
  training_dataset: string;
  training_date: ISODateTime;
  metrics: Record<string, unknown>;
  validation_metrics: Record<string, unknown>;
  is_active: boolean;
  is_deprecated: boolean;
  deprecated_at?: ISODateTime;
  deprecation_reason?: string;
  regulatory_status: string;
  intended_use: string;
  limitations: string;
  approved_by?: UUID;
  approved_at?: ISODateTime;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Audit Log types
export interface AuditLog {
  id: UUID;
  user_id?: UUID;
  action: string;
  resource_type: string;
  resource_id?: string;
  description?: string;
  ip_address?: string;
  user_agent?: string;
  request_id?: string;
  success: boolean;
  error_message?: string;
  metadata: Record<string, unknown>;
  created_at: ISODateTime;
  updated_at: ISODateTime;
}

// Dashboard types
export interface DashboardStats {
  total_appointments: number;
  upcoming_appointments: number;
  recent_medical_records: number;
  recent_vital_signs: number;
  unread_notifications: number;
}

export interface DashboardData {
  stats: DashboardStats;
  upcoming_appointments: Appointment[];
  recent_medical_records: MedicalRecord[];
  recent_vital_signs: VitalSigns[];
  recent_notifications: Notification[];
  health_insights?: AIAssessment[];
}