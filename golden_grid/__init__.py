"""Golden Grid package: curated top-level API re-exports.

This exposes a minimal, home-centric surface area while keeping deeper
modules organized by concern.
"""

# Home intervals and account
from .home.intervals import CleanIntervals, TransformIntervals, OntologyIntervals
from .home.account import OntologyAccount
from .home.home_model import (
  OntologyHome,
  OntologyHomeIdentity,
  OntologyMeter,
  OntologyAsset,
  OntologyPVAsset,
  OntologyBatteryAsset,
  OntologyEVSEAsset,
  OntologyHPWHAsset,
  OntologyTariffAgreement,
  OntologyProgramEnrollment,
  OntologyBills,
  OntologyBillPeriod,
  OntologyAnnualBillSummary,
  OntologyFinancials,
)
from .home.home_builders import build_home
from .home.control import (
  RawControlEvent,
  CleanControlEvent,
  OntologyControlEvent,
  OntologyControlSchedule,
)

# Enums
from .home.enums import ServiceType, CurrentType, MeasurementType, DataSource

# Adapters
from .adapters import DataAdapterFactory, TimeseriesAdapter, ControlAdapter

# Physics
from .physics import InverterModel, InverterType, ACDCConverter

# Policy (minimal)
from .policy import TariffSchedule

# Finance (minimal)
from .finance import FinancialAssumptions, LevelizedCostCalculator

__all__ = [
  # Home intervals and account
  "CleanIntervals",
  "TransformIntervals",
  "OntologyIntervals",
  "OntologyAccount",
  "OntologyHome",
  "OntologyHomeIdentity",
  "OntologyMeter",
  "OntologyAsset",
  "OntologyPVAsset",
  "OntologyBatteryAsset",
  "OntologyEVSEAsset",
  "OntologyHPWHAsset",
  "OntologyTariffAgreement",
  "OntologyProgramEnrollment",
  "OntologyBills",
  "OntologyBillPeriod",
  "OntologyAnnualBillSummary",
  "OntologyFinancials",
  # Builders
  "build_home",
  # Enums
  "ServiceType",
  "CurrentType",
  "MeasurementType",
  "DataSource",
  # Control
  "RawControlEvent",
  "CleanControlEvent",
  "OntologyControlEvent",
  "OntologyControlSchedule",
  # Adapters
  "DataAdapterFactory",
  "TimeseriesAdapter",
  "ControlAdapter",
  # Physics
  "InverterModel",
  "InverterType",
  "ACDCConverter",
  # Policy
  "TariffSchedule",
  # Finance
  "FinancialAssumptions",
  "LevelizedCostCalculator",
]
