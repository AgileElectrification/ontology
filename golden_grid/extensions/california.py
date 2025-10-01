"""California-specific extension definitions."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel

from .base import ExtensionBase, ExtensionType


class CaliforniaExtension(ExtensionBase):
  """California-specific regulatory and program fields."""

  extension_id: str = "ca-regulatory-v1"
  extension_type: ExtensionType = ExtensionType.REGIONAL
  version: str = "1.0.0"
  description: str = "California CPUC and CEC specific fields"
  namespace: str = "us.ca.cpuc"

  def validate_compatibility(self, core_version: str) -> bool:
    return core_version.startswith("1.")

  def get_extended_fields(self) -> dict:
    return {
      "cpuc_docket_number": Optional[str],
      "rule_21_interconnection_status": Optional[str],
      "sgip_reservation_id": Optional[str],
      "care_enrollment_date": Optional[datetime],
      "medical_baseline_allowance_kwh": Optional[float],
      "wildfire_zone": Optional[str],
      "psps_events_annual": Optional[int],
    }


class CaliforniaAccountExtended(BaseModel):
  """Example of an account enriched with California extensions."""

  account_id: UUID
  utility_name: str
  cpuc_docket_number: Optional[str] = None
  rule_21_interconnection_status: Optional[str] = None
  sgip_reservation_id: Optional[str] = None
  care_enrollment_date: Optional[datetime] = None
  medical_baseline_allowance_kwh: Optional[float] = None
  wildfire_zone: Optional[str] = None
  psps_events_annual: Optional[int] = None
