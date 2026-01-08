import enum
from uuid import uuid4
from datetime import datetime

from sqlalchemy import Column, Enum, Float, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class TicketCategory(enum.Enum):
    Billing = "Billing"
    Technical = "Technical"
    Account = "Account"
    General = "General"


class TicketPriority(enum.Enum):
    Low = "Low"
    Medium = "Medium"
    High = "High"
    Critical = "Critical"


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    text = Column(Text, nullable=False)
    category = Column(Enum(TicketCategory, name="ticket_category"), nullable=False)
    priority = Column(Enum(TicketPriority, name="ticket_priority"), nullable=False)
    confidence_score = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
