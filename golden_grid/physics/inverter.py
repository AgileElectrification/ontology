"""Inverter models and efficiency handling."""

from typing import List, Tuple

from pydantic import BaseModel, Field

from .types import InverterType


class InverterModel(BaseModel):
  """Model for inverter specifications and efficiency curves."""

  inverter_type: InverterType
  rated_power_kw: float = Field(default=..., gt=0)
  max_efficiency: float = Field(default=..., ge=0.9, le=0.99)
  euro_efficiency: float = Field(default=..., ge=0.9, le=0.99)
  cec_efficiency: float = Field(default=..., ge=0.9, le=0.99)
  tare_loss_watts: float = Field(default=..., ge=0, le=100)
  efficiency_curve: List[Tuple[float, float]] = Field(
    default=[
      (0.1, 0.90),
      (0.2, 0.94),
      (0.3, 0.95),
      (0.5, 0.96),
      (0.75, 0.96),
      (1.0, 0.95),
    ]
  )

  def get_efficiency(self, load_ratio: float) -> float:
    """Return inverter efficiency for the provided load ratio (0-1)."""
    if load_ratio <= 0:
      return 0.0

    for i in range(len(self.efficiency_curve) - 1):
      x1, y1 = self.efficiency_curve[i]
      x2, y2 = self.efficiency_curve[i + 1]
      if x1 <= load_ratio <= x2:
        return y1 + (y2 - y1) * (load_ratio - x1) / (x2 - x1)

    return self.efficiency_curve[-1][1]


__all__ = ["InverterModel"]
