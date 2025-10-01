"""Core financial assumptions used across calculators."""

from pydantic import BaseModel, Field


class FinancialAssumptions(BaseModel):
  """Key financial assumptions for calculations."""

  discount_rate: float = Field(default=0.06, ge=0, le=0.2)
  inflation_rate: float = Field(default=0.025, ge=0, le=0.1)
  electricity_escalation_rate: float = Field(default=0.03, ge=0, le=0.1)
  system_degradation_rate: float = Field(default=0.005, ge=0, le=0.02)
  analysis_period_years: int = Field(default=25, ge=1, le=30)
  federal_tax_rate: float = Field(default=0.21, ge=0, le=0.4)
  state_tax_rate: float = Field(default=0.08, ge=0, le=0.15)


__all__ = ["FinancialAssumptions"]
