from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import Field

from .base import OntologyBase
from .enums import ServiceType


class RawBills(OntologyBase):
  """Raw billing data as received from data sources."""

  account_id: UUID
  source: str
  source_id: str
  start: datetime
  end: datetime
  total_amount: Optional[float]
  usage: Optional[float]
  raw_data: Dict[str, Any]
  service_type: Optional[ServiceType]
  units: Optional[str]
  tariff_name: Optional[str]


class CleanBills(OntologyBase):
  """Cleaned and normalized billing data."""

  raw_id: UUID
  account_id: UUID
  year: int
  service_type: ServiceType

  # Cleaned billing periods
  periods: List[Dict[str, Any]]  # Start, end, usage, cost
  total_usage: float
  total_cost: float
  units: str

  # Tariff information
  tariff_name: str
  tariff_metadata: Dict[str, Any] = Field(default_factory=dict)

  process_metadata: Dict[str, Any] = Field(default_factory=dict)


class TransformBills(OntologyBase):
  """Selected and transformed billing data."""

  clean_id: UUID
  account_id: UUID
  year: int
  service_type: ServiceType

  # Normalized billing data
  monthly_usage: Dict[int, float]  # Month -> usage
  monthly_cost: Dict[int, float]  # Month -> cost
  annual_usage: float
  annual_cost: float
  units: str

  # Tariff analysis
  effective_rate: float  # $/unit
  tariff_components: Dict[str, float] = Field(default_factory=dict)

  selection_metadata: Dict[str, Any] = Field(default_factory=dict)


"""
User-facing OntologyBills are defined in golden_grid/home/home_model.py.
This module retains Raw/Clean/Transform bill pipeline types only.
"""
