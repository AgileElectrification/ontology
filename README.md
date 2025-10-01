<!-- markdownlint-disable MD003 -->
🌉 🔌 Golden Grid
---

We're building a Golden Grid (Ground-truth Ontology Logging Dynamic Events, Nurturing Grid-wise Response, Improvement, and Decisions). A common language to model the physics, finances, and policies of home electrification.

<div align="center">
  <img src="https://img.shields.io/badge/Focus-DER%20Ontology-blue" alt="Focus: DER Ontology" />
  <img src="https://img.shields.io/badge/License-MIT-orange" alt="License: MIT" />
  <img src="https://img.shields.io/badge/Boundary-Behind%20the%20Meter-blue" alt="Boundary: Behind the Meter" />
  <br><br>
  <p><strong>Building the semantic foundation for a cooperative, electrified future.</strong></p>
  <p><a href="https://agile-electrification.org">🔗 agileelectrification.org</a></p>
  <p>🤝 <a href="GOVERNANCE.md">Governance</a> · 👩‍💻 <a href="DEVELOPMENT.md">Development</a> · 📚 <a href="docs/README.md">Documentation</a> · 📖 <a href="docs/glossary.md">Glossary</a></p>
</div>

<details>
<summary>Table of contents</summary>

- [The Challenge: A Missing Translation Layer](#the-challenge-a-missing-translation-layer)
- [Why This Exists](#why-this-exists)
- [Our Philosophy: An Ontology for Communication](#our-philosophy-an-ontology-for-communication)
- [Ontology Layers: Semantic · Dynamic · Kinetic](#ontology-layers-semantic--dynamic--kinetic)
- [🎯 Project Goals](#-project-goals)
- [🏛️ Governance](#️-governance)
- [🤝 Key Partners \& Influences](#-key-partners--influences)
- [Methodology](#methodology)
  - [Initial Focus](#initial-focus)
  - [Home Modeling](#home-modeling)
  - [💡 Application Scenario: California Residential Solar](#-application-scenario-california-residential-solar)
  - [Development](#development)
- [2026](#2026)
  - [Policy (Ostrom‑bot)](#policy-ostrombot)
  - [Grid Simulation (DERConnect) — Digital/Simulated Twin Homes](#grid-simulation-derconnect--digitalsimulated-twin-homes)

</details>

---

# The Challenge: A Missing Translation Layer

The transition to a decentralized, electrified grid is stalled by a simple, profound problem: we don't speak the same language. Utilities, DER providers, regulators, and homeowners all use different terms for the same concepts. This isn't just semantics; it's a structural barrier to progress.

- **Data Chaos**: We rely on a messy patchwork of data sources—for example, utilities' APIs (JSON), Green Button (XML), and proprietary DER APIs—each with its own format and quirks. Without a robust cleaning and transformation pipeline, this data is nearly unusable.
- **Opaque Policy**: The rules governing the grid are buried in thousands of dockets and regulatory filings. Understanding the real-world impact of an incentive structure or tariff change is a herculean task, making it impossible to design policies that effectively encourage cooperation over grid defection.
- **Definitional Mismatches**: In our world, it means we can't accurately model or value grid contributions when concepts like `site load` and `gross load` are used inconsistently or have inconsistent units to perform calculations.
- **Fragmented Workflows**: utilities, DER vendors, and regulators publish incompatible schemas and tariff language, preventing shared analysis and workflows with the same data.

This project builds the Rosetta Stone for home electrification. It's an open-source ontology designed not as a rigid, top-down standard, but as a living, evolving language for clear communication.

# Why This Exists

We are not trying to publish yet another comprehensive standard. Our aim is to be maximally useful to a small set of influential practitioners who need a shared mental model that travels between datasets and policies.

What we accomplish in this initial open source contribution: Build a thin, working ontology. We share examples of how users of this ontology can map their own data (nouns), transforms (actions), and workflows (workflows) with this ontology.

- Composition: we normalise share an open source ontology so collaborators can compare households, policies, and assets without rebuilding pipelines while keeping the data provenance intact. (No need to model the world to use this codebase. For example, you can use just the workflows or adapters in your own data pipelines.)
- Extendable: we share open APIs and formats to enable DER vendors, utilities, and regulators can use data and workflows with the ontology. Contribute back through transparent governance. (No software lock-in. For example, you can extend or simply use adapters.)

# Our Philosophy: An Ontology for Communication

Inspired by a key insight from our project kickoff, this ontology is founded on a simple principle: its primary goal is **effective communication**.

Many standards fail because they are rigid and exclusionary. Our approach is different:

1. **A Language, Not a Law**: The ontology is a vocabulary and a grammar for describing the relationships between energy assets, financial instruments, and regulatory rules. It is designed to be expressive and precise.
2. **Open, Adaptable Governance**: The ontology is not static. It is designed to evolve through open contribution. When a new technology, metric, or policy emerges, our governance model provides a clear mechanism to extend the language, ensuring it remains relevant and useful. We will accept pull requests to adapt the specification.
3. **Bias Through Transparency**: Any ontology has values embedded within it. By making the governance process transparent and community-driven, we commit to the value of effective communication, allowing us to identify and integrate new concepts or resolve conflicts, rather than letting bias creep in through obscurity.

Guardrails:

- Influence over completeness: optimize for startup interop and policy analysis, not a world model.
- Behind‑the‑meter first: grid‑side adapters (e.g., Brick/CIM) come later, by collaboration.
- Show, don’t tell: every concept is paired with a runnable example.

Quick path for newcomers:

- Skim workflows: [workflows/complete_data_flow.py](workflows/complete_data_flow.py) (home) and the [workflows/README.md](workflows/README.md) (extensibility).
- Map your data: implement an adapter in [golden_grid/adapters](golden_grid/adapters) and flow it through the four layers.
- Apply tariffs/finance: use [golden_grid/policy](golden_grid/policy) and [golden_grid/finance](golden_grid/finance) containers to compute bill impact, avoided cost, and LCOE.
- Review package diagrams: [docs/module_structure.md](docs/module_structure.md) for adapters, extensions, finance, and physics.

# Ontology Layers: Semantic · Dynamic · Kinetic

- Semantic (nouns): Pydantic types and enums that describe “what is”.
  - Where: [golden_grid/home](golden_grid/home), [golden_grid/policy](golden_grid/policy), [golden_grid/finance](golden_grid/finance).
  - Examples: `CleanIntervals`, `TransformIntervals`, `OntologyIntervals`, `TariffSchedule`, `FinancialAssumptions`.
- Dynamic (actions): the transformations and calculators that operate on nouns.
  - Where: interval transforms in [golden_grid/home/intervals](golden_grid/home/intervals), physics in [golden_grid/physics](golden_grid/physics), tariff/finance calculators in [golden_grid/policy](golden_grid/policy) and [golden_grid/finance](golden_grid/finance).
  - Examples: AC↔DC conversion (`ACDCConverter`), inverter efficiency (`InverterModel`), tariff application and avoided‑cost/LCOE calculators.
- Kinetic (workflows): implementation paths that combine semantic + dynamic parts to solve a task.
  - Where: [workflows](workflows) and light visualization utilities in [golden_grid/viz](golden_grid/viz).
  - Workflows: [workflows/complete_data_flow.py](workflows/complete_data_flow.py), [workflows/extensions_basics.py](workflows/extensions_basics.py), [workflows/extensions_dynamic.py](workflows/extensions_dynamic.py).

This separation keeps the language stable (semantic), the operations explicit (dynamic), and the use cases legible and repeatable (kinetic).

![Golden Grid data flow](data_flow.png)

Details: see [docs/home_modeling.md](docs/home_modeling.md). To regenerate this diagram, run `python golden_grid/viz/ontology_visualization.py` (script: [golden_grid/viz/ontology_visualization.py](golden_grid/viz/ontology_visualization.py); Graphviz required).

# 🎯 Project Goals

Our first release will develop and share a foundational DER ontology that enables workflows of analysis and simulation for a home.

1. **Model the Home**: Rigorously define the core entities of home energy systems.
    - **Key Primitives**: `site_load`, `home_load`, `generation`, accounting for `AC` vs. `DC` characteristics and inverter losses.
    - **Data Pipeline**: Implement a clear, four-layer data transformation process from raw sources to analysis-ready intervals.
    - Remap any home timeseries (utility API, Green Button, DER API) into the four‑layer pipeline.
    - Produce comparable outputs from inputs: `site_load`, `home_load`, `generation`, peak metrics, and financial results (bill impact, avoided cost, LCOE).
    - Swap data adapters without touching downstream analytics.
    - Start here: [workflows/complete_data_flow.py](workflows/complete_data_flow.py) and [docs/load_definitions.md](docs/load_definitions.md).
2. **Model the Policies**: Integrate the regulatory and financial landscape (see [2026](#2026))
    - **Tariff Structures**: Leverage and refine existing tariff ontologies (e.g., from Arcadia) to model complex rate plans, including TOU, demand charges, and programs like CARE/FERA.
    - **Regulatory Simulation**: Partner with policy experts to use institutional analysis frameworks to translate regulatory text from dockets (via Halcyon) into code, simulating their effects on actor behavior.
3. **Enable Actionable Insights**: Use the ontology to answer critical through workflows.
    - **Financial Impact**: What is the true value of DERs to a homeowner and to the grid under different policy scenarios?

# 🏛️ Governance

This project is stewarded by a dedicated working group and is open to community contributions. Our governance process prioritizes clarity, transparency, and the core goal of effective communication. All changes to the ontology specification will be managed via pull requests

# 🤝 Key Partners & Influences

- **Policy & Regulation**: Cameron Brooks, Lynn Kiesling, Eugene Granovsky, Marco Janssen, Mady Tyson, TechReg Group
- **Data & APIs**: Halcyon (for indexed dockets), UtilityAPI, DERApi, GreenButtonXML, Arcadia (for tariff ontology reference).
- **Practitioners**: Balto Energy, Sunrun, Northern Pacific Power.

# Methodology

## Initial Focus

This working group bootstraps our ontology by focusing on the foundational home modeling through intervals, bills, physics and financial policies of residential electrification.

| Focus Area | Core Concept | Description | Status |
| :--- | :--- | :--- | :--- |
| **Core Physics** | `Load` & `Generation` Primitives | Define `site_load`, `home_load`, `generation_ac/dc` | ✅ 1.0 |
| | Inverter Efficiency | Model losses from DC to AC conversion | ✅ 1.0 |
| **Tariff & Policy** | Net Metering (NEM) | Calculate export credits for NEM 1.0/2.0/3.0 | ✅ 1.0 |
| | Time-of-Use (TOU) Rates | Apply tiered pricing for on/off-peak periods | ✅ 1.0 |
| | Baseline & NBCs | Incorporate baseline credits & non-bypassable charges | ✅ 1.0 |
| **Future Assets** | 🔋 Battery Storage | Round-trip efficiency, state of charge, cycling | 🚧 Planned |
| | 🚗 EV Charging | Load scheduling, V2H/V2G potential | 🚧 Planned |
| | 🏠 Heat Pumps & 💧 Water Heaters | Thermal modeling, load shifting | 🚧 Planned |

## Home Modeling

The intervals pipeline is the home model for bills and intervals. It standardizes home data from multiple sources, computes physical flows (`site_load`, `home_load`, `generation`), then applies tariffs and finance calculators to produce bill impact, avoided cost, and LCOE. See:

Details: [Home Modeling](./docs/home_modeling.md) — mermaid diagram, four‑layer details, end‑to‑end example output.

## 💡 Application Scenario: California Residential Solar

For a typical 2,000 sq ft home in California, the ontology enables a common methodology to understand the intersection of actionable knowledge from energy consumption, tariffs, and policy.

Details: [Workflow](workflows/complete_data_flow.py) - run through the example calculations below. [Home Modeling](./docs/home_modeling.md) — mermaid diagram, four‑layer details, end‑to‑end example output.

<details>
<summary>📔 Example calculation (click to expand)</summary>

| Metric | Without Solar | With Solar | Savings |
|--------|--------------|------------|---------|
| Daily Consumption | 48.8 kWh | 48.8 kWh | - |
| Daily Generation | 0 kWh | 72.9 kWh | +72.9 kWh |
| Daily Grid Import | 48.8 kWh | 24.1 kWh | -49% |
| Monthly Bill | $450 | $31 | -93% |
| Annual Cost | $5,400 | $372 | $5,028 |
| 25-Year NPV | $135,000 | $45,400 | $89,600 |

| Parameter | Value | Notes |
|-----------|-------|-------|
| System Size | 7.6 kW DC | ~20 panels @ 380W each |
| Install Cost | $34,200 | $4.50/W all-in cost |
| Net Cost | $23,940 | After purchase|
| Payback Period | 4.8 years | Simple payback |
| IRR | 18.2% | 25-year return |

</details>

The numbers above are useful, but they only tell part of the story. They show what *is*. The true power of the Golden Grid ontology is showing what *could be*.

## Development

For quick start, curated API imports, dev commands, and conventions, see [DEVELOPMENT.md](DEVELOPMENT.md).

Imagine a California homeowner who has already installed solar. They see the savings but now face a new wave of complex questions about future assets:

- *Should I buy a battery? Will it save me money against my utility's new TOU rates?*
- *Is my utility's "demand response" program a good deal or a gimmick?*
- *When is the best time to charge my EV to minimize my bill?*

Answering these requires more than a spreadsheet. It requires a simulation engine that speaks the languages of physics and finance fluently. This is what our ontology provides.

1. **Connecting Physics to Policy**: We can take a `Tariff` object, with its complex TOU windows, and apply it to the `Core Physics` of a `Battery Storage` asset, modeling its `round_trip_efficiency` and `cycling` behavior.
2. **Simulating Future Scenarios**: We can now ask precise questions. What happens if we program the battery to charge during cheap, off-peak solar hours and discharge during expensive evening peaks? The ontology allows us to simulate the exact impact on the monthly bill, down to the cent.
3. **Navigating Policy Volatility**: For policymakers operating in an era of rapidly shifting tax law and regulatory uncertainty, the ontology becomes a critical stress-testing framework. Consider the ITC (Investment Tax Credit) changes in 2025, or California's evolving NEM 3.0 implementation—our models can instantly recalculate financial assumptions as these policies change. Instead of static rebate programs that become obsolete overnight, regulators can design adaptive incentive structures that automatically adjust based on real-time `avoided_cost` calculations and current tax treatment, ensuring programs remain financially viable for homeowners while maximizing grid benefits even as the regulatory landscape shifts beneath them.

The ontology transforms abstract assets and arcane policies into a concrete financial forecast for the homeowner and a powerful design tool for the regulator. It reveals the path from a simple solar installation to a fully optimized, grid-interactive home.

# 2026

Reference: [`docs/README.md`](docs/README.md) (policy/finance containers). Collaboration notes from early September 2025 meetings with TechReg/Halcyon/DERConnect inform this path.

## Policy (Ostrom‑bot)

Technology and Regulation (TechReg) is an international journal of law, technology and society, with an interdisciplinary identity. TechReg provides an online platform for disseminating original research on the legal and regulatory challenges posed by existing and emerging technologies (and their applications) including, but by no means limited to, the Internet and digital technology, artificial intelligence and machine learning, robotics, neurotechnology, nanotechnology, biotechnology, energy and climate change technology, and health and food technology. We conceive of regulation broadly to encompass ways of dealing with, ordering and understanding technologies and their consequences, such as through legal regulation, competition, social norms and standards, and technology design (or in Lessig’s terms: law, market, norms and architecture).

- Use institutional analysis patterns (position/choice/boundary/information/aggregation/scope/payoff rules) with Halcyon to structure policy text.
- Connect rules to ontology nouns so tariffs/programs can be compared, stress‑tested, and simulated.
- Early workflow: search/index dockets externally, extract rule candidates, and serialize to the policy containers for analysis.

## Grid Simulation (DERConnect) — Digital/Simulated Twin Homes

DERConnect at UC San Diego is a programmable grid testbed with real‑time simulators, hardware‑in‑the‑loop, and thousands of controllable devices. We’ll use it to validate how “home twins” (digital or simulated) behave under real grid conditions and control strategies.

- What DERConnect brings
  - Real‑time simulation and emulation with hardware‑in‑the‑loop (RTDS/Typhoon‑class) and an amplifier for coupling simulations to real power systems.
  - VPP/DERMS tools (e.g., FLISR, load flexibility, hosting capacity) and a large campus microgrid for scenario testing.
  - Collaboration pathways for industry/academic partners.

- How Golden Grid plugs in
  - Export home twins: from `OntologyIntervals` produce asset‑level profiles (`site_load`, `home_load`, `pv_ac`, optional `battery_power`) plus metadata at 1–15‑minute cadence.
  - Create digital twins through scenarios: JSON describing N homes, sampling rate, units, sign conventions, and optional controllable assets (battery, HPWH, EVSE).
  - Control loop: accept dispatch/control signals (e.g., charge/discharge setpoints) and re‑run finance/tariff to measure outcomes.

- Minimal MVP (phased)
  - Phase 0 — Data export only: add a small utility to dump `OntologyIntervals` → `{manifest.json, home_profiles.parquet}`; validate in offline studies.
  - Phase 1 — Controller‑in‑the‑loop: replay profiles while applying DERConnect control signals; generate bill impact/avoided‑cost deltas.
  - Phase 2 — VPP at scale: 10–100 simulated homes with policy toggles (TOU variants, export credit, event days) and report portfolio KPIs.

- Deliverables:
  - `derconnect_scenario_export()` helper (planned) to write the manifest + timeseries from example outputs.
  - Example notebook/script (planned) extending [workflows/complete_data_flow.py](workflows/complete_data_flow.py) to produce a DERConnect scenario bundle.

- Interop notes
  - Grid‑side schemas (Brick/CIM) can be mapped at the scenario boundary as needed; home ontology remains the BTM lingua franca.
  - Sign/units are explicit: energy in kWh for intervals; power in kW for control; UTC timestamps.

Pointers

- Learn more about DERConnect: derconnect.ucsd.edu
- Start from [workflows/complete_data_flow.py](workflows/complete_data_flow.py); we’ll generalize its outputs into a scenario export.
