from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import Field

from .base import OntologyBase
from .enums import DataSource


class RawControlEvent(OntologyBase):
  """Raw control event as received from control providers or schedulers."""

  account_id: UUID
  origin: DataSource  # Control payload source (e.g., DERMS or local scheduler)
  asset_type: str  # "battery", "solar", "load"
  asset_id: Optional[str] = None
  start: datetime
  end: datetime
  setpoint_kw: Optional[float] = None
  energy_kwh: Optional[float] = None
  priority: Optional[int] = None
  program_id: Optional[str] = None
  tags: Dict[str, Any] = Field(default_factory=dict)
  raw_data: Dict[str, Any] = Field(default_factory=dict)


class CleanControlEvent(OntologyBase):
  """Cleaned control event with validated fields and units."""

  raw_id: UUID
  account_id: UUID
  origin: DataSource
  asset_type: str
  asset_id: Optional[str] = None
  start: datetime
  end: datetime
  setpoint_kw: Optional[float] = None
  energy_kwh: Optional[float] = None
  priority: int = 0
  program_id: Optional[str] = None
  tags: Dict[str, Any] = Field(default_factory=dict)
  process_metadata: Dict[str, Any] = Field(default_factory=dict)


class OntologyControlEvent(OntologyBase):
  """User-facing control event representation."""

  account_id: UUID
  origin: DataSource
  asset_type: str
  asset_id: Optional[str] = None
  start: datetime
  end: datetime
  setpoint_kw: Optional[float] = None
  energy_kwh: Optional[float] = None
  priority: int = 0
  program_id: Optional[str] = None
  tags: Dict[str, Any] = Field(default_factory=dict)


class OntologyControlSchedule(OntologyBase):
  """A schedule of control events, possibly from multiple origins."""

  account_id: UUID
  events: List[OntologyControlEvent] = Field(default_factory=list)
  scheduler_metadata: Dict[str, Any] = Field(default_factory=dict)
