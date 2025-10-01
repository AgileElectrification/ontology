from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from .tariff_policy_ontology import (
  TariffSchedule,
  RateType,
  RatePeriod,
  TierDefinition,
  DemandCharge,
  CustomerClass,
  IncentiveProgram,
  Policy,
  IncentiveType,
  PolicyType,
  TOUPeriod,
  Season,
  DayType,
  TariffComponent,
)
from .raw_tariffs import RawArcadiaTariff, RawArcadiaTariffRate, RawArcadiaTariffRateBand, RawArcadiaTariffProperty
from .arcadia_tariff_adapter import ArcadiaTariffAdapter


class PolicyOntology(BaseModel):
  """Container for tariffs and policies by jurisdiction (schema only)."""

  jurisdiction: str
  effective_date: Optional[datetime] = None
  tariffs: List[TariffSchedule] = []
  incentives: List[IncentiveProgram] = []
  policies: List[Policy] = []
  metadata: Dict[str, Any] = {}


__all__ = [
  # Container
  "PolicyOntology",
  # Tariff/policy primitives
  "TariffSchedule",
  "RateType",
  "RatePeriod",
  "TierDefinition",
  "DemandCharge",
  "CustomerClass",
  "IncentiveProgram",
  "Policy",
  "IncentiveType",
  "PolicyType",
  "TOUPeriod",
  "Season",
  "DayType",
  "TariffComponent",
  # Raw tariffs and adapters
  "RawArcadiaTariff",
  "RawArcadiaTariffRate",
  "RawArcadiaTariffRateBand",
  "RawArcadiaTariffProperty",
  "ArcadiaTariffAdapter",
]
