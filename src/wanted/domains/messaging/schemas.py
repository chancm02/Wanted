from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class CreateConversationRequest(BaseModel):
    subject: str = Field(min_length=1, max_length=180)
    resource_type: str = Field(default="general", min_length=1, max_length=80)
    resource_reference: str | None = Field(default=None, max_length=180)
    created_by_reference: str = Field(min_length=1, max_length=120)
    created_by_role: str = Field(default="seeker", min_length=1, max_length=60)
    participant_references: list[str] = Field(min_length=1, max_length=20)
    initial_message: str = Field(min_length=1, max_length=5000)
    idempotency_key: str = Field(min_length=8, max_length=180)
    metadata: dict[str, Any] = Field(default_factory=dict)


class SendMessageRequest(BaseModel):
    sender_reference: str = Field(min_length=1, max_length=120)
    sender_role: str = Field(default="seeker", min_length=1, max_length=60)
    body: str = Field(min_length=1, max_length=5000)
    message_type: str = Field(default="text", min_length=1, max_length=60)
    visibility: str = Field(default="participants", min_length=1, max_length=60)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ConversationMessageRead(BaseModel):
    id: UUID
    conversation_id: UUID
    sender_reference: str
    sender_role: str
    message_type: str
    body: str
    visibility: str
    moderation_status: str
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ConversationRead(BaseModel):
    id: UUID
    subject: str
    resource_type: str
    resource_reference: str | None
    created_by_reference: str
    created_by_role: str
    status: str
    participant_references: list[str]
    trust_state: str
    idempotency_key: str
    metadata: dict[str, Any]
    last_message_at: datetime | None
    created_at: datetime
    updated_at: datetime
    recent_messages: list[ConversationMessageRead] = Field(default_factory=list)
