"""Energy flow calculations for site/home loads."""

from typing import Dict


class EnergyFlowCalculator:
  """Calculate site load, home load, and generation based on meter readings."""

  @staticmethod
  def calculate_loads(
    grid_import_kwh: float,
    grid_export_kwh: float,
    solar_generation_kwh: float,
    battery_discharge_kwh: float = 0.0,
    battery_charge_kwh: float = 0.0,
  ) -> Dict[str, float]:
    net_grid = grid_import_kwh - grid_export_kwh
    site_load = solar_generation_kwh + battery_discharge_kwh + net_grid
    home_load = site_load - battery_charge_kwh
    total_generation = solar_generation_kwh + battery_discharge_kwh
    self_consumption = min(total_generation, site_load)

    return {
      "site_load_kwh": site_load,
      "home_load_kwh": home_load,
      "total_generation_kwh": total_generation,
      "net_grid_kwh": net_grid,
      "self_consumption_kwh": self_consumption,
      "self_consumption_ratio": self_consumption / total_generation if total_generation > 0 else 0.0,
    }


__all__ = ["EnergyFlowCalculator"]
