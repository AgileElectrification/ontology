"""Value stream calculators for DER systems."""

from typing import Dict, List


class DERValueStreams:
  """Calculate monetary value streams from DER operation."""

  @staticmethod
  def calculate_export_compensation(
    export_kwh: List[float],
    export_rates: List[float],
    nbc_rate: float = 0.03,
  ) -> Dict[str, float]:
    gross_compensation = sum(e * r for e, r in zip(export_kwh, export_rates))
    total_export = sum(export_kwh)
    nbc_charges = total_export * nbc_rate
    average_rate = gross_compensation / total_export if total_export > 0 else 0.0
    net_compensation = gross_compensation - nbc_charges

    return {
      "gross_export_compensation": gross_compensation,
      "total_export_kwh": total_export,
      "nbc_charges": nbc_charges,
      "net_export_compensation": net_compensation,
      "average_export_rate": average_rate,
    }

  @staticmethod
  def calculate_resiliency_value(
    backup_hours: int,
    critical_load_kw: float,
    value_of_lost_load: float = 5.0,
  ) -> float:
    return backup_hours * critical_load_kw * value_of_lost_load


__all__ = ["DERValueStreams"]
