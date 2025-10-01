"""Net present value calculators."""

from typing import List, Optional


class NetPresentValueCalculator:
  """Calculate NPV and related financial metrics."""

  @staticmethod
  def calculate_npv(cash_flows: List[float], discount_rate: float) -> float:
    npv = 0.0
    for year, cash_flow in enumerate(cash_flows):
      discount_factor = (1 + discount_rate) ** year
      npv += cash_flow / discount_factor
    return npv

  @staticmethod
  def calculate_payback_period(initial_cost: float, annual_savings: List[float]) -> Optional[float]:
    cumulative_savings = 0.0
    for year, savings in enumerate(annual_savings):
      cumulative_savings += savings
      if cumulative_savings >= initial_cost:
        previous_cumulative = cumulative_savings - savings
        fraction = (initial_cost - previous_cumulative) / savings
        return year + fraction
    return None


__all__ = ["NetPresentValueCalculator"]
