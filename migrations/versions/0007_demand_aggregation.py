"""Add demand aggregation, derived Wants, and buying groups.

Revision ID: 0007_demand_aggregation
Revises: 0006_providers_offers
Create Date: 2026-07-14 00:00:00
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0007_demand_aggregation"
down_revision: str | None = "0006_providers_offers"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "demand_clusters",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("parent_want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cluster_key", sa.String(length=220), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("visibility", sa.String(length=40), nullable=False),
        sa.Column("compatibility_basis", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "aggregate_requirements", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("demand_count", sa.Integer(), nullable=False),
        sa.Column("buying_group_status", sa.String(length=60), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["category_id"], ["categories.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["parent_want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("cluster_key", name="uq_demand_clusters_cluster_key"),
    )
    op.create_index("ix_demand_clusters_category_id", "demand_clusters", ["category_id"])
    op.create_index("ix_demand_clusters_cluster_key", "demand_clusters", ["cluster_key"])
    op.create_index("ix_demand_clusters_created_at", "demand_clusters", ["created_at"])
    op.create_index("ix_demand_clusters_parent_want_id", "demand_clusters", ["parent_want_id"])
    op.create_index("ix_demand_clusters_status", "demand_clusters", ["status"])

    op.create_table(
        "demand_cluster_members",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cluster_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("member_type", sa.String(length=40), nullable=False),
        sa.Column("compatibility_score", sa.Numeric(5, 2), nullable=False),
        sa.Column("requirement_delta", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["cluster_id"], ["demand_clusters.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "cluster_id",
            "want_id",
            name="uq_demand_cluster_members_cluster_want",
        ),
    )
    op.create_index(
        "ix_demand_cluster_members_cluster_id",
        "demand_cluster_members",
        ["cluster_id"],
    )
    op.create_index("ix_demand_cluster_members_want_id", "demand_cluster_members", ["want_id"])

    op.create_table(
        "demand_joins",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cluster_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("account_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("intent_type", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("compatibility_score", sa.Numeric(5, 2), nullable=False),
        sa.Column(
            "personalized_requirements", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["account_id"], ["accounts.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["cluster_id"], ["demand_clusters.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("want_id", "client_reference", name="uq_demand_joins_want_client"),
    )
    op.create_index("ix_demand_joins_account_id", "demand_joins", ["account_id"])
    op.create_index("ix_demand_joins_client_reference", "demand_joins", ["client_reference"])
    op.create_index("ix_demand_joins_cluster_id", "demand_joins", ["cluster_id"])
    op.create_index("ix_demand_joins_created_at", "demand_joins", ["created_at"])
    op.create_index("ix_demand_joins_status", "demand_joins", ["status"])
    op.create_index("ix_demand_joins_want_id", "demand_joins", ["want_id"])

    op.create_table(
        "derived_wants",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("derived_want_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cluster_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("demand_join_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("derivation_reason", sa.Text(), nullable=True),
        sa.Column("requirement_delta", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["cluster_id"], ["demand_clusters.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["demand_join_id"], ["demand_joins.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["derived_want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_want_id"], ["wants.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("derived_want_id", name="uq_derived_wants_derived_want_id"),
        sa.UniqueConstraint(
            "source_want_id",
            "client_reference",
            name="uq_derived_wants_source_client",
        ),
    )
    op.create_index("ix_derived_wants_client_reference", "derived_wants", ["client_reference"])
    op.create_index("ix_derived_wants_cluster_id", "derived_wants", ["cluster_id"])
    op.create_index("ix_derived_wants_demand_join_id", "derived_wants", ["demand_join_id"])
    op.create_index("ix_derived_wants_derived_want_id", "derived_wants", ["derived_want_id"])
    op.create_index("ix_derived_wants_source_want_id", "derived_wants", ["source_want_id"])

    op.create_table(
        "buying_groups",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cluster_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("threshold_count", sa.Integer(), nullable=False),
        sa.Column("current_count", sa.Integer(), nullable=False),
        sa.Column("deadline", sa.DateTime(timezone=True), nullable=True),
        sa.Column("terms_summary", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["cluster_id"], ["demand_clusters.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("cluster_id", name="uq_buying_groups_cluster"),
    )
    op.create_index("ix_buying_groups_cluster_id", "buying_groups", ["cluster_id"])
    op.create_index("ix_buying_groups_created_at", "buying_groups", ["created_at"])
    op.create_index("ix_buying_groups_status", "buying_groups", ["status"])

    op.create_table(
        "buying_group_members",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("buying_group_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("demand_join_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("client_reference", sa.String(length=120), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("budget_max", sa.Numeric(12, 2), nullable=True),
        sa.Column("requirement_overrides", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["buying_group_id"], ["buying_groups.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["demand_join_id"], ["demand_joins.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "buying_group_id",
            "client_reference",
            name="uq_buying_group_members_group_client",
        ),
    )
    op.create_index(
        "ix_buying_group_members_buying_group_id",
        "buying_group_members",
        ["buying_group_id"],
    )
    op.create_index(
        "ix_buying_group_members_client_reference",
        "buying_group_members",
        ["client_reference"],
    )
    op.create_index(
        "ix_buying_group_members_created_at",
        "buying_group_members",
        ["created_at"],
    )
    op.create_index(
        "ix_buying_group_members_demand_join_id",
        "buying_group_members",
        ["demand_join_id"],
    )
    op.create_index("ix_buying_group_members_status", "buying_group_members", ["status"])


def downgrade() -> None:
    op.drop_index("ix_buying_group_members_status", table_name="buying_group_members")
    op.drop_index("ix_buying_group_members_demand_join_id", table_name="buying_group_members")
    op.drop_index("ix_buying_group_members_created_at", table_name="buying_group_members")
    op.drop_index("ix_buying_group_members_client_reference", table_name="buying_group_members")
    op.drop_index("ix_buying_group_members_buying_group_id", table_name="buying_group_members")
    op.drop_table("buying_group_members")

    op.drop_index("ix_buying_groups_status", table_name="buying_groups")
    op.drop_index("ix_buying_groups_created_at", table_name="buying_groups")
    op.drop_index("ix_buying_groups_cluster_id", table_name="buying_groups")
    op.drop_table("buying_groups")

    op.drop_index("ix_derived_wants_source_want_id", table_name="derived_wants")
    op.drop_index("ix_derived_wants_derived_want_id", table_name="derived_wants")
    op.drop_index("ix_derived_wants_demand_join_id", table_name="derived_wants")
    op.drop_index("ix_derived_wants_cluster_id", table_name="derived_wants")
    op.drop_index("ix_derived_wants_client_reference", table_name="derived_wants")
    op.drop_table("derived_wants")

    op.drop_index("ix_demand_joins_want_id", table_name="demand_joins")
    op.drop_index("ix_demand_joins_status", table_name="demand_joins")
    op.drop_index("ix_demand_joins_created_at", table_name="demand_joins")
    op.drop_index("ix_demand_joins_cluster_id", table_name="demand_joins")
    op.drop_index("ix_demand_joins_client_reference", table_name="demand_joins")
    op.drop_index("ix_demand_joins_account_id", table_name="demand_joins")
    op.drop_table("demand_joins")

    op.drop_index("ix_demand_cluster_members_want_id", table_name="demand_cluster_members")
    op.drop_index("ix_demand_cluster_members_cluster_id", table_name="demand_cluster_members")
    op.drop_table("demand_cluster_members")

    op.drop_index("ix_demand_clusters_status", table_name="demand_clusters")
    op.drop_index("ix_demand_clusters_parent_want_id", table_name="demand_clusters")
    op.drop_index("ix_demand_clusters_created_at", table_name="demand_clusters")
    op.drop_index("ix_demand_clusters_cluster_key", table_name="demand_clusters")
    op.drop_index("ix_demand_clusters_category_id", table_name="demand_clusters")
    op.drop_table("demand_clusters")
