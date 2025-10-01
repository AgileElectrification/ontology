from enum import Enum


class ServiceType(str, Enum):
  ELECTRIC = "electric"
  GAS = "gas"
  WATER = "water"
  SOLAR = "solar"
  BATTERY = "battery"


class CurrentType(str, Enum):
  AC = "ac"
  DC = "dc"


class MeasurementType(str, Enum):
  NET = "net"  # Net meter reading
  IN = "in"  # Energy imported from grid
  OUT = "out"  # Energy exported to grid
  GENERATION = "generation"  # Total generation
  CONSUMPTION = "consumption"  # Total consumption


class DataSource(str, Enum):
  UTILITY_API = "utility_api"
  GREEN_BUTTON = "green_button"
  DER_API = "der_api"
  TIMESERIES = "timeseries"
  CONTROL = "control"
  ARCADIA = "arcadia"
  MANUAL = "manual"
