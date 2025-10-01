"""
Tariff and Policy Ontology for Golden Grid

Structures for representing utility tariffs, rate schedules, and policy elements.
"""

from datetime import datetime, time
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class RateType(str, Enum):
  FLAT = "flat"
  TOU = "time_of_use"
  TIERED = "tiered"
  TOU_TIERED = "tou_tiered"
  DEMAND = "demand"
  REAL_TIME = "real_time"
  SUBSCRIPTION = "subscription"


class TariffComponent(str, Enum):
  ENERGY = "energy"
  DEMAND = "demand"
  CUSTOMER = "customer"
  DELIVERY = "delivery"
  GENERATION = "generation"
  TRANSMISSION = "transmission"
  DISTRIBUTION = "distribution"
  PUBLIC_PURPOSE = "public_purpose"
  NUCLEAR_DECOMMISSION = "nuclear_decommission"
  COMPETITION_TRANSITION = "competition_transition"
  FRANCHISE_FEE = "franchise_fee"
  TAX = "tax"


class CustomerClass(str, Enum):
  RESIDENTIAL = "residential"
  COMMERCIAL = "commercial"
  INDUSTRIAL = "industrial"
  AGRICULTURAL = "agricultural"
  CARE = "care"
  FERA = "fera"
  MEDICAL_BASELINE = "medical_baseline"
  NEM = "nem"
  NEM2 = "nem2"
  NEM3 = "nem3"
  VNEM = "vnem"


class Season(str, Enum):
  SUMMER = "summer"
  WINTER = "winter"
  SPRING = "spring"
  FALL = "fall"


class DayType(str, Enum):
  WEEKDAY = "weekday"
  WEEKEND = "weekend"
  HOLIDAY = "holiday"


class TOUPeriod(str, Enum):
  OFF_PEAK = "off_peak"
  MID_PEAK = "mid_peak"
  ON_PEAK = "on_peak"
  SUPER_OFF_PEAK = "super_off_peak"


class RatePeriod(BaseModel):
  name: str
  start_time: time
  end_time: time
  rate_cents_per_kwh: float
  day_types: List[DayType]
  months: Optional[List[int]] = Field(None, ge=1, le=12)

  class Config:
    json_encoders = {time: lambda v: v.isoformat()}


class TierDefinition(BaseModel):
  tier_number: int
  max_usage_kwh: Optional[float] = None
  rate_cents_per_kwh: float
  baseline_type: Optional[str] = None


class DemandCharge(BaseModel):
  charge_type: str  # "non_coincident", "coincident", "tou"
  rate_per_kw: float
  minimum_kw: Optional[float] = 0
  ratchet_percent: Optional[float] = None
  tou_periods: Optional[List[TOUPeriod]] = None


class TariffSchedule(BaseModel):
  id: UUID
  utility_name: str
  schedule_name: str
  effective_date: datetime
  end_date: Optional[datetime] = None

  customer_classes: List[CustomerClass]
  service_type: str = "electric"

  rate_type: RateType
  currency: str = "USD"

  monthly_customer_charge: float = 0
  minimum_bill_amount: Optional[float] = None

  flat_rate: Optional[float] = None
  tou_periods: Optional[List[RatePeriod]] = None
  tiers: Optional[List[TierDefinition]] = None

  demand_charges: Optional[List[DemandCharge]] = None

  is_nem_eligible: bool = False
  export_rate_cents: Optional[float] = None
  nbc_rate_cents: Optional[float] = None

  component_rates: Dict[TariffComponent, float] = Field(default_factory=dict)

  source_url: Optional[str] = None
  notes: Optional[str] = None
  metadata: Dict[str, Any] = Field(default_factory=dict)


class IncentiveType(str, Enum):
  REBATE = "rebate"
  TAX_CREDIT = "tax_credit"
  PERFORMANCE_PAYMENT = "performance_payment"
  FINANCING = "financing"
  GRANT = "grant"


class PolicyType(str, Enum):
  INCENTIVE = "incentive"
  MANDATE = "mandate"
  INTERCONNECTION = "interconnection"
  BUILDING_CODE = "building_code"
  RATE_DESIGN = "rate_design"
  MARKET_RULE = "market_rule"


class IncentiveProgram(BaseModel):
  id: UUID
  program_name: str
  administrator: str
  incentive_type: IncentiveType
  eligible_technologies: List[str]
  eligible_customers: List[CustomerClass]
  incentive_amount: Optional[float] = None
  incentive_per_unit: Optional[float] = None
  percentage_of_cost: Optional[float] = None
  cap_amount: Optional[float] = None
  start_date: datetime
  end_date: Optional[datetime] = None
  total_budget: Optional[float] = None
  remaining_budget: Optional[float] = None
  requirements: List[str] = Field(default_factory=list)
  application_url: Optional[str] = None
  program_url: Optional[str] = None
  metadata: Dict[str, Any] = Field(default_factory=dict)


class Policy(BaseModel):
  id: UUID
  policy_name: str
  policy_type: PolicyType
  jurisdiction: str
  authority: str
  description: str
  effective_date: datetime
  sunset_date: Optional[datetime] = None
  applies_to: List[str]
  requirements: Dict[str, Any] = Field(default_factory=dict)
  docket_number: Optional[str] = None
  regulation_code: Optional[str] = None
  source_url: Optional[str] = None
  supersedes: Optional[List[UUID]] = None
  related_policies: Optional[List[UUID]] = None
  related_policies: Optional[List[UUID]] = None
