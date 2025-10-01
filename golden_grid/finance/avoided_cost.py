"""Avoided cost calculators."""

from datetime import datetime
from typing import Dict, List, Union


class AvoidedCostCalculator:
  """Calculate avoided costs from DER deployment."""

  @staticmethod
  def calculate_avoided_energy_cost(
    baseline_consumption_kwh: List[float],
    actual_consumption_kwh: List[float],
    hourly_rates: List[float],
    timestamps: List[datetime],
  ) -> Dict[str, Union[float, Dict[int, float]]]:
    if len(baseline_consumption_kwh) != len(actual_consumption_kwh):
      raise ValueError("Baseline and actual arrays must be same length")

    avoided_kwh = [max(0, baseline - actual) for baseline, actual in zip(baseline_consumption_kwh, actual_consumption_kwh)]

    baseline_cost = sum(b * r for b, r in zip(baseline_consumption_kwh, hourly_rates))
    actual_cost = sum(a * r for a, r in zip(actual_consumption_kwh, hourly_rates))
    avoided_cost = baseline_cost - actual_cost

    monthly_avoided: Dict[int, float] = {}
    for kwh, rate, ts in zip(avoided_kwh, hourly_rates, timestamps):
      month = ts.month
      monthly_avoided[month] = monthly_avoided.get(month, 0) + kwh * rate

    total_avoided_kwh = sum(avoided_kwh)
    average_rate = avoided_cost / total_avoided_kwh if total_avoided_kwh > 0 else 0.0

    return {
      "total_avoided_cost": avoided_cost,
      "total_avoided_kwh": total_avoided_kwh,
      "average_avoided_rate": average_rate,
      "monthly_avoided_cost": monthly_avoided,
      "baseline_cost": baseline_cost,
      "actual_cost": actual_cost,
    }

  @staticmethod
  def calculate_avoided_demand_charges(
    baseline_peak_kw: List[float],
    actual_peak_kw: List[float],
    demand_rate_per_kw: float,
  ) -> Dict[str, Union[float, List[float]]]:
    monthly_savings = [
      max(0, (baseline - actual) * demand_rate_per_kw) for baseline, actual in zip(baseline_peak_kw, actual_peak_kw)
    ]
    average_peak_reduction = sum(b - a for b, a in zip(baseline_peak_kw, actual_peak_kw)) / len(baseline_peak_kw)

    return {
      "total_avoided_demand_charges": sum(monthly_savings),
      "average_peak_reduction_kw": average_peak_reduction,
      "monthly_demand_savings": monthly_savings,
    }


__all__ = ["AvoidedCostCalculator"]
