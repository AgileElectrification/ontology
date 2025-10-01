from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import Field

from ..home.base import OntologyBase
from ..home.enums import DataSource


class RawArcadiaTariffRateBand(OntologyBase):
  """Arcadia TariffRateBand raw representation."""

  arcadia_id: Optional[int] = None
  rate_amount: Optional[float] = None  # USD or USD/kWh depending on rate
  has_consumption_limit: Optional[bool] = None
  has_demand_limit: Optional[bool] = None
  bex_for_tier: Optional[str] = None
  bex_within_tier: Optional[str] = None
  is_credit: Optional[bool] = None
  sales_tax_exempt: Optional[bool] = None


class RawArcadiaTariffRate(OntologyBase):
  """Arcadia TariffRate raw representation."""

  arcadia_id: Optional[int] = None
  name: Optional[str] = None
  description: Optional[str] = None
  charge_type: Optional[str] = None  # FIXED_PRICE, CONSUMPTION_BASED, DEMAND_BASED, MEASURED, etc.
  charge_class: Optional[str] = None
  charge_period: Optional[str] = None  # HOURLY, DAILY, MONTHLY, etc.
  transaction_type: Optional[str] = None  # BUY, SELL, NET
  applies_to: Optional[str] = None  # e.g., ALL, RESIDENTIAL, SOLAR
  tou_id: Optional[int] = None
  tou_name: Optional[str] = None
  season_id: Optional[int] = None
  season_name: Optional[str] = None
  rate_units: Optional[str] = None  # $/kWh, $/kW, $/mo
  currency: Optional[str] = None
  is_credit: Optional[bool] = None
  is_surcharge: Optional[bool] = None
  is_tax: Optional[bool] = None
  min_charge: Optional[float] = None
  max_charge: Optional[float] = None
  rate_bands: List[RawArcadiaTariffRateBand] = Field(default_factory=list)


class RawArcadiaTariffProperty(OntologyBase):
  """Arcadia TariffProperty raw representation."""

  arcadia_id: Optional[int] = None
  key: Optional[str] = None
  value: Optional[str] = None
  display_name: Optional[str] = None


class RawArcadiaTariff(OntologyBase):
  """Root Arcadia Tariff raw object captured from API responses."""

  source: DataSource = DataSource.ARCADIA
  source_id: str  # typically tariffId as string

  # High-level identifiers
  tariff_code: Optional[str] = None
  tariff_name: Optional[str] = None
  master_tariff_id: Optional[int] = None
  lse_id: Optional[int] = None
  lse_name: Optional[str] = None
  territory_id: Optional[int] = None
  service_type: Optional[str] = None
  customer_class: Optional[str] = None

  effective_date: Optional[datetime] = None
  end_date: Optional[datetime] = None

  has_time_of_use_rates: Optional[bool] = None
  has_tiered_rates: Optional[bool] = None
  has_contracted_rates: Optional[bool] = None
  has_interest_rates: Optional[bool] = None

  is_active: Optional[bool] = None
  is_net_metering_eligible: Optional[bool] = None
  is_variable_rate: Optional[bool] = None

  # Collections
  properties: List[RawArcadiaTariffProperty] = Field(default_factory=list)
  rates: List[RawArcadiaTariffRate] = Field(default_factory=list)
  documents: List[Dict[str, Any]] = Field(default_factory=list)

  # Original payload
  raw_data: Dict[str, Any] = Field(default_factory=dict)
