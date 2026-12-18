"""Seed data for roles."""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Role, UserRole


ROLES_DATA = [
    {
        "id": uuid.UUID("00000000-0000-0000-0000-000000000001"),
        "name": UserRole.PATIENT.value,
        "description": "Patient role with access to own health data",
        "permissions": {
            "patients:read": ["own"],
            "patients:write": ["own"],
            "appointments:read": ["own"],
            "appointments:write": ["own"],
            "medical_records:read": ["own"],
            "vital_signs:read": ["own"],
            "vital_signs:write": ["own"],
            "documents:read": ["own"],
            "documents:write": ["own"],
            "notifications:read": ["own"],
            "ai_assessments:read": ["own"],
            "ai_assessments:write": ["own"],
        },
        "is_system": True,
    },
    {
        "id": uuid.UUID("00000000-0000-0000-0000-000000000002"),
        "name": UserRole.DOCTOR.value,
        "description": "Doctor role with access to assigned patients",
        "permissions": {
            "patients:read": ["assigned"],
            "patients:write": ["assigned"],
            "appointments:read": ["own", "assigned_patients"],
            "appointments:write": ["own"],
            "medical_records:read": ["assigned_patients"],
            "medical_records:write": ["own"],
            "diagnoses:read": ["assigned_patients"],
            "diagnoses:write": ["own"],
            "prescriptions:read": ["assigned_patients"],
            "prescriptions:write": ["own"],
            "clinical_notes:read": ["assigned_patients"],
            "clinical_notes:write": ["own"],
            "vital_signs:read": ["assigned_patients"],
            "documents:read": ["assigned_patients"],
            "notifications:read": ["own"],
            "ai_assessments:read": ["assigned_patients"],
        },
        "is_system": True,
    },
    {
        "id": uuid.UUID("00000000-0000-0000-0000-000000000003"),
        "name": UserRole.NURSE.value,
        "description": "Nurse role with access to assigned patients",
        "permissions": {
            "patients:read": ["assigned"],
            "appointments:read": ["assigned_patients"],
            "vital_signs:read": ["assigned_patients"],
            "vital_signs:write": ["own"],
            "nursing_assessments:read": ["assigned_patients"],
            "nursing_assessments:write": ["own"],
            "medication_administrations:read": ["assigned_patients"],
            "medication_administrations:write": ["own"],
            "clinical_notes:read": ["assigned_patients"],
            "documents:read": ["assigned_patients"],
            "notifications:read": ["own"],
            "ai_assessments:read": ["assigned_patients"],
        },
        "is_system": True,
    },
    {
        "id": uuid.UUID("00000000-0000-0000-0000-000000000004"),
        "name": UserRole.ADMIN.value,
        "description": "Administrator role with full system access",
        "permissions": {
            "users:read": ["all"],
            "users:write": ["all"],
            "roles:read": ["all"],
            "roles:write": ["all"],
            "patients:read": ["all"],
            "patients:write": ["all"],
            "doctors:read": ["all"],
            "doctors:write": ["all"],
            "nurses:read": ["all"],
            "nurses:write": ["all"],
            "appointments:read": ["all"],
            "appointments:write": ["all"],
            "medical_records:read": ["all"],
            "medical_records:write": ["all"],
            "diagnoses:read": ["all"],
            "diagnoses:write": ["all"],
            "prescriptions:read": ["all"],
            "prescriptions:write": ["all"],
            "clinical_notes:read": ["all"],
            "clinical_notes:write": ["all"],
            "vital_signs:read": ["all"],
            "vital_signs:write": ["all"],
            "nursing_assessments:read": ["all"],
            "nursing_assessments:write": ["all"],
            "medication_administrations:read": ["all"],
            "medication_administrations:write": ["all"],
            "documents:read": ["all"],
            "documents:write": ["all"],
            "notifications:read": ["all"],
            "notifications:write": ["all"],
            "ai_assessments:read": ["all"],
            "ai_assessments:write": ["all"],
            "audit_logs:read": ["all"],
            "system:admin": ["all"],
        },
        "is_system": True,
    },
]


async def seed_roles(db: AsyncSession) -> None:
    """Seed roles into the database."""
    for role_data in ROLES_DATA:
        # Check if role already exists
        stmt = select(Role).where(Role.id == role_data["id"])
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()

        if not existing:
            role = Role(**role_data)
            db.add(role)
            print(f"Created role: {role_data['name']}")
        else:
            print(f"Role already exists: {role_data['name']}")

    await db.commit()
    print("Roles seeded successfully")