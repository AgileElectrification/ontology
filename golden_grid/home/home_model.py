from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from pydantic import Field

from .base import OntologyBase
from .enums import DataSource


class OntologyHomeIdentity(OntologyBase):
  """Identity and context for a home/account."""

  account_id: UUID
  utility_name: str
  service_address: str
  timezone: Optional[str] = None
  latitude: Optional[float] = None
  longitude: Optional[float] = None
  customer_class: Optional[str] = None  # e.g., residential, commercial


class OntologyMeter(OntologyBase):
  """Logical meter or instrument mapping to data sources."""

  account_id: UUID
  meter_uid: str
  data_source: DataSource
  provider_ref: Optional[str] = None  # e.g., UtilityAPI meter id
  service_type: Optional[str] = None  # electric/gas/water


class OntologyAsset(OntologyBase):
  """Base class for home assets."""

  account_id: UUID
  name: str
  asset_type: str  # pv, battery, evse, hpwh


class OntologyPVAsset(OntologyAsset):
  dc_capacity_kw: Optional[float] = None
  inverter_model: Optional[str] = None
  coupling: Optional[str] = None  # ac|dc
  tilt_deg: Optional[float] = None
  azimuth_deg: Optional[float] = None


class OntologyBatteryAsset(OntologyAsset):
  usable_capacity_kwh: Optional[float] = None
  max_charge_kw: Optional[float] = None
  max_discharge_kw: Optional[float] = None
  round_trip_efficiency: Optional[float] = Field(default=None, ge=0, le=1)
  coupling: Optional[str] = None  # ac|dc


class OntologyEVSEAsset(OntologyAsset):
  max_charge_kw: Optional[float] = None


class OntologyHPWHAsset(OntologyAsset):
  tank_size_gal: Optional[float] = None


class OntologyTariffAgreement(OntologyBase):
  account_id: UUID
  schedule_name: str
  effective_date: datetime
  nem_eligible: bool = False
  export_rate_cents: Optional[float] = None
  nbc_rate_cents: Optional[float] = None
  metadata: Dict[str, Any] = Field(default_factory=dict)


class OntologyProgramEnrollment(OntologyBase):
  account_id: UUID
  program_id: str
  provider: Optional[str] = None
  status: str = "active"
  start_date: Optional[datetime] = None
  end_date: Optional[datetime] = None


class OntologyBillPeriod(OntologyBase):
  account_id: UUID
  period: str  # YYYY-MM
  start: datetime
  end: datetime
  usage_kwh: float
  energy_charges: float = 0.0
  demand_charges: float = 0.0
  nbc_charges: float = 0.0
  export_credits: float = 0.0
  fixed_fees: float = 0.0
  taxes: float = 0.0
  total_cost: float = 0.0
  rate_variant: Optional[str] = None
  components: Dict[str, float] = Field(default_factory=dict)


class OntologyAnnualBillSummary(OntologyBase):
  account_id: UUID
  year: int
  total_usage_kwh: float
  total_cost: float
  avg_effective_rate: Optional[float] = None
  component_totals: Dict[str, float] = Field(default_factory=dict)
  export_kwh: Optional[float] = None
  export_value: Optional[float] = None


class OntologyBills(OntologyBase):
  """Billing aggregates separated from the interval math."""

  account_id: UUID
  monthly: Dict[str, OntologyBillPeriod] = Field(default_factory=dict)
  annual: Dict[int, OntologyAnnualBillSummary] = Field(default_factory=dict)


class OntologyFinancials(OntologyBase):
  account_id: UUID
  avoided_cost_annual: Optional[float] = None
  lcoe_usd_per_kwh: Optional[float] = None
  npv_25yr: Optional[float] = None


class OntologyHome(OntologyBase):
  """Top-level home container composing intervals, billing, assets, and controls."""

  identity_id: UUID
  account_id: UUID
  interval_years: List[int] = Field(default_factory=list)
  ontology_interval_ids: Dict[int, UUID] = Field(default_factory=dict)  # year -> OntologyIntervals.id
  billing_id: Optional[UUID] = None
  assets: List[OntologyAsset] = Field(default_factory=list)
  meters: List[OntologyMeter] = Field(default_factory=list)
  tariff_agreement_id: Optional[UUID] = None
  enrollment_ids: List[UUID] = Field(default_factory=list)
  control_schedule_id: Optional[UUID] = None
  financials_id: Optional[UUID] = None
  data_sources: List[DataSource] = Field(default_factory=list)
  lineage: Dict[str, Any] = Field(default_factory=dict)

  @classmethod
  def from_components(
    cls,
    *,
    identity: OntologyHomeIdentity,
    intervals_by_year: Dict[int, UUID],
    account_id: UUID,
    billing: Optional[OntologyBills] = None,
    assets: Optional[List[OntologyAsset]] = None,
    meters: Optional[List[OntologyMeter]] = None,
    tariff_agreement: Optional[OntologyTariffAgreement] = None,
    enrollments: Optional[List[OntologyProgramEnrollment]] = None,
    control_schedule_id: Optional[UUID] = None,
    financials: Optional[OntologyFinancials] = None,
    data_sources: Optional[List[DataSource]] = None,
    lineage: Optional[Dict[str, Any]] = None,
  ) -> "OntologyHome":
    now = datetime.utcnow()
    return cls(
      id=identity.id,
      created_at=now,
      updated_at=now,
      metadata={},
      identity_id=identity.id,
      account_id=account_id,
      interval_years=sorted(list(intervals_by_year.keys())),
      ontology_interval_ids=intervals_by_year,
      billing_id=billing.id if billing else None,
      assets=assets or [],
      meters=meters or [],
      tariff_agreement_id=tariff_agreement.id if tariff_agreement else None,
      enrollment_ids=[e.id for e in enrollments] if enrollments else [],
      control_schedule_id=control_schedule_id,
      financials_id=financials.id if financials else None,
      data_sources=data_sources or [],
      lineage=lineage or {},
    )


