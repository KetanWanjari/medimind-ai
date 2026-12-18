"""Admin schemas."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class AdminStats(BaseModel):
    total_users: int
    active_patients: int
    staff_members: int
    appointments_today: int
    appointments_scheduled: int
    appointments_completed: int
    appointments_cancelled: int
    appointments_no_show: int


class AdminDashboardResponse(BaseModel):
    stats: AdminStats