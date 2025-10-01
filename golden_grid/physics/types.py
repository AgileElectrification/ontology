"""Common types and enums for DER physics models."""

from enum import Enum


class InverterType(str, Enum):
  """Types of inverters in DER systems."""

  STRING = "string"
  CENTRAL = "central"
  MICRO = "micro"
  BATTERY = "battery"
  HYBRID = "hybrid"


class EnergyFlow(str, Enum):
  """Direction of energy flow."""

  GENERATION = "generation"
  CHARGING = "charging"
  DISCHARGING = "discharging"
  SELF_CONSUMPTION = "self_consumption"


__all__ = ["InverterType", "EnergyFlow"]
