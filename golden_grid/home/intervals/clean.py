from datetime import datetime
from typing import Any, Dict, List
from uuid import UUID

from pydantic import Field

from ..base import OntologyBase
from ..enums import CurrentType, MeasurementType, ServiceType


class CleanIntervals(OntologyBase):
  """Cleaned and normalized interval data."""

  raw_id: UUID  # Reference to raw data
  account_id: UUID
  year: int
  service_type: ServiceType
  measurement_type: MeasurementType
  current_type: CurrentType

  # Cleaned data arrays
  timestamps: List[datetime]
  values: List[float]  # No nulls, interpolated/filled, in kWh
  units: str  # Standardized units (kWh, therms, etc)
  interval_seconds: int = 3600  # Explicit conversion basis for kW→kWh

  # Quality metrics
  completeness: float = Field(default=..., ge=0, le=1)  # % of non-null values
  interpolated_count: int = 0

  # Processing metadata
  process_metadata: Dict[str, Any] = Field(default_factory=dict, description="Cleaning process details")
