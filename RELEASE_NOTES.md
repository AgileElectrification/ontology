# Golden Grid 1.0 Release Notes

## Highlights
- Stable DER ontology providing shared language for physics, tariffs, and finance behind the meter (see `README.md`).
- Five-layer interval pipeline (Raw → Clean → Transform → Ontology → Analysis) with completeness metadata and AC/DC handling (`docs/home_modeling.md`, `golden_grid/home/intervals`).
- Adapter coverage for UtilityAPI, DER API, energy time series, and control schedule payloads through `golden_grid/adapters/factory.py`, enabling multi-source ingestion out of the box.
- Data source enums and adapters now use the updated terminology (`DataSource.TIMESERIES` and `DataSource.CONTROL`) so downstream integrations align with the documentation language.
- Finance and policy stack covering avoided cost, LCOE, and tariff schedules, with NEM, TOU, and demand constructs (`golden_grid/finance`, `golden_grid/policy/tariff_policy_ontology.py`).
- Extension ecosystem including California regional fields and V2G technology support (`golden_grid/extensions`).

## Workflows & Tooling
- Complete demo flow in `workflows/complete_data_flow.py` exercising adapters through tariff and finance outputs with inverter modeling.
- Partial electrification flows (`workflows/partial_electrification_flow.py`, `workflows/partial_electrification_with_battery.py`) demonstrating incremental DER adoption and storage effects.
- Tariff utilities (`workflows/arcadia_tariff_example.py`, `workflows/tools/print_tou_rates.py`) parsing Arcadia payloads and surfacing hourly TOU pricing for QA.
- Developer setup documented in `DEVELOPMENT.md`, including `uv` environment steps, lint/type checks, and the curated API exposed in `golden_grid/__init__.py`.

## Documentation
- Domain definitions in `docs/glossary.md` and `docs/load_definitions.md` standardize terminology for site load, home load, DER assets, and policy acronyms.
- Architecture visuals (`docs/home_modeling.md`, `docs/module_structure.md`, `ontology_mermaid.md`) map the interval pipeline and package structure.
- Governance and guardrails (`GOVERNANCE.md`, `AGENTS.md`) outline contribution rules, release cadence, and agent-specific instructions.
- Narrative playbook in `ontology_playbook.md` illustrates applying the ontology to electrification planning scenarios.

## Known Gaps
- Battery and EV depth remains on the roadmap (see the future asset table in `README.md`).
- Tariff catalog breadth needs expansion beyond the Arcadia adapter (`golden_grid/policy/arcadia_tariff_adapter.py`).
- Automated tests are not yet included; rely on the smoke test `python workflows/complete_data_flow.py` as described in `AGENTS.md`.
- Visualization extras under `golden_grid/viz` have optional dependencies that require manual setup.

## Next Steps
1. Tag the repository `v1.0.0` and publish these notes with the release.
2. Run `python workflows/complete_data_flow.py` as a pre-release smoke test.
3. Prioritize follow-up milestones for storage/V2G modeling and expanded tariff adapters.
