from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.ticket import Ticket
from app.services.ai_client import LLaMAClient
from app.core.exceptions import NotFoundException


class TicketService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.ai_client = LLaMAClient()

    async def create_ticket(self, text: str) -> Ticket:
        ai_result = await self.ai_client.classify_ticket(text)

        ticket = Ticket(
            text=text,
            category=ai_result.category,
            priority=ai_result.priority,
            confidence_score=ai_result.confidence_score,
        )

        self.db.add(ticket)
        await self.db.commit()
        await self.db.refresh(ticket)

        return ticket

    async def get_ticket(self, ticket_id: UUID) -> Ticket:
        result = await self.db.execute(
            select(Ticket).where(Ticket.id == ticket_id)
        )
        ticket = result.scalar_one_or_none()

        if not ticket:
            raise NotFoundException("Ticket not found")

        return ticket

    async def update_ticket(
        self,
        ticket_id: UUID,
        category,
        priority,
    ) -> Ticket:
        ticket = await self.get_ticket(ticket_id)

        ticket.category = category
        ticket.priority = priority

        await self.db.commit()
        await self.db.refresh(ticket)

        return ticket

    async def delete_ticket(self, ticket_id: UUID) -> None:
        ticket = await self.get_ticket(ticket_id)

        await self.db.delete(ticket)
        await self.db.commit()
