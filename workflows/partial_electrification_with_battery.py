# -*- coding: utf-8 -*-
"""
Partial Electrification with Battery Example

Scenario: Home with solar + battery (no full electrification of heating loads).
Demonstrates ingestion of UtilityAPI Blocks (net), DERAPI solar intervals, and
DERAPI battery intervals. Computes site/home loads including battery charging/discharging,
aggregates OntologyIntervals, builds OntologyBills using a TariffSchedule via
tariff_to_hourly_rates, and composes an OntologyHome.
"""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

sys.path.append(str(Path(__file__).parent.parent))

from golden_grid import (
  CleanIntervals,
  CurrentType,
  DataAdapterFactory,
  DataSource,
  MeasurementType,
  OntologyBatteryAsset,
  OntologyHome,
  OntologyHomeIdentity,
  OntologyIntervals,
  OntologyPVAsset,
  OntologyTariffAgreement,
  ServiceType,
  TransformIntervals,
)
from golden_grid.home.home_model import build_ontology_bills_from_hourly
from golden_grid.home.time_utils import ensure_utc
from golden_grid.physics import InverterModel, InverterType
from golden_grid.policy import ArcadiaTariffAdapter
from golden_grid.policy.rate_utils import tariff_to_hourly_rates


def load_json(rel_path: str):
  here = Path(__file__).parent
  with open(here / "payloads" / rel_path, "r") as f:
    return json.load(f)


def split_battery_stream(values):
  # values in kWh; negative = discharge, positive = charge
  charge = [max(0.0, v) if v is not None else 0.0 for v in values]
  discharge = [max(0.0, -v) if v is not None else 0.0 for v in values]
  return charge, discharge


def apply_battery_constraints(
  values_kwh,
  *,
  timestamps,
  capacity_kwh: float,
  initial_soc_percent: float = 50.0,
  min_soc_percent: float = 20.0,
  max_soc_percent: float = 95.0,
  max_power_kw: float = 5.0,
  interval_seconds: int = 3600,
):
  """
  Apply simple SoC window and power limit constraints.
  Returns (charge_kwh, discharge_kwh, soc_percent_series)
  """
  soc = initial_soc_percent / 100.0 * capacity_kwh
  dt_hours = interval_seconds / 3600.0
  max_energy_per_interval = max_power_kw * dt_hours
  charge_out = []
  discharge_out = []
  soc_series = []
  min_energy = min_soc_percent / 100.0 * capacity_kwh
  max_energy = max_soc_percent / 100.0 * capacity_kwh
  for v in values_kwh:
    req = 0.0 if v is None else float(v)
    # Positive = charge request, Negative = discharge request
    if req >= 0:
      # charge limited by power and headroom to max
      allowed = min(req, max_energy_per_interval, max(0.0, max_energy - soc))
      soc += allowed
      charge_out.append(allowed)
      discharge_out.append(0.0)
    else:
      req_dis = -req
      # discharge limited by power and available above min
      allowed_dis = min(req_dis, max_energy_per_interval, max(0.0, soc - min_energy))
      soc -= allowed_dis
      charge_out.append(0.0)
      discharge_out.append(allowed_dis)
    soc_series.append(0.0 if capacity_kwh <= 0 else (soc / capacity_kwh) * 100.0)
  return charge_out, discharge_out, soc_series


