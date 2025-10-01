# Workflows

This directory contains runnable demonstrations of the Golden Grid pipeline and extension mechanisms. Use Python 3.10+ and install dependencies via `uv` from the project `pyproject.toml`.

## Running

```bash
uv sync
python workflows/complete_data_flow.py
```

Alternatively, after installing the project in editable mode (see below):

```bash
# install locally (editable)
uv pip install -e .[dev]

# run as modules
python -m workflows.extensions_basics
python -m workflows.extensions_dynamic

# or via console scripts
gg-extensions-basics
gg-extensions-dynamic
```

## Workflow Index

- **Complete pipeline** — [`complete_data_flow.py`](./complete_data_flow.py)
  - End-to-end demo covering adapters, cleaning, physics, tariff application, and finance calculators.
  - Run with `python workflows/complete_data_flow.py`.
- **Partial electrification** — [`partial_electrification_flow.py`](./partial_electrification_flow.py)
  - Focused flow without battery; highlights UtilityAPI + DERAPI ingestion and tariff enrichment.
- **Partial electrification + battery** — [`partial_electrification_with_battery.py`](./partial_electrification_with_battery.py)
  - Adds battery SoC and round-trip modelling on top of the partial electrification workflow.
- **Tariff tooling** — [`arcadia_tariff_example.py`](./arcadia_tariff_example.py) and [`tools/print_tou_rates.py`](./tools/print_tou_rates.py)
  - Parse Arcadia payloads, enrich TOU periods, and inspect hourly rates from the CLI.
- **Payload fixtures** — [`payloads/`](./payloads)
  - Sample JSON files used by the workflows above (UtilityAPI, DERAPI, control dispatch, Arcadia tariffs).

## Extension System

- **Registry & composition** — [`extensions_basics.py`](./extensions_basics.py)
  - Shows how to register extensions (California + V2G), compose models (`CaliforniaAccountExtended` + V2G), serialize with metadata, and negotiate capabilities.
  - Run with `python workflows/extensions_basics.py`.
- **Dynamic extension creation** — [`extensions_dynamic.py`](./extensions_dynamic.py)
  - Demonstrates `DynamicExtensionCreator`, runtime schema construction, and instance inspection.
  - Run with `python workflows/extensions_dynamic.py`.

## Notes

- Workflows are self-contained and do not modify core ontology structures.
- Extensions add fields without breaking existing models/flows.
- See [`golden_grid/extensions/`](../golden_grid/extensions) for implementation details.