def build_ontology_bills_from_hourly(
  *,
  account_id: UUID,
  timestamps: List[datetime],
  hourly_kwh: List[float],
  hourly_energy_rate: List[float],  # $/kWh for each timestamp
  monthly_customer_charge: float = 0.0,
  export_rate_cents: Optional[float] = None,
  nbc_rate_cents: Optional[float] = None,
  rate_variant_labels: Optional[Dict[int, str]] = None,
) -> OntologyBills:
  """Aggregate hourly values into OntologyBills with simple component math.

  - energy_charges = sum(max(0, kWh) * rate)
  - export_credits = sum(max(0, -kWh)) * export_rate_cents/100
  - nbc_charges = sum(max(0, -kWh)) * nbc_rate_cents/100
  - fixed_fees = monthly_customer_charge per calendar month in the data
  """
  assert len(timestamps) == len(hourly_kwh) == len(hourly_energy_rate)
  by_month: Dict[Tuple[int, int], Dict[str, float]] = {}
  span: Dict[Tuple[int, int], Tuple[datetime, datetime]] = {}
  for ts, kwh, rate in zip(timestamps, hourly_kwh, hourly_energy_rate):
    key = (ts.year, ts.month)
    bm = by_month.setdefault(
      key,
      dict(usage=0.0, energy=0.0, export_kwh=0.0, export_value=0.0, nbc=0.0, fixed=0.0, taxes=0.0),
    )
    span[key] = (span[key][0], ts) if key in span else (ts, ts)
    if kwh >= 0:
      bm["usage"] += kwh
      bm["energy"] += kwh * rate
    else:
      export = -kwh
      bm["export_kwh"] += export
      if export_rate_cents is not None:
        bm["export_value"] += export * (export_rate_cents / 100.0)
      if nbc_rate_cents is not None:
        bm["nbc"] += export * (nbc_rate_cents / 100.0)

  monthly_periods: Dict[str, OntologyBillPeriod] = {}
  for (year, month), data in by_month.items():
    start, end = span[(year, month)]
    period_key = f"{year:04d}-{month:02d}"
    total_cost = data["energy"] - data["export_value"] + data["nbc"] + monthly_customer_charge
    monthly_periods[period_key] = OntologyBillPeriod(
      id=UUID(int=0),
      created_at=datetime.utcnow(),
      updated_at=datetime.utcnow(),
      metadata={},
      account_id=account_id,
      period=period_key,
      start=start,
      end=end,
      usage_kwh=data["usage"],
      energy_charges=data["energy"],
      demand_charges=0.0,
      nbc_charges=data["nbc"],
      export_credits=data["export_value"],
      fixed_fees=monthly_customer_charge,
      taxes=0.0,
      total_cost=total_cost,
      rate_variant=(rate_variant_labels or {}).get(month),
      components={"energy": data["energy"], "export": -data["export_value"], "nbc": data["nbc"], "fixed": monthly_customer_charge},
    )

  annual: Dict[int, OntologyAnnualBillSummary] = {}
  for period_key, bp in monthly_periods.items():
    year = int(period_key.split("-")[0])
    agg = annual.setdefault(
      year,
      OntologyAnnualBillSummary(
        id=UUID(int=0),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        metadata={},
        account_id=account_id,
        year=year,
        total_usage_kwh=0.0,
        total_cost=0.0,
      ),
    )
    agg.total_usage_kwh += bp.usage_kwh
    agg.total_cost += bp.total_cost
    agg.component_totals["energy"] = agg.component_totals.get("energy", 0.0) + bp.energy_charges
    agg.component_totals["export"] = agg.component_totals.get("export", 0.0) + bp.export_credits
    agg.component_totals["nbc"] = agg.component_totals.get("nbc", 0.0) + bp.nbc_charges
    agg.component_totals["fixed"] = agg.component_totals.get("fixed", 0.0) + bp.fixed_fees
  for y, agg in annual.items():
    agg.avg_effective_rate = (agg.total_cost / agg.total_usage_kwh) if agg.total_usage_kwh > 0 else None

  bills = OntologyBills(
    id=UUID(int=0),
    created_at=datetime.utcnow(),
    updated_at=datetime.utcnow(),
    metadata={},
    account_id=account_id,
    monthly=monthly_periods,
    annual=annual,
  )
  return bills
