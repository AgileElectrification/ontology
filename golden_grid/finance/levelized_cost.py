"""Levelized cost calculators."""

from typing import List

from .assumptions import FinancialAssumptions


class LevelizedCostCalculator:
  """Calculate levelized cost metrics for DER systems."""

  @staticmethod
  def calculate_lcoe(
    capital_cost: float,
    annual_operating_costs: List[float],
    annual_generation_kwh: List[float],
    assumptions: FinancialAssumptions,
  ) -> float:
    degraded_generation: List[float] = []
    for year, generation in enumerate(annual_generation_kwh):
      degradation_factor = (1 - assumptions.system_degradation_rate) ** year
      degraded_generation.append(generation * degradation_factor)

    pv_costs = capital_cost
    for year, op_cost in enumerate(annual_operating_costs):
      discount_factor = (1 + assumptions.discount_rate) ** (year + 1)
      pv_costs += op_cost / discount_factor

    pv_generation = 0.0
    for year, generation in enumerate(degraded_generation):
      discount_factor = (1 + assumptions.discount_rate) ** (year + 1)
      pv_generation += generation / discount_factor

    return pv_costs / pv_generation if pv_generation > 0 else float("inf")

  @staticmethod
  def calculate_lcos(
    capital_cost: float,
    annual_operating_costs: List[float],
    annual_cycles: List[int],
    battery_capacity_kwh: float,
    round_trip_efficiency: float,
    assumptions: FinancialAssumptions,
  ) -> float:
    annual_discharge_kwh = [cycles * battery_capacity_kwh * round_trip_efficiency for cycles in annual_cycles]
    return LevelizedCostCalculator.calculate_lcoe(
      capital_cost,
      annual_operating_costs,
      annual_discharge_kwh,
      assumptions,
    )


__all__ = ["LevelizedCostCalculator"]
