"""Battery round-trip modeling utilities."""

from typing import Tuple

from pydantic import BaseModel, Field

from .converter import ACDCConverter
from .inverter import InverterModel


class BatteryRoundTrip(BaseModel):
  """Model battery round-trip efficiency losses."""

  charge_efficiency: float = Field(default=0.95, ge=0.8, le=1.0)
  discharge_efficiency: float = Field(default=0.95, ge=0.8, le=1.0)
  inverter: InverterModel

  def calculate_round_trip_loss(self, energy_kwh: float, is_ac_coupled: bool = True) -> Tuple[float, float]:
    if is_ac_coupled:
      dc_in = ACDCConverter.ac_to_dc(energy_kwh, self.inverter)
      battery_stored = dc_in * self.charge_efficiency
      battery_out = battery_stored * self.discharge_efficiency
      ac_out = ACDCConverter.dc_to_ac(battery_out, self.inverter)
      return battery_stored, ac_out

    battery_stored = energy_kwh * self.charge_efficiency
    battery_out = battery_stored * self.discharge_efficiency
    return battery_stored, battery_out


__all__ = ["BatteryRoundTrip"]
