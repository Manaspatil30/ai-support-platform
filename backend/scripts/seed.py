from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.core.security import get_password_hash
from app.db.session import AsyncSessionLocal
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.enums import DocumentStatus, MessageRole, UserRole
from app.models.message import Message
from app.models.organization import Organization
from app.models.ticket import Ticket
from app.models.user import User


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        existing = await session.execute(select(Organization).where(Organization.name == "Acme Support"))
        organization = existing.scalar_one_or_none()
        if organization is None:
            organization = Organization(name="Acme Support")
            session.add(organization)
            await session.flush()

        users = [
            ("admin@acme.test", "Admin User", UserRole.admin),
            ("agent@acme.test", "Support Agent", UserRole.support_agent),
            ("customer@acme.test", "Customer User", UserRole.customer),
        ]
        created_users: dict[str, User] = {}
        for email, full_name, role in users:
            result = await session.execute(select(User).where(User.email == email))
            user = result.scalar_one_or_none()
            if user is None:
                user = User(
                    organization_id=organization.id,
                    email=email,
                    full_name=full_name,
                    role=role,
                    hashed_password=get_password_hash("password123"),
                )
                session.add(user)
                await session.flush()
            created_users[email] = user

        admin = created_users["admin@acme.test"]
        customer = created_users["customer@acme.test"]

        document_result = await session.execute(select(Document).where(Document.filename == "billing-faq.md"))
        document = document_result.scalar_one_or_none()
        if document is None:
            document = Document(
                organization_id=organization.id,
                uploaded_by_id=admin.id,
                filename="billing-faq.md",
                content_type="text/markdown",
                storage_path="storage/demo/billing-faq.md",
                title="Billing FAQ",
                status=DocumentStatus.indexed,
            )
            session.add(document)
            await session.flush()

        conversation_result = await session.execute(select(Conversation).where(Conversation.title == "How do invoices work?"))
        conversation = conversation_result.scalar_one_or_none()
        if conversation is None:
            conversation = Conversation(
                organization_id=organization.id,
                customer_id=customer.id,
                title="How do invoices work?",
            )
            session.add(conversation)
            await session.flush()
            session.add_all(
                [
                    Message(
                        conversation_id=conversation.id,
                        role=MessageRole.user,
                        content="How do invoices work?",
                        citations=[],
                    ),
                    Message(
                        conversation_id=conversation.id,
                        role=MessageRole.assistant,
                        content="Invoices are generated monthly and can be downloaded from Billing settings.",
                        citations=[],
                        confidence_score=0.89,
                        latency_ms=412,
                    ),
                ]
            )

        ticket_result = await session.execute(select(Ticket).where(Ticket.subject == "Escalated billing export"))
        if ticket_result.scalar_one_or_none() is None:
            session.add(
                Ticket(
                    organization_id=organization.id,
                    conversation_id=conversation.id,
                    created_by_id=customer.id,
                    subject="Escalated billing export",
                    description="Customer could not export the latest invoice bundle.",
                )
            )

        await session.commit()
        print("Seeded demo organization: Acme Support")
        print("Admin login: admin@acme.test / password123")


if __name__ == "__main__":
    asyncio.run(seed())
