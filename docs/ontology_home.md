# OntologyHome — Home Container

OntologyHome is the canonical, top-level container representing a single behind-the-meter account. It composes identity metadata, interval lineage, asset inventory, tariff/program context, and optional finance/control outputs so downstream workflows can reason about a home as one coherent object.

## Core Components

- **Identity** — [`OntologyHomeIdentity`](../golden_grid/home/home_model.py) with `account_id`, `utility_name`, service address, timezone, and geo metadata.
- **Intervals** — references to [`OntologyIntervals`](../golden_grid/home/home_model.py) records (typically one per year) so large arrays live outside the container.
- **Bills** — [`OntologyBills`, `OntologyBillPeriod`, `OntologyAnnualBillSummary`](../golden_grid/home/home_model.py) capturing energy, export, NBC, and fixed charges.
- **Assets** — [`OntologyAsset`](../golden_grid/home/home_model.py) subclasses such as `OntologyPVAsset`, `OntologyBatteryAsset`, `OntologyEVSEAsset`, and `OntologyHPWHAsset`.
- **Tariffs** — [`OntologyTariffAgreement`](../golden_grid/home/home_model.py) linking to applied schedules, export/NBC rates, and effective windows.
- **Programs** — [`OntologyProgramEnrollment`](../golden_grid/home/home_model.py) documenting demand response, resiliency, or incentive participation.
- **Control** — [`OntologyControlSchedule` / `OntologyControlEvent`](../golden_grid/home/control.py) representing external control schedules or dispatch plans.
- **Financials** — [`OntologyFinancials`](../golden_grid/home/home_model.py) with optional KPIs (avoided cost, LCOE, NPV) produced by calculators in [`golden_grid/finance`](../golden_grid/finance).

## Construction Helpers

- `OntologyHome.from_components(...)` builds a home from identity, intervals, bills, assets, tariffs, programs, and optional control/finance data.
- `build_home(...)` in [`golden_grid/home/home_builders.py`](../golden_grid/home/home_builders.py) provides a higher-level helper that wires common defaults.
- `build_ontology_bills_from_hourly(...)` aggregates hourly net kWh and rate components into `OntologyBills` while preserving energy/export/NBC breakdowns.

## Layer Context

OntologyHome consumes outputs from the standard pipeline (`Raw* → Clean* → Transform* → Ontology*`). Upstream intervals live in [`golden_grid/home/intervals`](../golden_grid/home/intervals), adapters in [`golden_grid/adapters`](../golden_grid/adapters) normalize source data, physics helpers in [`golden_grid/physics`](../golden_grid/physics) derive flows, and finance utilities in [`golden_grid/finance`](../golden_grid/finance) populate the financial KPIs.

## Related References

- End-to-end example: [`workflows/complete_data_flow.py`](../workflows/complete_data_flow.py)
- Interval pipeline overview: [`docs/home_modeling.md`](./home_modeling.md)
- Module diagrams: [`docs/module_structure.md`](./module_structure.md)
