# Timeseries & Control — Adapters and Control

This document clarifies how the energy time series and control channels map into the ontology and adapter implementations.

- Energy time series channel
  - Source of behind-the-meter telemetry or modeled intervals: site/home load, PV/battery energy, state of charge, device states (HPWH/EVSE)
  - Adapter: TimeseriesAdapter → RawIntervals with `source=DataSource.TIMESERIES`
  - Streams: `site_load_kw`, `home_load_kw` (kW), converted to kWh in the Clean layer using `interval_seconds`

- Control channel
  - Source of portfolio control/dispatch: program enrollments, control events with setpoints or constraints
  - Adapter: ControlAdapter → `parse_control_events(...)` → `list[dict]`
  - Models: RawControlEvent → CleanControlEvent → OntologyControlEvent; grouped as OntologyControlSchedule
  - Control events attach to OntologyHome via `control_schedule_id` and to lineage metadata of intervals/bills when relevant

- DERAPI mapping
  - Timeseries-equivalent telemetry via DERAPI Sites/Assets: consumption-intervals, solar-intervals, battery-intervals
  - Control-equivalent via DERAPI Control Events and Programs (program_id targeting, immutable events with cancel/supersede)

- UtilityAPI mapping
  - Intervals (Blocks): `readings[].datapoints.{net,fwd,rev,gen,max}` + `interval_seconds`
  - Adapter: UtilityAPIAdapter supports both legacy and Blocks shapes; stream name recorded in `source_metadata.stream`

See also: `docs/ontology_home.md` and `plan.md`.
