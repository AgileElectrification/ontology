from datetime import datetime
from typing import Any, Dict
from uuid import UUID

from pydantic import BaseModel, Field


class OntologyBase(BaseModel):
  """Base class with common fields for all ontology layers."""

  id: UUID
  created_at: datetime
  updated_at: datetime
  metadata: Dict[str, Any] = Field(default_factory=dict)
