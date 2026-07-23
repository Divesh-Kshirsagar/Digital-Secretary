from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from .models import RelationshipType, CreatedSource
from features.entities.schemas import EntityResponse


class EntityRelationshipCreate(BaseModel):
    source_entity_id: UUID
    target_entity_id: UUID
    relationship_type: RelationshipType
    confidence: float | None = None
    # Note: created_source will typically be inferred by the endpoint (e.g., USER).
    # If the AI calls it, the AI's internal service will inject AI.


class EntityRelationshipResponse(BaseModel):
    id: UUID
    project_id: UUID
    source_entity_id: UUID
    target_entity_id: UUID
    relationship_type: RelationshipType
    created_source: CreatedSource
    created_by: UUID | None = None
    confidence: float | None = None
    created_at: datetime
    updated_at: datetime

    # Optional nested entities for rich display
    source_entity: EntityResponse | None = None
    target_entity: EntityResponse | None = None

    model_config = ConfigDict(from_attributes=True)


class RelationshipNeighborhoodResponse(BaseModel):
    # This represents the ego-graph for a specific entity
    entity_id: UUID
    incoming: list[EntityRelationshipResponse]
    outgoing: list[EntityRelationshipResponse]
