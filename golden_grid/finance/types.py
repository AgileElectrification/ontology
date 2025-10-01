"""Financial type definitions and enums."""

from enum import Enum
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class RevenueType(str, Enum):
  """Types of revenue streams for DER."""

  ENERGY_SAVINGS = "energy_savings"
  DEMAND_SAVINGS = "demand_savings"
  EXPORT_COMPENSATION = "export_compensation"
  CAPACITY_PAYMENT = "capacity_payment"
  RESILIENCY_VALUE = "resiliency_value"
  ENVIRONMENTAL_CREDIT = "environmental_credit"
  TAX_BENEFIT = "tax_benefit"


class CostType(str, Enum):
  """Types of costs in DER systems."""

  CAPITAL = "capital"
  FINANCING = "financing"
  OPERATION = "operation"
  MAINTENANCE = "maintenance"
  REPLACEMENT = "replacement"
  OPPORTUNITY = "opportunity"
  GRID_CHARGES = "grid_charges"


class RevenueDefinition(BaseModel):
  """Canonical description of a revenue stream."""

  revenue_type: RevenueType
  description: str
  calculation_method: str
  included_components: List[str]
  excluded_components: List[str]
  accounting_standard: str = Field(default="GAAP")

  model_config = ConfigDict(
    json_schema_extra={
      "example": {
        "revenue_type": "ENERGY_SAVINGS",
        "description": "Avoided cost of electricity not purchased from grid",
        "calculation_method": "(baseline_consumption - actual_consumption) * retail_rate",
        "included_components": ["energy", "delivery", "taxes"],
        "excluded_components": ["demand_charges", "customer_charge"],
        "accounting_standard": "GAAP",
      }
    }
  )


__all__ = ["RevenueType", "CostType", "RevenueDefinition"]
