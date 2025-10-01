# -*- coding: utf-8 -*-
"""
Partial Electrification Flow Example

Scenario: A home with solar only (no battery). Gas remains for space and water heating,
so site_load ≈ home_load. Demonstrates ingestion from UtilityAPI (Blocks) and DERAPI (site solar)
to build Raw→Clean→Transform→Ontology intervals and then compose an OntologyHome container.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

sys.path.append(str(Path(__file__).parent.parent))

from golden_grid import (
  CleanIntervals,
  CurrentType,
  DataAdapterFactory,
  DataSource,
  MeasurementType,
  OntologyControlEvent,
  OntologyControlSchedule,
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
from golden_grid.physics import ACDCConverter, InverterModel, InverterType
from golden_grid.policy import ArcadiaTariffAdapter
from golden_grid.policy.rate_utils import tariff_to_hourly_rates


def load_json(rel_path: str):
  here = Path(__file__).parent
  with open(here / "payloads" / rel_path, "r") as f:
    return json.load(f)


def main():
  print("=== PARTIAL ELECTRIFICATION EXAMPLE ===")
  account_id = uuid4()

  # Load payloads
  utility_blocks = load_json("utilityapi_intervals_blocks.json")
  derapi_solar = load_json("derapi_solar_intervals.json")
  control_events_payload = load_json("control_dispatch_event.json")
  arcadia_tariff = load_json("arcadia_tariff.json")
  arcadia_tou = load_json("arcadia_tou_windows.json")

  # Step 1: Raw ingest
  utility_adapter = DataAdapterFactory.create_adapter(DataSource.UTILITY_API)
  raw_net = utility_adapter.parse_intervals(utility_blocks, account_id)

  der_adapter = DataAdapterFactory.create_adapter(DataSource.DER_API)
  raw_solar = der_adapter.parse_intervals(derapi_solar, account_id)

  raw_intervals = raw_net + raw_solar
  print(f"Raw records: {len(raw_intervals)}; sources={sorted({r.source.value for r in raw_intervals})}")

  # Step 2: Clean
  clean_intervals = []
  for raw in raw_intervals:
    year = raw.start.year
    if raw.source == DataSource.DER_API:
      measurement_type = MeasurementType.GENERATION
      current_type = CurrentType.DC
    else:
      # Choose net stream if present; otherwise treat as import/export as-is
      stream = str(raw.source_metadata.get("stream", "net"))
      measurement_type = (
        MeasurementType.NET if stream == "net" else MeasurementType.IN if stream == "import" else MeasurementType.OUT
      )
      current_type = CurrentType.AC

    ints = int(raw.source_metadata.get("interval_seconds", 3600))
    # Convert values to energy kWh
    values = []
    for v in raw.values:
      if v is None:
        values.append(0.0)
        continue
      if (raw.units or "kWh").lower() == "kw":
        values.append(float(v) * (ints / 3600.0))
      elif (raw.units or "kWh").lower() == "wh":
        values.append(float(v) / 1000.0)
      else:
        values.append(float(v))

    # Build per-interval timestamps
    from datetime import timedelta

    count = len(values)
    timestamps = [ensure_utc(raw.start) + timedelta(seconds=ints * i) for i in range(count)]

    clean = CleanIntervals(
      id=uuid4(),
      created_at=datetime.now(timezone.utc),
      updated_at=datetime.now(timezone.utc),
      raw_id=raw.id,
      account_id=raw.account_id,
      year=year,
      service_type=raw.service_type or ServiceType.ELECTRIC,
      measurement_type=measurement_type,
      current_type=current_type,
      timestamps=timestamps,
      values=values,
      units="kWh",
      interval_seconds=ints,
      completeness=1.0,
      interpolated_count=0,
      process_metadata={"source_stream": raw.source_metadata.get("stream")},
    )
    clean_intervals.append(clean)

  print(f"Clean records: {len(clean_intervals)}")

  # Step 3: Transform
  inverter = InverterModel(
    inverter_type=InverterType.STRING,
    rated_power_kw=7.6,
    max_efficiency=0.98,
    euro_efficiency=0.97,
    cec_efficiency=0.97,
    tare_loss_watts=20,
  )

  transforms = []
  solar_ac_values = None
  for c in clean_intervals:
    if c.measurement_type == MeasurementType.GENERATION:
      ac_values = []
      for dc_energy_kwh in c.values:
        dc_kw = dc_energy_kwh * (3600.0 / c.interval_seconds)
        ac_kw = max(0.0, ACDCConverter.dc_to_ac(dc_kw, inverter))
        ac_values.append(ac_kw * (c.interval_seconds / 3600.0))
      solar_ac_values = ac_values
      t = TransformIntervals(
        id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        clean_id=c.id,
        account_id=c.account_id,
        year=c.year,
        service_type=ServiceType.ELECTRIC,
        values=ac_values,
        timestamps=c.timestamps,
        units="kWh",
        current_type=CurrentType.AC,
        inverter_efficiency=inverter.cec_efficiency,
        selection_metadata={"reason": "solar_dc_to_ac"},
        generation=ac_values,
      )
    else:
      net = c.values
      pv = solar_ac_values or [0.0] * len(net)
      site = [n + p for n, p in zip(net, pv)]
      t = TransformIntervals(
        id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        clean_id=c.id,
        account_id=c.account_id,
        year=c.year,
        service_type=c.service_type,
        values=net,
        timestamps=c.timestamps,
        units="kWh",
        current_type=CurrentType.AC,
        inverter_efficiency=None,
        selection_metadata={"reason": "utility_net"},
        site_load=site,
        home_load=site,
      )
    transforms.append(t)

  # Step 4: OntologyIntervals aggregate (minimal: daily totals)
  net_t = next(t for t in transforms if t.generation is None)
  gen_t = next(t for t in transforms if t.generation is not None)
  total_consumption = sum(net_t.site_load or [])
  total_generation = sum(gen_t.generation or [])
  net_grid = sum(net_t.values)
  hourly_profile = (net_t.values + [0.0] * 8736)[:8760]
  monthly_totals = {7: sum(net_t.values)}
  peak_demand = max((net_t.site_load or [0.0]))
  peak_time = net_t.timestamps[0]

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
    self_consumption_ratio=(total_consumption - max(0.0, net_grid)) / total_generation if total_generation > 0 else 0.0,
    grid_export_hours=sum(1 for v in net_t.values if v < 0),
    data_completeness=1.0,
    data_sources=[DataSource.UTILITY_API, DataSource.DER_API],
    lineage_metadata={"example": "partial_electrification"},
  )

  print("OntologyIntervals summary:")
  print(
    f"  Consumption={ontology.total_consumption_kwh:.1f}kWh, Generation={ontology.total_generation_kwh:.1f}kWh, Net={ontology.net_grid_kwh:.1f}kWh"
  )

  # Step 5: Build OntologyBills from hourly using Arcadia tariff
  adapter = ArcadiaTariffAdapter()
  raw_tariff = adapter.parse_tariff(arcadia_tariff)
  schedule = adapter.to_tariff_schedule(raw_tariff)
  tou_periods = adapter.parse_tou_periods(arcadia_tou)
  schedule = adapter.enrich_tariff_schedule_with_tou(schedule, tou_periods)
  hourly_rates = tariff_to_hourly_rates(schedule, net_t.timestamps, default_rate=0.31)
  identity = OntologyHomeIdentity(
    id=uuid4(),
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
    metadata={},
    account_id=account_id,
    utility_name="PG&E",
    service_address="123 Main St, CA",
  )

  pv = OntologyPVAsset(
    id=uuid4(),
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
    metadata={},
    account_id=account_id,
    name="Roof PV",
    asset_type="pv",
    dc_capacity_kw=7.6,
    inverter_model="SolarEdge-SE7600",
    coupling="ac",
  )

  tariff = OntologyTariffAgreement(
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
  )

  bills = build_ontology_bills_from_hourly(
    account_id=account_id,
    timestamps=net_t.timestamps,
    hourly_kwh=net_t.values,
    hourly_energy_rate=hourly_rates,
    monthly_customer_charge=schedule.monthly_customer_charge,
    export_rate_cents=8.0,
    nbc_rate_cents=3.0,
  )

  home = OntologyHome.from_components(
    identity=identity,
    intervals_by_year={ontology.year: ontology.id},
    account_id=account_id,
    billing=bills,
    assets=[pv],
    meters=[],
    tariff_agreement=tariff,
    enrollments=[],
    control_schedule_id=None,
    financials=None,
    data_sources=[DataSource.UTILITY_API, DataSource.DER_API],
    lineage={"built_by": "partial_electrification_flow.py"},
  )

  print("\nBills summary:")
  for k, bp in bills.monthly.items():
    print(f"  {k}: usage={bp.usage_kwh:.1f} kWh, total=${bp.total_cost:.2f}")

  print("\nConstructed OntologyHome:")
  print(f"  account_id={home.account_id}")
  print(f"  years={home.interval_years}")
  print(f"  assets={[a.asset_type for a in home.assets]}")

  # Step 6: Parse a control dispatch event (DataSource.CONTROL) and attach as a control schedule
  control_adapter = DataAdapterFactory.create_adapter(DataSource.CONTROL)
  events = control_adapter.parse_control_events(control_events_payload)
  control_events = []
  for e in events:
    start = ensure_utc(datetime.fromisoformat(e["start"].replace("Z", "+00:00")))
    end = ensure_utc(datetime.fromisoformat(e["end"].replace("Z", "+00:00")))
    control_events.append(
      OntologyControlEvent(
        id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        metadata={"idempotency_key": e.get("idempotency_key")},
        account_id=account_id,
        origin=DataSource.CONTROL,
        asset_type="battery",
        asset_id=e.get("asset_id"),
        start=start,
        end=end,
        setpoint_kw=e.get("setpoint_kw"),
        energy_kwh=None,
        priority=int(e.get("priority", 0)),
        program_id=e.get("program_id"),
        tags={},
      )
    )
  schedule = OntologyControlSchedule(
    id=uuid4(),
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
    metadata={},
    account_id=account_id,
    events=control_events,
    scheduler_metadata={"source": "derapi.control"},
  )
  # Reference schedule from home
  home.control_schedule_id = schedule.id

  print("\nAttached control schedule (DataSource.CONTROL):")
  for evt in schedule.events:
    print(
      f"  {evt.program_id}: {evt.asset_type} {evt.asset_id} {evt.start.isoformat()} → {evt.end.isoformat()} setpoint={evt.setpoint_kw} kW"
    )


if __name__ == "__main__":
  main()
