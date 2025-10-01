from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel


class OntologyAccount(BaseModel):
  """Complete ontological representation of an account (home)."""

  account_id: UUID
  utility_name: str
  service_address: str

  # Account characteristics
  rate_schedule: str
  is_nem: bool = False
  is_care: bool = False
  is_medical_baseline: bool = False

  # DER inventory
  has_solar: bool = False
  solar_capacity_kw: Optional[float] = None
  has_battery: bool = False
  battery_capacity_kwh: Optional[float] = None
  has_ev: bool = False
  ev_count: Optional[int] = None

  # Electrification status
  heating_fuel: str  # "electric", "gas", "other"
  water_heating_fuel: str
  cooking_fuel: str

  # Historical data references
  interval_years: List[int]
  billing_years: List[int]

  # Computed metrics
  average_daily_kwh: float
  average_monthly_cost: float
  carbon_intensity_kg_co2: Optional[float] = None
