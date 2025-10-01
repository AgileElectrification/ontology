from typing import Dict, List, Optional
from uuid import UUID

from .enums import DataSource
from .home_model import (
  OntologyAsset,
  OntologyBills,
  OntologyFinancials,
  OntologyHome,
  OntologyHomeIdentity,
  OntologyMeter,
  OntologyTariffAgreement,
  build_ontology_bills_from_hourly,
)


def build_home(
  *,
  identity: OntologyHomeIdentity,
  account_id: UUID,
  intervals_by_year: Dict[int, UUID],
  assets: Optional[List[OntologyAsset]] = None,
  meters: Optional[List[OntologyMeter]] = None,
  tariff_agreement: Optional[OntologyTariffAgreement] = None,
  bills: Optional[OntologyBills] = None,
  financials: Optional[OntologyFinancials] = None,
  data_sources: Optional[List[DataSource]] = None,
) -> OntologyHome:
  """High level convenience wrapper around OntologyHome.from_components."""
  return OntologyHome.from_components(
    identity=identity,
    intervals_by_year=intervals_by_year,
    account_id=account_id,
    billing=bills,
    assets=assets,
    meters=meters,
    tariff_agreement=tariff_agreement,
    enrollments=[],
    control_schedule_id=None,
    financials=financials,
    data_sources=data_sources or [],
    lineage={"builder": "home_builders.build_home"},
  )


__all__ = ["build_home", "build_ontology_bills_from_hourly"]
