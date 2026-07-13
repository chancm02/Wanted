from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from wanted.core.errors import AppError
from wanted.domains.categories.models import Category
from wanted.domains.requirements.models import RequirementDefinition, RequirementSchema
from wanted.domains.requirements.schemas import RequirementDefinitionRead, RequirementSchemaRead


async def get_latest_published_schema(
    session: AsyncSession,
    category_slug: str,
) -> RequirementSchemaRead:
    schema_result = await session.execute(
        select(RequirementSchema, Category.slug)
        .join(Category, RequirementSchema.category_id == Category.id)
        .where(Category.slug == category_slug)
        .where(Category.is_active.is_(True))
        .where(RequirementSchema.status == "published")
        .order_by(RequirementSchema.version.desc())
        .limit(1)
    )
    row = schema_result.first()
    if row is None:
        raise AppError(
            "No published requirement schema exists for this category.",
            code="requirement_schema_not_found",
            status_code=404,
        )

    schema, slug = row
    definition_result = await session.scalars(
        select(RequirementDefinition)
        .where(RequirementDefinition.schema_id == schema.id)
        .order_by(RequirementDefinition.sort_order)
    )
    definitions = [
        RequirementDefinitionRead.model_validate(definition)
        for definition in definition_result.all()
    ]

    return RequirementSchemaRead(
        id=schema.id,
        category_id=schema.category_id,
        category_slug=slug,
        version=schema.version,
        status=schema.status,
        display_name=schema.display_name,
        description=schema.description,
        definitions=definitions,
    )
