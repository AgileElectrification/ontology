from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel

from .assumptions import FinancialAssumptions
from .avoided_cost import AvoidedCostCalculator
from .levelized_cost import LevelizedCostCalculator
from .npv import NetPresentValueCalculator
from .types import CostType, RevenueDefinition, RevenueType
from .value_streams import DERValueStreams


class FinancialResult(BaseModel):
  """Container for financial outputs linked to a home ontology."""

  account_id: UUID
  year: int
  ontology_intervals_id: UUID
  tariff_id: Optional[UUID] = None
  avoided_cost_summary: Dict[str, Any]
  lcoe: float
  npv: Optional[float] = None
  payback_years: Optional[float] = None
  assumptions_snapshot: FinancialAssumptions
  metadata: Dict[str, Any] = {}


class FinanceOntology(BaseModel):
  """Container for finance defaults and results (schema only)."""

  assumptions_defaults: FinancialAssumptions
  revenue_definitions: List[RevenueDefinition] = []
  results: List[FinancialResult] = []


__all__ = [
  # Containers
  "FinancialResult",
  "FinanceOntology",
  # Primitives and calculators
  "FinancialAssumptions",
  "RevenueDefinition",
  "RevenueType",
  "CostType",
  "AvoidedCostCalculator",
  "DERValueStreams",
  "LevelizedCostCalculator",
  "NetPresentValueCalculator",
]
