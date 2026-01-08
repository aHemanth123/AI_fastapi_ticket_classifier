from enum import Enum
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# ---------- ENUMS ----------

class TicketCategory(str, Enum):
    Billing = "Billing"
    Technical = "Technical"
    Account = "Account"
    General = "General"


class TicketPriority(str, Enum):
    Low = "Low"
    Medium = "Medium"
    High = "High"
    Critical = "Critical"


# ---------- REQUEST SCHEMAS ----------

class TicketCreateRequest(BaseModel):
    text: str = Field(..., min_length=5, max_length=5000)


class TicketUpdateRequest(BaseModel):
    category: TicketCategory
    priority: TicketPriority


# ---------- AI RESPONSE SCHEMA (THIS WAS MISSING) ----------

class TicketAIResponse(BaseModel):
    category: TicketCategory
    priority: TicketPriority
    confidence_score: float = Field(..., ge=0.0, le=1.0)


# ---------- API RESPONSE SCHEMA ----------

class TicketResponse(BaseModel):
    id: UUID
    text: str
    category: TicketCategory
    priority: TicketPriority
    confidence_score: float
    created_at: datetime

    class Config:
        from_attributes = True
