from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import Field

from ..base import OntologyBase
from ..enums import DataSource


class OntologyIntervals(OntologyBase):
  """Final aggregated interval data for an account/year."""

  account_id: UUID
  year: int
  transform_ids: List[UUID]  # All transforms that contributed

  # Core metrics
  total_consumption_kwh: float
  total_generation_kwh: float = 0
  net_grid_kwh: float  # Positive = import, negative = export

  # Financial metrics
  total_cost: float
  avoided_cost: Optional[float] = None

  # Time-based breakdowns
  hourly_profile: List[float] = Field(
    default=..., min_length=8760, max_length=8784, description="Hourly values for the year"
  )
  monthly_totals: Dict[int, float]

  # Peak metrics
  peak_demand_kw: float
  peak_demand_time: datetime

  # DER metrics
  self_consumption_ratio: Optional[float] = Field(default=None, ge=0, le=1)
  grid_export_hours: Optional[int] = None
  battery_cycles: Optional[int] = None

  # Data quality
  data_completeness: float = Field(default=..., ge=0, le=1)
  data_sources: List[DataSource]

  # Lineage
  lineage_metadata: Dict[str, Any] = Field(default_factory=dict, description="Complete transformation history")
