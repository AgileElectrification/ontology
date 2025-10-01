from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import Field

from ..base import OntologyBase
from ..enums import CurrentType, ServiceType


class TransformIntervals(OntologyBase):
  """Selected and transformed interval data ready for aggregation."""

  clean_id: UUID  # Reference to clean data
  account_id: UUID
  year: int
  service_type: ServiceType

  # Transformed values
  values: List[float]
  timestamps: List[datetime]
  units: str

  # AC/DC handling for DER
  current_type: Optional[CurrentType]
  inverter_efficiency: Optional[float] = Field(default=None, ge=0, le=1)

  # Selection reason
  selection_metadata: Dict[str, Any] = Field(default_factory=dict, description="Why this data was selected")

  # Derived metrics
  site_load: Optional[List[float]] = None  # Total behind-meter consumption
  home_load: Optional[List[float]] = None  # Home consumption excluding DER
  generation: Optional[List[float]] = None  # AC output net of losses
