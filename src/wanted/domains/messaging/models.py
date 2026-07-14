from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class Conversation(Base):
    __tablename__ = "conversations"
    __table_args__ = (UniqueConstraint("idempotency_key", name="uq_conversations_idempotency_key"),)

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    subject: Mapped[str] = mapped_column(String(180), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False, default="general")
    resource_reference: Mapped[str | None] = mapped_column(String(180), nullable=True, index=True)
    created_by_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    created_by_role: Mapped[str] = mapped_column(String(60), nullable=False, default="seeker")
    status: Mapped[str] = mapped_column(String(60), nullable=False, default="open", index=True)
    participant_references: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    trust_state: Mapped[str] = mapped_column(
        String(60), nullable=False, default="normal", index=True
    )
    idempotency_key: Mapped[str] = mapped_column(String(180), nullable=False, index=True)
    conversation_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    last_message_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    conversation_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sender_reference: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    sender_role: Mapped[str] = mapped_column(String(60), nullable=False, default="seeker")
    message_type: Mapped[str] = mapped_column(String(60), nullable=False, default="text")
    body: Mapped[str] = mapped_column(Text, nullable=False)
    visibility: Mapped[str] = mapped_column(String(60), nullable=False, default="participants")
    moderation_status: Mapped[str] = mapped_column(
        String(60), nullable=False, default="not_reviewed", index=True
    )
    message_metadata: Mapped[dict[str, Any]] = mapped_column(
        "metadata", JSONB, nullable=False, default=dict
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