def main():
  print("=== PARTIAL ELECTRIFICATION WITH BATTERY ===")
  account_id = uuid4()

  # Payloads
  utility_blocks = load_json("utilityapi_intervals_blocks.json")
  derapi_solar = load_json("derapi_solar_intervals.json")
  derapi_batt = load_json("derapi_battery_intervals.json")
  arcadia_tariff = load_json("arcadia_tariff.json")
  arcadia_tou = load_json("arcadia_tou_windows.json")

  # Raw
  utility_adapter = DataAdapterFactory.create_adapter(DataSource.UTILITY_API)
  raw_net = utility_adapter.parse_intervals(utility_blocks, account_id)
  der_adapter = DataAdapterFactory.create_adapter(DataSource.DER_API)
  raw_solar = der_adapter.parse_intervals(derapi_solar, account_id)
  raw_batt = der_adapter.parse_intervals(derapi_batt, account_id)

  raw_all = raw_net + raw_solar + raw_batt
  print(f"Raw records: {len(raw_all)}")

  # Clean
  clean_all = []
  for raw in raw_all:
    stream = str(raw.source_metadata.get("stream", "net"))
    if raw.source == DataSource.DER_API and stream == "battery":
      measurement_type = MeasurementType.NET  # Interpret sign later
      current_type = CurrentType.AC
    elif raw.source == DataSource.DER_API:
      measurement_type = MeasurementType.GENERATION
      current_type = CurrentType.DC
    else:
      # Utility streams: net/import/export
      measurement_type = (
        MeasurementType.NET if stream == "net" else MeasurementType.IN if stream == "import" else MeasurementType.OUT
      )
      current_type = CurrentType.AC
    ints = int(raw.source_metadata.get("interval_seconds", 3600))
    vals = []
    for v in raw.values:
      if v is None:
        vals.append(0.0)
      elif (raw.units or "kWh").lower() == "kw":
        vals.append(float(v) * (ints / 3600.0))
      elif (raw.units or "kWh").lower() == "wh":
        vals.append(float(v) / 1000.0)
      else:
        vals.append(float(v))
    count = len(vals)
    timestamps = [ensure_utc(raw.start) + timedelta(seconds=ints * i) for i in range(count)]
    clean = CleanIntervals(
      id=uuid4(),
      created_at=datetime.now(timezone.utc),
      updated_at=datetime.now(timezone.utc),
      raw_id=raw.id,
      account_id=raw.account_id,
      year=raw.start.year,
      service_type=ServiceType.ELECTRIC,
      measurement_type=measurement_type,
      current_type=current_type,
      timestamps=timestamps,
      values=vals,
      units="kWh",
      interval_seconds=ints,
      completeness=1.0,
      interpolated_count=0,
      process_metadata={"stream": stream},
    )
    clean_all.append(clean)

  # Transform
  inverter = InverterModel(
    inverter_type=InverterType.STRING,
    rated_power_kw=7.6,
    max_efficiency=0.98,
    euro_efficiency=0.97,
    cec_efficiency=0.97,
    tare_loss_watts=20,
  )

  transforms = []
  solar_ac = None
  battery_charge = None
  battery_discharge = None
  battery_soc_series = None

  for c in clean_all:
    stream = str(c.process_metadata.get("stream"))
    if c.measurement_type == MeasurementType.GENERATION and stream != "battery":
      # PV DC → AC energy
      ac_vals = []
      for dc_kwh in c.values:
        dc_kw = dc_kwh * (3600.0 / c.interval_seconds)
        ac_kw = 0.97 * dc_kw  # simple fixed efficiency for example
        ac_vals.append(ac_kw * (c.interval_seconds / 3600.0))
      solar_ac = ac_vals
      t = TransformIntervals(
        id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        clean_id=c.id,
        account_id=c.account_id,
        year=c.year,
        service_type=ServiceType.ELECTRIC,
        values=ac_vals,
        timestamps=c.timestamps,
        units="kWh",
        current_type=CurrentType.AC,
        inverter_efficiency=inverter.cec_efficiency,
        selection_metadata={"reason": "solar_dc_to_ac"},
        generation=ac_vals,
      )
    elif stream == "battery":
      # Constrain by SoC window and max power
      charge_req, discharge_req = split_battery_stream(c.values)
      # Rebuild signed request from separate lists to feed constraint helper
      signed = [cr if cr > 0 else (-dr if dr > 0 else 0.0) for cr, dr in zip(charge_req, discharge_req)]
      charge, discharge, soc_series = apply_battery_constraints(
        signed,
        timestamps=c.timestamps,
        capacity_kwh=10.0,
        initial_soc_percent=derapi_batt[0].get("soc_percent", 50.0)
        if isinstance(derapi_batt, list) and derapi_batt
        else 50.0,
        min_soc_percent=20.0,
        max_soc_percent=95.0,
        max_power_kw=5.0,
        interval_seconds=c.interval_seconds,
      )
      battery_charge = charge
      battery_discharge = discharge
      battery_soc_series = soc_series
      # Keep a transform record to carry timestamps/metadata
      t = TransformIntervals(
        id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        clean_id=c.id,
        account_id=c.account_id,
        year=c.year,
        service_type=ServiceType.BATTERY,
        values=c.values,
        timestamps=c.timestamps,
        units="kWh",
        current_type=CurrentType.AC,
        inverter_efficiency=None,
        selection_metadata={"reason": "battery_energy_stream"},
      )
    else:
      # Net stream from utility
      t = TransformIntervals(
        id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        clean_id=c.id,
        account_id=c.account_id,
        year=c.year,
        service_type=ServiceType.ELECTRIC,
        values=c.values,
        timestamps=c.timestamps,
        units="kWh",
        current_type=CurrentType.AC,
        inverter_efficiency=None,
        selection_metadata={"reason": "utility_net"},
      )
    transforms.append(t)

  # Aggregate daily metrics (single-day sample data)
  net_t = next(t for t in transforms if t.selection_metadata.get("reason") == "utility_net")
  gen_t = next(t for t in transforms if t.generation is not None)
  pv = solar_ac or [0.0] * len(net_t.values)
  batt_dis = battery_discharge or [0.0] * len(net_t.values)
  batt_chg = battery_charge or [0.0] * len(net_t.values)
  site = [n + p + d for n, p, d in zip(net_t.values, pv, batt_dis)]
  home = [s - c for s, c in zip(site, batt_chg)]

  # Update the net transform with derived fields
  net_t.site_load = site
  net_t.home_load = home
  total_consumption = sum(site)
  total_generation = sum(pv) + sum(batt_dis)
  net_grid = sum(net_t.values)
  hourly_profile = (net_t.values + [0.0] * 8736)[:8760]
  monthly_totals = {7: sum(net_t.values)}
  peak_demand = max(site)
  peak_time = net_t.timestamps[site.index(peak_demand)]

  scr = 0.0
  if total_generation > 0:
    scr = (total_consumption - max(0.0, net_grid)) / total_generation
    scr = max(0.0, min(1.0, scr))

  ontology = OntologyIntervals(
    id=uuid4(),
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
    account_id=account_id,
    year=net_t.year,
    transform_ids=[t.id for t in transforms],
    total_consumption_kwh=total_consumption,
    total_generation_kwh=total_generation,
    net_grid_kwh=net_grid,
    total_cost=0.0,
    avoided_cost=None,
    hourly_profile=hourly_profile,
    monthly_totals=monthly_totals,
    peak_demand_kw=peak_demand,
    peak_demand_time=peak_time,
    self_consumption_ratio=scr,
    grid_export_hours=sum(1 for v in net_t.values if v < 0),
    data_completeness=1.0,
    data_sources=[DataSource.UTILITY_API, DataSource.DER_API],
    lineage_metadata={"example": "partial_with_battery"},
  )

  print("OntologyIntervals summary (with battery):")
  print(
    f"  Consumption={ontology.total_consumption_kwh:.1f}kWh, Generation={ontology.total_generation_kwh:.1f}kWh, Net={ontology.net_grid_kwh:.1f}kWh"
  )

  # Tariff and hourly rates from Arcadia payload
  adapter = ArcadiaTariffAdapter()
  raw_tariff = adapter.parse_tariff(arcadia_tariff)
  schedule = adapter.to_tariff_schedule(raw_tariff)
  tou_periods = adapter.parse_tou_periods(arcadia_tou)
  schedule = adapter.enrich_tariff_schedule_with_tou(schedule, tou_periods)
  hourly_rates = tariff_to_hourly_rates(schedule, net_t.timestamps, default_rate=0.31)

  # Bills
  bills = build_ontology_bills_from_hourly(
    account_id=account_id,
    timestamps=net_t.timestamps,
    hourly_kwh=net_t.values,
    hourly_energy_rate=hourly_rates,
    monthly_customer_charge=schedule.monthly_customer_charge,
    export_rate_cents=8.0,
    nbc_rate_cents=3.0,
  )

  # Home container
  identity = OntologyHomeIdentity(
    id=uuid4(),
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
    metadata={},
    account_id=account_id,
    utility_name="PG&E",
    service_address="123 Main St, CA",
  )
  pv_asset = OntologyPVAsset(
    id=uuid4(),
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
    metadata={},
    account_id=account_id,
    name="Roof PV",
    asset_type="pv",
    dc_capacity_kw=7.6,
  )
  bat_asset = OntologyBatteryAsset(
    id=uuid4(),
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
    metadata={},
    account_id=account_id,
    name="Garage Battery",
    asset_type="battery",
    usable_capacity_kwh=10.0,
  )
  home = OntologyHome.from_components(
    identity=identity,
    intervals_by_year={ontology.year: ontology.id},
    account_id=account_id,
    billing=bills,
    assets=[pv_asset, bat_asset],
    meters=[],
    tariff_agreement=OntologyTariffAgreement(
      id=uuid4(),
      created_at=datetime.now(timezone.utc),
      updated_at=datetime.now(timezone.utc),
      metadata={},
      account_id=account_id,
      schedule_name=schedule.schedule_name,
      effective_date=schedule.effective_date,
      nem_eligible=schedule.is_nem_eligible,
      export_rate_cents=8.0,
      nbc_rate_cents=3.0,
    ),
    enrollments=[],
    control_schedule_id=None,
    financials=None,
    data_sources=[DataSource.UTILITY_API, DataSource.DER_API],
    lineage={"built_by": "partial_electrification_with_battery.py"},
  )

  print("\nBills summary (with battery):")
  for k, bp in bills.monthly.items():
    print(f"  {k}: usage={bp.usage_kwh:.1f} kWh, total=${bp.total_cost:.2f}")

  if battery_soc_series:
    print("\nBattery SoC sample (%):", [round(x, 1) for x in battery_soc_series[:6]], "...")


if __name__ == "__main__":
  main()
