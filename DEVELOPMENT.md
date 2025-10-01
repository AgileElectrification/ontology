# Development

This guide consolidates quick start steps, curated API imports, and developer commands. Prefer `uv` for environment management.

## Quick Start

```bash
# 1) Create and activate a virtual environment
uv venv .venv
source .venv/bin/activate

# 2) Install dependencies (choose extras as needed)
uv sync              # or: uv sync --extra dev --extra viz

# 3) Run the end‑to‑end example (validation)
python workflows/complete_data_flow.py
```

Extras
- `--extra dev`: tools like ruff, mypy, pytest.
- `--extra viz`: optional visualization utilities.

## Curated API (Imports)

Common, home‑centric imports:

- Intervals and account
  - `from golden_grid import CleanIntervals, TransformIntervals, OntologyIntervals, OntologyAccount`
- Enums
  - `from golden_grid import ServiceType, CurrentType, MeasurementType, DataSource`
- Adapters
  - `from golden_grid import DataAdapterFactory`
- Physics
  - `from golden_grid import InverterModel, InverterType, ACDCConverter`
- Tariffs and finance (minimal)
  - `from golden_grid import TariffSchedule, FinancialAssumptions, LevelizedCostCalculator`

Subpackages are available for deeper access:
- `golden_grid.home.*` (enums, intervals, utils)
- `golden_grid.adapters.*`
- `golden_grid.physics.*`
- `golden_grid.policy.*`
- `golden_grid.finance.*`

## Developer Commands

Formatting, lint, and type checking (via uv):

```bash
uv run ruff format golden_grid workflows
uv run ruff check
uv run mypy golden_grid workflows
```

Run workflows as modules or via scripts:

```bash
python -m workflows.extensions_basics   # or open: workflows/extensions_basics.py
python -m workflows.extensions_dynamic  # or open: workflows/extensions_dynamic.py

# or console scripts if installed
gg-extensions-basics
gg-extensions-dynamic
```

Quick links
- Workflows index: [workflows/README.md](workflows/README.md)
- Complete flow: [workflows/complete_data_flow.py](workflows/complete_data_flow.py)
- Module diagrams: [docs/module_structure.md](docs/module_structure.md)

## Conventions

- Time: timezone‑aware UTC from the Clean layer onward.
- Units: interval `values` in kWh (convert kW using interval duration).
- Arrays: aligned lengths/order across a record.

## Validation

- Primary smoke test: `python workflows/complete_data_flow.py` — completes without exceptions and prints multi‑step summary, tariff results, avoided costs, and LCOE.
