"""AC/DC conversion helpers."""

from .inverter import InverterModel


class ACDCConverter:
  """Handle AC/DC conversions with inverter losses."""

  @staticmethod
  def dc_to_ac(dc_power_kw: float, inverter: InverterModel) -> float:
    if dc_power_kw <= 0:
      return -inverter.tare_loss_watts / 1000

    load_ratio = min(dc_power_kw / inverter.rated_power_kw, 1.0)
    efficiency = inverter.get_efficiency(load_ratio)
    ac_power_kw = dc_power_kw * efficiency
    ac_power_kw -= inverter.tare_loss_watts / 1000
    return max(0.0, ac_power_kw)

  @staticmethod
  def ac_to_dc(ac_power_kw: float, inverter: InverterModel) -> float:
    if ac_power_kw <= 0:
      return 0.0

    ac_required = ac_power_kw + inverter.tare_loss_watts / 1000
    load_ratio = min(ac_required / inverter.rated_power_kw, 1.0)
    efficiency = inverter.get_efficiency(load_ratio)
    return ac_required / efficiency


__all__ = ["ACDCConverter"]
