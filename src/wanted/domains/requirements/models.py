from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import Mapped, mapped_column

from wanted.core.identifiers import new_uuid
from wanted.core.time import utc_now
from wanted.db.base import Base


class RequirementSchema(Base):
    __tablename__ = "requirement_schemas"
    __table_args__ = (
        UniqueConstraint("category_id", "version", name="uq_requirement_schemas_category_version"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    category_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="draft")
    display_name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class RequirementDefinition(Base):
    __tablename__ = "requirement_definitions"
    __table_args__ = (
        UniqueConstraint("schema_id", "field_key", name="uq_requirement_definitions_schema_field"),
    )

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=new_uuid)
    schema_id: Mapped[UUID] = mapped_column(
        PostgresUUID(as_uuid=True),
        ForeignKey("requirement_schemas.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    field_key: Mapped[str] = mapped_column(String(120), nullable=False)
    display_label: Mapped[str] = mapped_column(String(160), nullable=False)
    data_type: Mapped[str] = mapped_column(String(60), nullable=False)
    allowed_operators: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    allowed_values: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    validation_rules: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    units: Mapped[str | None] = mapped_column(String(80), nullable=True)
    is_required: Mapped[bool] = mapped_column(nullable=False, default=False)
    is_searchable: Mapped[bool] = mapped_column(nullable=False, default=True)
    is_filterable: Mapped[bool] = mapped_column(nullable=False, default=True)
    is_comparable: Mapped[bool] = mapped_column(nullable=False, default=True)
    evidence_requirements: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )
    verification_method: Mapped[str | None] = mapped_column(String(120), nullable=True)
    display_config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
