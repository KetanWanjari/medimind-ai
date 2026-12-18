"""Initial schema migration.

Revision ID: 0001
Revises:
Create Date: 2026-12-03

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '0001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create enum types
    user_role = postgresql.ENUM('patient', 'doctor', 'nurse', 'admin', name='userrole', create_type=False)
    user_role.create(op.get_bind(), checkfirst=True)

    user_status = postgresql.ENUM('active', 'inactive', 'suspended', 'pending_verification', name='userstatus', create_type=False)
    user_status.create(op.get_bind(), checkfirst=True)

    blood_type = postgresql.ENUM('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-', 'unknown', name='bloodtype', create_type=False)
    blood_type.create(op.get_bind(), checkfirst=True)

    specialization = postgresql.ENUM(
        'cardiology', 'dermatology', 'endocrinology', 'gastroenterology', 'general_practice',
        'gynecology', 'neurology', 'oncology', 'orthopedics', 'pediatrics', 'psychiatry',
        'radiology', 'urology', 'internal_medicine', 'emergency_medicine', 'family_medicine',
        'geriatrics', 'nephrology', 'pulmonology', 'rheumatology',
        name='specialization', create_type=False
    )
    specialization.create(op.get_bind(), checkfirst=True)

    appointment_status = postgresql.ENUM(
        'scheduled', 'confirmed', 'checked_in', 'in_progress', 'completed',
        'cancelled', 'no_show', 'rescheduled',
        name='appointmentstatus', create_type=False
    )
    appointment_status.create(op.get_bind(), checkfirst=True)

    appointment_type = postgresql.ENUM(
        'consultation', 'follow_up', 'routine_checkup', 'emergency', 'telehealth',
        'procedure', 'lab_work', 'imaging', 'vaccination', 'pre_operative', 'post_operative',
        name='appointmenttype', create_type=False
    )
    appointment_type.create(op.get_bind(), checkfirst=True)

    diagnosis_status = postgresql.ENUM(
        'provisional', 'confirmed', 'ruled_out', 'chronic', 'resolved',
        name='diagnosisstatus', create_type=False
    )
    diagnosis_status.create(op.get_bind(), checkfirst=True)

    prescription_status = postgresql.ENUM(
        'active', 'completed', 'cancelled', 'expired', 'on_hold',
        name='prescriptionstatus', create_type=False
    )
    prescription_status.create(op.get_bind(), checkfirst=True)

    allergy_severity = postgresql.ENUM(
        'mild', 'moderate', 'severe', 'life_threatening', 'unknown',
        name='allergyseverity', create_type=False
    )
    allergy_severity.create(op.get_bind(), checkfirst=True)

    allergy_type = postgresql.ENUM(
        'drug', 'food', 'environmental', 'latex', 'other',
        name='allergytype', create_type=False
    )
    allergy_type.create(op.get_bind(), checkfirst=True)

    document_type = postgresql.ENUM(
        'lab_result', 'imaging_report', 'discharge_summary', 'referral_letter',
        'insurance_card', 'consent_form', 'advance_directive', 'vaccination_record',
        'prescription', 'medical_certificate', 'other',
        name='documenttype', create_type=False
    )
    document_type.create(op.get_bind(), checkfirst=True)

    document_status = postgresql.ENUM(
        'uploaded', 'processing', 'processed', 'failed', 'archived',
        name='documentstatus', create_type=False
    )
    document_status.create(op.get_bind(), checkfirst=True)

    notification_type = postgresql.ENUM(
        'appointment_reminder', 'appointment_confirmed', 'appointment_cancelled',
        'appointment_rescheduled', 'lab_result_ready', 'prescription_ready',
        'prescription_refill', 'message_received', 'document_uploaded',
        'document_verified', 'vital_signs_alert', 'follow_up_required',
        'ai_assessment_ready', 'system_alert', 'account_update',
        'password_changed', 'login_alert',
        name='notificationtype', create_type=False
    )
    notification_type.create(op.get_bind(), checkfirst=True)

    notification_priority = postgresql.ENUM(
        'low', 'normal', 'high', 'urgent',
        name='notificationpriority', create_type=False
    )
    notification_priority.create(op.get_bind(), checkfirst=True)

    ai_assessment_type = postgresql.ENUM(
        'health_risk', 'trend_analysis', 'document_summary', 'medication_review',
        name='aiassessmenttype', create_type=False
    )
    ai_assessment_type.create(op.get_bind(), checkfirst=True)

    ai_assessment_status = postgresql.ENUM(
        'pending', 'processing', 'completed', 'failed', 'review_required',
        name='aiassessmentstatus', create_type=False
    )
    ai_assessment_status.create(op.get_bind(), checkfirst=True)

    # Create roles table
    op.create_table(
        'roles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('name', sa.String(length=50), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=True),
        sa.Column('permissions', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('is_system', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_index('ix_roles_name', 'roles', ['name'], unique=True)

    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('username', sa.String(length=100), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('date_of_birth', sa.DateTime(timezone=True), nullable=True),
        sa.Column('gender', sa.String(length=20), nullable=True),
        sa.Column('address', sa.String(length=500), nullable=True),
        sa.Column('emergency_contact', sa.String(length=255), nullable=True),
        sa.Column('emergency_phone', sa.String(length=20), nullable=True),
        sa.Column('status', user_status, server_default=sa.text("'pending_verification'::userstatus"), nullable=False),
        sa.Column('email_verified', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('email_verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('phone_verified', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('last_login_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_login_ip', sa.String(length=45), nullable=True),
        sa.Column('failed_login_attempts', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('locked_until', sa.DateTime(timezone=True), nullable=True),
        sa.Column('role_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('two_factor_enabled', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('two_factor_secret', sa.String(length=255), nullable=True),
        sa.Column('backup_codes', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('preferences', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('timezone', sa.String(length=50), server_default=sa.text("'UTC'"), nullable=False),
        sa.Column('language', sa.String(length=10), server_default=sa.text("'en'"), nullable=False),
        sa.ForeignKeyConstraint(['role_id'], ['roles.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
        sa.UniqueConstraint('username')
    )
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_username', 'users', ['username'], unique=True)
    op.create_index('ix_users_email_status', 'users', ['email', 'status'])
    op.create_index('ix_users_role_status', 'users', ['role_id', 'status'])
    op.create_index('ix_users_deleted', 'users', ['is_deleted'])

    # Create refresh_tokens table
    op.create_table(
        'refresh_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('token_hash', sa.String(length=255), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('revoked', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('replaced_by_token_hash', sa.String(length=255), nullable=True),
        sa.Column('user_agent', sa.String(length=500), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_refresh_tokens_token_hash', 'refresh_tokens', ['token_hash'])
    op.create_index('ix_refresh_tokens_user_id', 'refresh_tokens', ['user_id'])
    op.create_index('ix_refresh_tokens_expires_at', 'refresh_tokens', ['expires_at'])
    op.create_index('ix_refresh_tokens_user_expires', 'refresh_tokens', ['user_id', 'expires_at'])
    op.create_index('ix_refresh_tokens_active', 'refresh_tokens', ['user_id', 'revoked', 'expires_at'])

    # Create password_reset_tokens table
    op.create_table(
        'password_reset_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('token_hash', sa.String(length=255), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('used', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_password_reset_tokens_token_hash', 'password_reset_tokens', ['token_hash'])
    op.create_index('ix_password_reset_tokens_user_id', 'password_reset_tokens', ['user_id'])
    op.create_index('ix_password_reset_tokens_user_active', 'password_reset_tokens', ['user_id', 'used', 'expires_at'])

    # Create email_verification_tokens table
    op.create_table(
        'email_verification_tokens',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('token_hash', sa.String(length=255), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('verified', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_email_verification_tokens_token_hash', 'email_verification_tokens', ['token_hash'])
    op.create_index('ix_email_verification_tokens_user_id', 'email_verification_tokens', ['user_id'])
    op.create_index('ix_email_verification_tokens_user_active', 'email_verification_tokens', ['user_id', 'verified', 'expires_at'])

    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('resource_type', sa.String(length=100), nullable=False),
        sa.Column('resource_id', sa.String(length=100), nullable=True),
        sa.Column('description', sa.String(length=1000), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.String(length=500), nullable=True),
        sa.Column('request_id', sa.String(length=100), nullable=True),
        sa.Column('success', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('error_message', sa.String(length=500), nullable=True),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audit_logs_user_id', 'audit_logs', ['user_id'])
    op.create_index('ix_audit_logs_action', 'audit_logs', ['action'])
    op.create_index('ix_audit_logs_resource_type', 'audit_logs', ['resource_type'])
    op.create_index('ix_audit_logs_resource_id', 'audit_logs', ['resource_id'])
    op.create_index('ix_audit_logs_request_id', 'audit_logs', ['request_id'])
    op.create_index('ix_audit_logs_user_action', 'audit_logs', ['user_id', 'action', 'created_at'])
    op.create_index('ix_audit_logs_resource', 'audit_logs', ['resource_type', 'resource_id', 'created_at'])
    op.create_index('ix_audit_logs_created', 'audit_logs', ['created_at'])

    # Create doctor_profiles table
    op.create_table(
        'doctor_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('employee_id', sa.String(length=50), nullable=False),
        sa.Column('license_number', sa.String(length=100), nullable=False),
        sa.Column('license_state', sa.String(length=100), nullable=False),
        sa.Column('license_expiry', sa.DateTime(timezone=True), nullable=False),
        sa.Column('dea_number', sa.String(length=50), nullable=True),
        sa.Column('npi_number', sa.String(length=20), nullable=True),
        sa.Column('primary_specialization', specialization, nullable=False),
        sa.Column('secondary_specializations', postgresql.ARRAY(specialization), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('sub_specializations', postgresql.ARRAY(sa.String(length=100)), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('years_of_experience', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('medical_school', sa.String(length=255), nullable=True),
        sa.Column('graduation_year', sa.Integer(), nullable=True),
        sa.Column('residency_program', sa.String(length=255), nullable=True),
        sa.Column('fellowship_program', sa.String(length=255), nullable=True),
        sa.Column('board_certifications', postgresql.ARRAY(sa.String(length=255)), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('department', sa.String(length=100), nullable=True),
        sa.Column('office_location', sa.String(length=255), nullable=True),
        sa.Column('office_phone', sa.String(length=20), nullable=True),
        sa.Column('accepts_new_patients', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('telehealth_available', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('availability_schedule', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('appointment_duration_minutes', sa.Integer(), server_default=sa.text('30'), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('on_leave', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('leave_reason', sa.String(length=500), nullable=True),
        sa.Column('leave_until', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('employee_id'),
        sa.UniqueConstraint('license_number'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_doctor_profiles_user_id', 'doctor_profiles', ['user_id'])
    op.create_index('ix_doctor_profiles_employee_id', 'doctor_profiles', ['employee_id'])
    op.create_index('ix_doctor_profiles_license_number', 'doctor_profiles', ['license_number'])
    op.create_index('ix_doctor_profiles_dea_number', 'doctor_profiles', ['dea_number'])
    op.create_index('ix_doctor_profiles_npi_number', 'doctor_profiles', ['npi_number'])
    op.create_index('ix_doctor_profiles_specialization_active', 'doctor_profiles', ['primary_specialization', 'is_active'])
    op.create_index('ix_doctor_profiles_license_expiry', 'doctor_profiles', ['license_expiry'])

    # Create patient_profiles table
    op.create_table(
        'patient_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_number', sa.String(length=50), nullable=False),
        sa.Column('blood_type', blood_type, server_default=sa.text("'unknown'::bloodtype"), nullable=False),
        sa.Column('height_cm', sa.Float(), nullable=True),
        sa.Column('weight_kg', sa.Float(), nullable=True),
        sa.Column('bmi', sa.Float(), nullable=True),
        sa.Column('emergency_contact_name', sa.String(length=255), nullable=True),
        sa.Column('emergency_contact_relationship', sa.String(length=100), nullable=True),
        sa.Column('emergency_contact_phone', sa.String(length=20), nullable=True),
        sa.Column('insurance_provider', sa.String(length=255), nullable=True),
        sa.Column('insurance_policy_number', sa.String(length=100), nullable=True),
        sa.Column('insurance_group_number', sa.String(length=100), nullable=True),
        sa.Column('primary_care_doctor_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('preferred_pharmacy', sa.String(length=255), nullable=True),
        sa.Column('preferred_hospital', sa.String(length=255), nullable=True),
        sa.Column('consent_share_data', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('consent_research', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('consent_marketing', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('communication_preferences', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.ForeignKeyConstraint(['primary_care_doctor_id'], ['doctor_profiles.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('patient_number'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_patient_profiles_user_id', 'patient_profiles', ['user_id'])
    op.create_index('ix_patient_profiles_patient_number', 'patient_profiles', ['patient_number'])
    op.create_index('ix_patient_profiles_primary_care_doctor', 'patient_profiles', ['primary_care_doctor_id'])
    op.create_index('ix_patient_profiles_user_active', 'patient_profiles', ['user_id', 'is_deleted'])

    # Create nurse_profiles table
    op.create_table(
        'nurse_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('employee_id', sa.String(length=50), nullable=False),
        sa.Column('license_number', sa.String(length=100), nullable=False),
        sa.Column('license_state', sa.String(length=100), nullable=False),
        sa.Column('license_expiry', sa.DateTime(timezone=True), nullable=False),
        sa.Column('nursing_degree', sa.String(length=100), nullable=True),
        sa.Column('graduation_year', sa.Integer(), nullable=True),
        sa.Column('certifications', postgresql.ARRAY(sa.String(length=255)), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('specializations', postgresql.ARRAY(sa.String(length=100)), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('department', sa.String(length=100), nullable=True),
        sa.Column('unit', sa.String(length=100), nullable=True),
        sa.Column('shift', sa.String(length=50), nullable=True),
        sa.Column('years_of_experience', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('on_leave', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('leave_reason', sa.String(length=500), nullable=True),
        sa.Column('leave_until', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('employee_id'),
        sa.UniqueConstraint('license_number'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_nurse_profiles_user_id', 'nurse_profiles', ['user_id'])
    op.create_index('ix_nurse_profiles_employee_id', 'nurse_profiles', ['employee_id'])
    op.create_index('ix_nurse_profiles_license_number', 'nurse_profiles', ['license_number'])
    op.create_index('ix_nurse_profiles_dept_active', 'nurse_profiles', ['department', 'is_active'])
    op.create_index('ix_nurse_profiles_license_expiry', 'nurse_profiles', ['license_expiry'])

    # Create nurse_patient_assignments table
    op.create_table(
        'nurse_patient_assignments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('nurse_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('assigned_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('assigned_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('is_primary', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['assigned_by'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['nurse_id'], ['nurse_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('nurse_id', 'patient_id', name='uq_nurse_patient_assignment')
    )
    op.create_index('ix_nurse_patient_assignments_nurse_id', 'nurse_patient_assignments', ['nurse_id'])
    op.create_index('ix_nurse_patient_assignments_patient_id', 'nurse_patient_assignments', ['patient_id'])
    op.create_index('ix_nurse_patient_active', 'nurse_patient_assignments', ['nurse_id', 'patient_id'])

    # Create appointments table
    op.create_table(
        'appointments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('appointment_number', sa.String(length=50), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('doctor_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('nurse_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('appointment_type', appointment_type, server_default=sa.text("'consultation'::appointmenttype"), nullable=False),
        sa.Column('status', appointment_status, server_default=sa.text("'scheduled'::appointmentstatus"), nullable=False),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('duration_minutes', sa.Integer(), server_default=sa.text('30'), nullable=False),
        sa.Column('check_in_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('cancelled_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('cancelled_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('cancellation_reason', sa.Text(), nullable=True),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('room_number', sa.String(length=50), nullable=True),
        sa.Column('is_telehealth', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('telehealth_link', sa.String(length=500), nullable=True),
        sa.Column('chief_complaint', sa.Text(), nullable=True),
        sa.Column('reason_for_visit', sa.Text(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('follow_up_required', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('follow_up_notes', sa.Text(), nullable=True),
        sa.Column('follow_up_within_days', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['cancelled_by'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctor_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['nurse_id'], ['nurse_profiles.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('appointment_number'),
        sa.UniqueConstraint('doctor_id', 'scheduled_at', 'duration_minutes', name='uq_doctor_time_slot')
    )
    op.create_index('ix_appointments_appointment_number', 'appointments', ['appointment_number'])
    op.create_index('ix_appointments_patient_id', 'appointments', ['patient_id'])
    op.create_index('ix_appointments_doctor_id', 'appointments', ['doctor_id'])
    op.create_index('ix_appointments_nurse_id', 'appointments', ['nurse_id'])
    op.create_index('ix_appointments_status', 'appointments', ['status'])
    op.create_index('ix_appointments_scheduled_at', 'appointments', ['scheduled_at'])
    op.create_index('ix_appointments_patient_scheduled', 'appointments', ['patient_id', 'scheduled_at'])
    op.create_index('ix_appointments_doctor_scheduled', 'appointments', ['doctor_id', 'scheduled_at'])
    op.create_index('ix_appointments_status_scheduled', 'appointments', ['status', 'scheduled_at'])

    # Create medical_records table
    op.create_table(
        'medical_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('record_number', sa.String(length=50), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('doctor_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('appointment_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('record_type', sa.String(length=100), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('symptoms', postgresql.ARRAY(sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('findings', sa.Text(), nullable=True),
        sa.Column('assessment', sa.Text(), nullable=True),
        sa.Column('plan', sa.Text(), nullable=True),
        sa.Column('icd10_codes', postgresql.ARRAY(sa.String(length=20)), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('is_confidential', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('reviewed_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(['appointment_id'], ['appointments.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctor_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['reviewed_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('record_number')
    )
    op.create_index('ix_medical_records_record_number', 'medical_records', ['record_number'])
    op.create_index('ix_medical_records_patient_id', 'medical_records', ['patient_id'])
    op.create_index('ix_medical_records_doctor_id', 'medical_records', ['doctor_id'])
    op.create_index('ix_medical_records_appointment_id', 'medical_records', ['appointment_id'])
    op.create_index('ix_medical_records_patient_date', 'medical_records', ['patient_id', 'created_at'])
    op.create_index('ix_medical_records_doctor_date', 'medical_records', ['doctor_id', 'created_at'])

    # Create diagnoses table
    op.create_table(
        'diagnoses',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('medical_record_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('doctor_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('icd10_code', sa.String(length=20), nullable=False),
        sa.Column('icd10_description', sa.String(length=500), nullable=False),
        sa.Column('diagnosis_name', sa.String(length=255), nullable=False),
        sa.Column('status', diagnosis_status, server_default=sa.text("'provisional'::diagnosisstatus"), nullable=False),
        sa.Column('onset_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('resolved_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('severity', sa.String(length=50), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctor_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['medical_record_id'], ['medical_records.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_diagnoses_medical_record_id', 'diagnoses', ['medical_record_id'])
    op.create_index('ix_diagnoses_patient_id', 'diagnoses', ['patient_id'])
    op.create_index('ix_diagnoses_doctor_id', 'diagnoses', ['doctor_id'])
    op.create_index('ix_diagnoses_icd10_code', 'diagnoses', ['icd10_code'])
    op.create_index('ix_diagnoses_patient_status', 'diagnoses', ['patient_id', 'status'])

    # Create prescriptions table
    op.create_table(
        'prescriptions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('prescription_number', sa.String(length=50), nullable=False),
        sa.Column('medical_record_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('doctor_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('medication_name', sa.String(length=255), nullable=False),
        sa.Column('generic_name', sa.String(length=255), nullable=True),
        sa.Column('strength', sa.String(length=100), nullable=False),
        sa.Column('dosage_form', sa.String(length=100), nullable=False),
        sa.Column('route', sa.String(length=100), nullable=False),
        sa.Column('frequency', sa.String(length=100), nullable=False),
        sa.Column('duration_days', sa.Integer(), nullable=True),
        sa.Column('quantity', sa.Integer(), nullable=False),
        sa.Column('refills_allowed', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('refills_remaining', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('instructions', sa.Text(), nullable=True),
        sa.Column('special_instructions', sa.Text(), nullable=True),
        sa.Column('prescribed_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', prescription_status, server_default=sa.text("'active'::prescriptionstatus"), nullable=False),
        sa.Column('is_controlled_substance', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('dea_schedule', sa.String(length=10), nullable=True),
        sa.Column('pharmacy_name', sa.String(length=255), nullable=True),
        sa.Column('pharmacy_phone', sa.String(length=20), nullable=True),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctor_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['medical_record_id'], ['medical_records.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('prescription_number')
    )
    op.create_index('ix_prescriptions_prescription_number', 'prescriptions', ['prescription_number'])
    op.create_index('ix_prescriptions_medical_record_id', 'prescriptions', ['medical_record_id'])
    op.create_index('ix_prescriptions_patient_id', 'prescriptions', ['patient_id'])
    op.create_index('ix_prescriptions_doctor_id', 'prescriptions', ['doctor_id'])
    op.create_index('ix_prescriptions_patient_status', 'prescriptions', ['patient_id', 'status'])
    op.create_index('ix_prescriptions_doctor_date', 'prescriptions', ['doctor_id', 'prescribed_at'])

    # Create medications table
    op.create_table(
        'medications',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('prescription_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('medication_name', sa.String(length=255), nullable=False),
        sa.Column('generic_name', sa.String(length=255), nullable=True),
        sa.Column('strength', sa.String(length=100), nullable=False),
        sa.Column('dosage_form', sa.String(length=100), nullable=False),
        sa.Column('route', sa.String(length=100), nullable=False),
        sa.Column('frequency', sa.String(length=100), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('stopped_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('stop_reason', sa.Text(), nullable=True),
        sa.Column('prescribed_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('prescribing_doctor_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['prescription_id'], ['prescriptions.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['prescribed_by'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['prescribing_doctor_id'], ['doctor_profiles.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_medications_patient_id', 'medications', ['patient_id'])
    op.create_index('ix_medications_prescription_id', 'medications', ['prescription_id'])
    op.create_index('ix_medications_patient_active', 'medications', ['patient_id', 'is_active'])

    # Create allergies table
    op.create_table(
        'allergies',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('allergen', sa.String(length=255), nullable=False),
        sa.Column('allergen_type', allergy_type, server_default=sa.text("'other'::allergytype"), nullable=False),
        sa.Column('severity', allergy_severity, server_default=sa.text("'unknown'::allergyseverity"), nullable=False),
        sa.Column('reaction', sa.Text(), nullable=True),
        sa.Column('symptoms', postgresql.ARRAY(sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('onset_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('diagnosed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('verified', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('verified_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['verified_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('patient_id', 'allergen', name='uq_patient_allergen')
    )
    op.create_index('ix_allergies_patient_id', 'allergies', ['patient_id'])
    op.create_index('ix_allergies_allergen', 'allergies', ['allergen'])
    op.create_index('ix_allergies_patient_active', 'allergies', ['patient_id', 'is_active'])

    # Create vital_signs table
    op.create_table(
        'vital_signs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('recorded_by_nurse_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('appointment_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('temperature_celsius', sa.Float(), nullable=True),
        sa.Column('heart_rate_bpm', sa.Integer(), nullable=True),
        sa.Column('respiratory_rate_bpm', sa.Integer(), nullable=True),
        sa.Column('systolic_bp_mmhg', sa.Integer(), nullable=True),
        sa.Column('diastolic_bp_mmhg', sa.Integer(), nullable=True),
        sa.Column('oxygen_saturation_pct', sa.Float(), nullable=True),
        sa.Column('weight_kg', sa.Float(), nullable=True),
        sa.Column('height_cm', sa.Float(), nullable=True),
        sa.Column('bmi', sa.Float(), nullable=True),
        sa.Column('pain_scale', sa.Integer(), nullable=True),
        sa.Column('glasgow_coma_scale', sa.Integer(), nullable=True),
        sa.Column('position', sa.String(length=50), nullable=True),
        sa.Column('site', sa.String(length=50), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('recorded_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['appointment_id'], ['appointments.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['recorded_by_nurse_id'], ['nurse_profiles.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint('temperature_celsius >= 30 AND temperature_celsius <= 45', name='ck_temperature_range'),
        sa.CheckConstraint('heart_rate_bpm >= 20 AND heart_rate_bpm <= 250', name='ck_heart_rate_range'),
        sa.CheckConstraint('systolic_bp_mmhg >= 50 AND systolic_bp_mmhg <= 300', name='ck_systolic_bp_range'),
        sa.CheckConstraint('diastolic_bp_mmhg >= 20 AND diastolic_bp_mmhg <= 200', name='ck_diastolic_bp_range'),
        sa.CheckConstraint('oxygen_saturation_pct >= 50 AND oxygen_saturation_pct <= 100', name='ck_o2_sat_range'),
        sa.CheckConstraint('pain_scale >= 0 AND pain_scale <= 10', name='ck_pain_scale_range'),
        sa.CheckConstraint('glasgow_coma_scale >= 3 AND glasgow_coma_scale <= 15', name='ck_gcs_range')
    )
    op.create_index('ix_vital_signs_patient_id', 'vital_signs', ['patient_id'])
    op.create_index('ix_vital_signs_recorded_by_nurse_id', 'vital_signs', ['recorded_by_nurse_id'])
    op.create_index('ix_vital_signs_appointment_id', 'vital_signs', ['appointment_id'])
    op.create_index('ix_vital_signs_recorded_at', 'vital_signs', ['recorded_at'])
    op.create_index('ix_vital_signs_patient_recorded', 'vital_signs', ['patient_id', 'recorded_at'])

    # Create nursing_assessments table
    op.create_table(
        'nursing_assessments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('assessment_number', sa.String(length=50), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('nurse_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('appointment_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('assessment_type', sa.String(length=100), nullable=False),
        sa.Column('subjective', sa.Text(), nullable=True),
        sa.Column('objective', sa.Text(), nullable=True),
        sa.Column('assessment', sa.Text(), nullable=True),
        sa.Column('plan', sa.Text(), nullable=True),
        sa.Column('fall_risk_score', sa.Integer(), nullable=True),
        sa.Column('pressure_ulcer_risk_score', sa.Integer(), nullable=True),
        sa.Column('nutritional_risk_score', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=50), server_default=sa.text("'draft'"), nullable=False),
        sa.ForeignKeyConstraint(['appointment_id'], ['appointments.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['nurse_id'], ['nurse_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('assessment_number')
    )
    op.create_index('ix_nursing_assessments_assessment_number', 'nursing_assessments', ['assessment_number'])
    op.create_index('ix_nursing_assessments_patient_id', 'nursing_assessments', ['patient_id'])
    op.create_index('ix_nursing_assessments_nurse_id', 'nursing_assessments', ['nurse_id'])
    op.create_index('ix_nursing_assessments_appointment_id', 'nursing_assessments', ['appointment_id'])
    op.create_index('ix_nursing_assessments_patient_date', 'nursing_assessments', ['patient_id', 'created_at'])
    op.create_index('ix_nursing_assessments_nurse_date', 'nursing_assessments', ['nurse_id', 'created_at'])

    # Create clinical_notes table
    op.create_table(
        'clinical_notes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('note_number', sa.String(length=50), nullable=False),
        sa.Column('medical_record_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('doctor_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('note_type', sa.String(length=100), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('subjective', sa.Text(), nullable=True),
        sa.Column('objective', sa.Text(), nullable=True),
        sa.Column('assessment', sa.Text(), nullable=True),
        sa.Column('plan', sa.Text(), nullable=True),
        sa.Column('is_confidential', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('signed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('signed_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctor_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['medical_record_id'], ['medical_records.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['signed_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('note_number')
    )
    op.create_index('ix_clinical_notes_note_number', 'clinical_notes', ['note_number'])
    op.create_index('ix_clinical_notes_medical_record_id', 'clinical_notes', ['medical_record_id'])
    op.create_index('ix_clinical_notes_patient_id', 'clinical_notes', ['patient_id'])
    op.create_index('ix_clinical_notes_doctor_id', 'clinical_notes', ['doctor_id'])
    op.create_index('ix_clinical_notes_patient_date', 'clinical_notes', ['patient_id', 'created_at'])
    op.create_index('ix_clinical_notes_doctor_date', 'clinical_notes', ['doctor_id', 'created_at'])

    # Create medication_administrations table
    op.create_table(
        'medication_administrations',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('administration_number', sa.String(length=50), nullable=False),
        sa.Column('prescription_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('administered_by_nurse_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('medication_name', sa.String(length=255), nullable=False),
        sa.Column('strength', sa.String(length=100), nullable=False),
        sa.Column('dosage_form', sa.String(length=100), nullable=False),
        sa.Column('route', sa.String(length=100), nullable=False),
        sa.Column('dose_given', sa.String(length=100), nullable=False),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('administered_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(length=50), server_default=sa.text("'scheduled'"), nullable=False),
        sa.Column('site', sa.String(length=100), nullable=True),
        sa.Column('method', sa.String(length=100), nullable=True),
        sa.Column('verified_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('refusal_reason', sa.Text(), nullable=True),
        sa.Column('hold_reason', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['administered_by_nurse_id'], ['nurse_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['prescription_id'], ['prescriptions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['verified_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('administration_number')
    )
    op.create_index('ix_medication_administrations_administration_number', 'medication_administrations', ['administration_number'])
    op.create_index('ix_medication_administrations_prescription_id', 'medication_administrations', ['prescription_id'])
    op.create_index('ix_medication_administrations_patient_id', 'medication_administrations', ['patient_id'])
    op.create_index('ix_medication_administrations_nurse_id', 'medication_administrations', ['administered_by_nurse_id'])
    op.create_index('ix_medication_administrations_patient_scheduled', 'medication_administrations', ['patient_id', 'scheduled_at'])
    op.create_index('ix_medication_administrations_nurse_scheduled', 'medication_administrations', ['administered_by_nurse_id', 'scheduled_at'])
    op.create_index('ix_medication_administrations_status_scheduled', 'medication_administrations', ['status', 'scheduled_at'])

    # Create uploaded_documents table
    op.create_table(
        'uploaded_documents',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_deleted', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('document_number', sa.String(length=50), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('uploaded_by_user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('original_filename', sa.String(length=255), nullable=False),
        sa.Column('stored_filename', sa.String(length=255), nullable=False),
        sa.Column('file_path', sa.String(length=500), nullable=False),
        sa.Column('file_size_bytes', sa.Integer(), nullable=False),
        sa.Column('mime_type', sa.String(length=100), nullable=False),
        sa.Column('file_extension', sa.String(length=20), nullable=False),
        sa.Column('file_hash', sa.String(length=64), nullable=False),
        sa.Column('document_type', document_type, server_default=sa.text("'other'::documenttype"), nullable=False),
        sa.Column('document_category', sa.String(length=100), nullable=True),
        sa.Column('status', document_status, server_default=sa.text("'uploaded'::documentstatus"), nullable=False),
        sa.Column('processing_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('processing_completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('processing_error', sa.Text(), nullable=True),
        sa.Column('extracted_text', sa.Text(), nullable=True),
        sa.Column('extracted_metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('ai_summary', sa.Text(), nullable=True),
        sa.Column('ai_key_findings', postgresql.ARRAY(sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('requires_verification', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('verified', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('verified_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_confidential', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('access_level', sa.String(length=50), server_default=sa.text("'patient_care_team'"), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['uploaded_by_user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['verified_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('document_number'),
        sa.UniqueConstraint('stored_filename')
    )
    op.create_index('ix_uploaded_documents_document_number', 'uploaded_documents', ['document_number'])
    op.create_index('ix_uploaded_documents_patient_id', 'uploaded_documents', ['patient_id'])
    op.create_index('ix_uploaded_documents_uploaded_by', 'uploaded_documents', ['uploaded_by_user_id'])
    op.create_index('ix_uploaded_documents_stored_filename', 'uploaded_documents', ['stored_filename'])
    op.create_index('ix_uploaded_documents_file_hash', 'uploaded_documents', ['file_hash'])
    op.create_index('ix_uploaded_documents_patient_type', 'uploaded_documents', ['patient_id', 'document_type'])
    op.create_index('ix_uploaded_documents_status', 'uploaded_documents', ['status', 'created_at'])

    # Create notifications table
    op.create_table(
        'notifications',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('type', notification_type, nullable=False),
        sa.Column('priority', notification_priority, server_default=sa.text("'normal'::notificationpriority"), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('related_entity_type', sa.String(length=100), nullable=True),
        sa.Column('related_entity_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('is_read', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('read_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('delivered_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('delivery_method', sa.String(length=50), nullable=True),
        sa.Column('action_url', sa.String(length=500), nullable=True),
        sa.Column('action_label', sa.String(length=100), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_notifications_patient_id', 'notifications', ['patient_id'])
    op.create_index('ix_notifications_type', 'notifications', ['type'])
    op.create_index('ix_notifications_is_read', 'notifications', ['is_read'])
    op.create_index('ix_notifications_patient_read', 'notifications', ['patient_id', 'is_read', 'created_at'])
    op.create_index('ix_notifications_patient_type', 'notifications', ['patient_id', 'type'])
    op.create_index('ix_notifications_related_entity', 'notifications', ['related_entity_type', 'related_entity_id'])
    op.create_index('ix_notifications_expires', 'notifications', ['expires_at'])

    # Create ai_assessments table
    op.create_table(
        'ai_assessments',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('assessment_number', sa.String(length=50), nullable=False),
        sa.Column('patient_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('requested_by_user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('assessment_type', ai_assessment_type, nullable=False),
        sa.Column('status', ai_assessment_status, server_default=sa.text("'pending'::aiassessmentstatus"), nullable=False),
        sa.Column('input_data', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('input_data_hash', sa.String(length=64), nullable=False),
        sa.Column('model_name', sa.String(length=100), nullable=False),
        sa.Column('model_version', sa.String(length=50), nullable=False),
        sa.Column('result', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('risk_score', sa.Float(), nullable=True),
        sa.Column('risk_category', sa.String(length=50), nullable=True),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('explanation', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('feature_contributions', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('processing_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('processing_completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('processing_error', sa.Text(), nullable=True),
        sa.Column('requires_clinical_review', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('reviewed', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('reviewed_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('clinical_notes', sa.Text(), nullable=True),
        sa.Column('clinician_agreement', sa.Boolean(), nullable=True),
        sa.Column('disclaimer_shown', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.ForeignKeyConstraint(['patient_id'], ['patient_profiles.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['requested_by_user_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['reviewed_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('assessment_number')
    )
    op.create_index('ix_ai_assessments_assessment_number', 'ai_assessments', ['assessment_number'])
    op.create_index('ix_ai_assessments_patient_id', 'ai_assessments', ['patient_id'])
    op.create_index('ix_ai_assessments_requested_by', 'ai_assessments', ['requested_by_user_id'])
    op.create_index('ix_ai_assessments_patient_type', 'ai_assessments', ['patient_id', 'assessment_type'])
    op.create_index('ix_ai_assessments_status', 'ai_assessments', ['status', 'created_at'])
    op.create_index('ix_ai_assessments_model', 'ai_assessments', ['model_name', 'model_version'])

    # Create model_versions table
    op.create_table(
        'model_versions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('version', sa.String(length=50), nullable=False),
        sa.Column('model_type', sa.String(length=100), nullable=False),
        sa.Column('framework', sa.String(length=50), nullable=False),
        sa.Column('model_path', sa.String(length=500), nullable=False),
        sa.Column('config_path', sa.String(length=500), nullable=True),
        sa.Column('preprocessing_path', sa.String(length=500), nullable=True),
        sa.Column('training_dataset', sa.String(length=255), nullable=False),
        sa.Column('training_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('metrics', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('validation_metrics', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('is_deprecated', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('deprecated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('deprecation_reason', sa.Text(), nullable=True),
        sa.Column('regulatory_status', sa.String(length=100), server_default=sa.text("'research_only'"), nullable=False),
        sa.Column('intended_use', sa.Text(), nullable=False),
        sa.Column('limitations', sa.Text(), nullable=False),
        sa.Column('approved_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['approved_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name', 'version', name='uq_model_version')
    )
    op.create_index('ix_model_versions_name', 'model_versions', ['name'])
    op.create_index('ix_model_versions_active', 'model_versions', ['name', 'is_active'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('model_versions')
    op.drop_table('ai_assessments')
    op.drop_table('notifications')
    op.drop_table('uploaded_documents')
    op.drop_table('medication_administrations')
    op.drop_table('clinical_notes')
    op.drop_table('nursing_assessments')
    op.drop_table('vital_signs')
    op.drop_table('allergies')
    op.drop_table('medications')
    op.drop_table('prescriptions')
    op.drop_table('diagnoses')
    op.drop_table('medical_records')
    op.drop_table('appointments')
    op.drop_table('nurse_patient_assignments')
    op.drop_table('nurse_profiles')
    op.drop_table('doctor_profiles')
    op.drop_table('patient_profiles')
    op.drop_table('audit_logs')
    op.drop_table('email_verification_tokens')
    op.drop_table('password_reset_tokens')
    op.drop_table('refresh_tokens')
    op.drop_table('users')
    op.drop_table('roles')

    # Drop enum types
    enum_names = [
        'userrole', 'userstatus', 'bloodtype', 'specialization',
        'appointmentstatus', 'appointmenttype', 'diagnosisstatus',
        'prescriptionstatus', 'allergyseverity', 'allergytype',
        'documenttype', 'documentstatus', 'notificationtype',
        'notificationpriority', 'aiassessmenttype', 'aiassessmentstatus'
    ]
    for enum_name in enum_names:
        op.execute(f'DROP TYPE IF EXISTS {enum_name}')