from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import Field

from ..base import OntologyBase
from ..enums import DataSource, ServiceType


class RawIntervals(OntologyBase):
  """Raw interval data as received from data sources."""

  account_id: UUID
  source: DataSource
  source_id: str  # Original ID from source system
  start: datetime
  end: datetime
  values: List[Optional[float]]  # Can contain nulls
  raw_data: Dict[str, Any]  # Complete original payload
  service_type: Optional[ServiceType]
  units: Optional[str]

  # Metadata about the raw data
  source_metadata: Dict[str, Any] = Field(default_factory=dict, description="Provider-specific metadata")
