# 🔍 Interactive Glossary for the DER Ontology Project

A shared vocabulary to support clear communication across utilities, regulators, DER providers, and researchers.

---

<details>
<summary><strong>Ontology-driven Modeling</strong></summary>

**Definition:**
An approach to modeling complex systems (like home energy systems) using a formal ontology – i.e., a structured representation of knowledge (entities, relationships, and rules).

**Significance:**
An ontology provides a shared vocabulary and data schema for the domain. Research goal is to include actions as part of this ontology.

</details>

---

<details>
<summary><strong>Rate-basing CapEx</strong></summary>

**Definition:**
A utility regulatory practice of treating capital expenditures (CapEx) as part of the utility’s rate base (the asset pool on which they earn an allowed return).

**Significance:**
When a cost is “rate-based,” the utility can recover it from customers over time plus earn profit (in the case of investor-owned utilities), unlike ordinary operational (opex) expenses.

</details>

---

<details>
<summary><strong>Synthetic Twins</strong></summary>

**Definition:**
A concept akin to digital twins, but emphasizing the use of synthetic data or simulations to stand in for real systems.

**Significance:**
Used to simulate behavior or conditions in the absence of real-time sensor data, enabling scalable energy modeling.

</details>

---

<details>
<summary><strong>ACC – Avoided Cost Calculator</strong></summary>

**Definition:**
The tool used to calculate NBT export rates.

**Significance:**
Central to assigning fair value to exported solar energy.

</details>

---

<details>
<summary><strong>NBT – Net Billing Tariff</strong></summary>

**Definition:**
The current compensation structure for residential solar generation in California (aka Solar Billing Plan).

**Significance:**
Determines how DER exports are credited on a homeowner's utility bill.

**See also:**

- Measurement Points → [Net Metering](load_definitions.md#net-metering), [Gross Metering](load_definitions.md#gross-metering)

</details>

---

<details>
<summary><strong>E3 – Energy + Environmental Economics</strong></summary>

**Definition:**
A consultancy that developed the ACC used in California.

**Significance:**
Plays a major role in shaping rate design and DER valuation.

</details>

---

<details>
<summary><strong>DER – Distributed Energy Resource</strong></summary>

**Definition:**
Resources like solar, batteries, fuel cells, flexible electric loads, etc.

**Significance:**
They decentralize energy generation and contribute to grid flexibility.

</details>

---

<details>
<summary><strong>LMP – Locational Marginal Price</strong></summary>

**Definition:**
The price of electricity at a specific location and time.

**Significance:**
Reflects real-time grid congestion and generation cost; important for valuing DER exports.

</details>

---

<details>
<summary><strong>RA – Resource Adequacy</strong></summary>

**Definition:**
A program ensuring enough generation capacity is available to meet peak demand.

**Significance:**
DERs can potentially help meet RA obligations.

</details>

---

<details>
<summary><strong>TRC – Total Resource Cost</strong></summary>

**Definition:**
A benchmark cost per kW of capacity avoided.

**Significance:**
Used to evaluate the cost-effectiveness of energy efficiency and DER programs.

</details>

---

<details>
<summary><strong>ELCC – Effective Load Carrying Capability</strong></summary>

**Definition:**
A measure of a generator’s contribution to grid reliability during peak load.

**Significance:**
Used to quantify the capacity value of renewables like solar and wind.

</details>

---

<details>
<summary><strong>SCC – Social Cost of Carbon</strong></summary>

**Definition:**
A monetary estimate of the economic damages from emitting one ton of CO₂.

**Significance:**
Used in policy and planning to justify carbon reduction investments.

</details>

---

<details>
<summary><strong>CAISO – California Independent System Operator</strong></summary>

**Definition:**
Entity that operates the state’s transmission grid and wholesale electricity markets.

**Significance:**
Manages energy imports, exports, and large-scale DER interactions.

</details>

---

<details>
<summary><strong>GHG – Greenhouse Gas</strong></summary>

**Definition:**
Gases like CO₂, methane, and nitrous oxide that contribute to climate change.

**Significance:**
Emissions reductions from DERs are measured in terms of GHG impact.

</details>

---

<details>
<summary><strong>TOU – Time-of-Use</strong></summary>

**Definition:**
Rates that vary by time of day.

**Significance:**
Incentivizes load shifting and impacts the value of DER exports.

**See also:**

- Measurement Points → [Net Metering](load_definitions.md#net-metering), [Gross Metering](load_definitions.md#gross-metering)

</details>

---

<details>
<summary><strong>8760</strong></summary>

**Definition:**
The number of hours in a year.

**Significance:**
Used to describe annual hourly datasets for load or generation.

</details>

---

<details>
<summary><strong>35040</strong></summary>

**Definition:**
The number of 15-minute intervals in a year.

**Significance:**
Represents high-resolution timeseries data common in DER analysis.

</details>

---

<details>
<summary><strong>CalFUSE – California Flexible Unified Signaling for Energy</strong></summary>

**Definition:**
A proposed rate design from the CPUC.

**Significance:**
Aims to improve demand response and integrate renewable energy.

</details>

---

<details>
<summary><strong>ResStock</strong></summary>

**Definition:**
A dataset and tool from NREL modeling energy use in ~550k U.S. homes.

**Significance:**
Provides detailed simulations of household energy consumption and savings.

</details>

---

<details>
<summary><strong>GAN – Generative Adversarial Network</strong></summary>

**Definition:**
A machine learning model used to generate realistic synthetic data.

**Significance:**
Used to simulate household energy behaviors or synthetic building profiles.

</details>

---

<details>
<summary><strong>HEMS – Home Energy Management System</strong></summary>

**Definition:**
A supervisory control platform (local or cloud-based) that coordinates multiple end-use devices to achieve home-level energy management objectives.

**Significance:**
While true HEMS are relatively rare in practice, some battery systems or smart panels (e.g., SPAN) provide HEMS-like functionality. In this ontology, "HEMS channel" historically referred to behind-the-meter telemetry data streams; we now prefer the term "Timeseries data channel" for clarity.

**Note:** Not to be confused with device telemetry alone—HEMS implies active control and coordination.

</details>

---

<details>
<summary><strong>DERMS – Distributed Energy Resource Management System</strong></summary>

**Definition:**
Platforms deployed by distribution system operators (utilities) to manage DERs for distribution system reliability and operational cost control objectives (e.g., power flow control, transformer loading management).

**Significance:**
DERMS is specifically a utility-operated platform. Distinct from VPPs which are used for economic dispatch. In this ontology, "DERMS channel" historically referred to control dispatch data; we now prefer "Control channel" for broader applicability.

**See also:** VPP, DR

</details>

---

<details>
<summary><strong>VPP – Virtual Power Plant</strong></summary>

**Definition:**
A platform that aggregates and dispatches distributed energy resources for economic objectives (energy trading, wholesale market participation) or bulk system power stability.

**Significance:**
VPPs enable distributed resources to participate in energy markets as if they were a single power plant. Sometimes called Distributed Power Plants (DPPs).

**See also:** DERMS, DR

</details>

---

<details>
<summary><strong>DR – Demand Response</strong></summary>

**Definition:**
Event-based programs that reduce or shift electricity consumption during peak periods or grid stress events, typically in response to price signals or direct utility signals.

**Significance:**
Overlaps with VPP capabilities but traditionally focuses only on load reduction rather than full bidirectional control of generation and storage.

</details>

---

<details>
<summary><strong>Interval Data</strong></summary>

**Definition:**
Regular timeseries energy data, typically at 15-minute or hourly intervals, recorded by utility meters or DER monitoring systems.

**Significance:**
The foundational data type for energy analysis. Sources include utility meters (via Green Button or UtilityAPI), DER telemetry APIs, or building simulation outputs. Not to be confused with tariff definitions, which are regulatory structures rather than measurement data.

**See also:** Green Button, 8760, 35040

</details>

---

<details>
<summary><strong>Green Button</strong></summary>

**Definition:**
A standardized XML format for utility customer energy usage data, developed to provide customers with secure access to their electricity consumption information.

**Significance:**
Enables data portability and third-party application development. One of several formats this ontology normalizes through adapters.

**See also:** Interval Data

</details>

---

<details>
<summary><strong>Rate Tariff</strong></summary>

**Definition:**
A legal document filed with utility regulators that defines all elements of a utility rate structure, including energy charges, demand charges, fixed fees, riders, baseline allowances, and applicable taxes.

**Significance:**
Tariffs are regulatory filings, distinct from interval data. Rate tariffs specify *how* to calculate bills; interval data provides the *consumption* to apply those rules to. This ontology uses TariffSchedule objects to represent rate structures.

**See also:** TOU, Demand Charge, Rider, NBC

</details>

---

<details>
<summary><strong>Demand Charge</strong></summary>

**Definition:**
A rate component based on the maximum power draw (kW) during a billing period, rather than total energy consumed (kWh).

**Significance:**
Common in commercial/industrial tariffs; increasingly appearing in residential rates. Can be coincident (system-wide peak), non-coincident (customer's peak), or TOU-based (peak within specific periods).

**See also:** Rate Tariff

</details>

---

<details>
<summary><strong>Rider</strong></summary>

**Definition:**
An additional charge or credit on a utility bill, layered on top of base rates. Examples include renewable energy riders, low-income discounts (CARE, FERA), or cost-recovery charges.

**Significance:**
Riders modify the effective rate and must be included in accurate bill calculations.

**See also:** CARE, FERA, NBC

</details>

---

<details>
<summary><strong>NBC – Non-Bypassable Charges</strong></summary>

**Definition:**
Utility charges that apply even to exported energy, typically for public purpose programs, nuclear decommissioning, or grid maintenance.

**Significance:**
Under NEM 3.0, NBC rates (~$0.02-0.03/kWh) are applied to solar exports, reducing the effective export credit.

**See also:** NEM 3.0

</details>

---

<details>
<summary><strong>NEM – Net Energy Metering</strong></summary>

**Definition:**
A billing mechanism that credits solar owners for excess generation exported to the grid, typically at or near retail rates.

**Significance:**
California has transitioned through multiple versions (NEM 1.0, 2.0, 3.0), each with different compensation structures. NEM 3.0 (effective April 2023) uses lower, time-varying export rates plus non-bypassable charges.

**See also:** NBT, VNEM

</details>

---

<details>
<summary><strong>NEM 3.0</strong></summary>

**Definition:**
California's current (as of 2023) net billing structure for residential solar. Replaces NEM 2.0 with time-varying export rates based on avoided cost calculations, plus non-bypassable charges.

**Significance:**
Dramatically reduces export compensation compared to prior NEM versions, incentivizing self-consumption and battery storage.

**See also:** NEM, ACC, NBC

</details>

---

<details>
<summary><strong>VNEM – Virtual Net Energy Metering</strong></summary>

**Definition:**
A variant of net metering that allows a single solar system to provide credits to multiple meters, such as multi-tenant properties or community solar arrangements.

**Significance:**
Enables shared solar for renters and multi-family buildings.

</details>

---

<details>
<summary><strong>CARE – California Alternate Rates for Energy</strong></summary>

**Definition:**
A California program providing 30-35% discounts on electricity bills for income-qualified households.

**Significance:**
A common rider that significantly affects bill calculations for eligible customers.

**See also:** FERA, Rider

</details>

---

<details>
<summary><strong>FERA – Family Electric Rate Assistance</strong></summary>

**Definition:**
A California program providing 18% electricity discounts for households earning slightly above CARE eligibility thresholds.

**Significance:**
Another income-based discount program that must be accounted for in tariff modeling.

**See also:** CARE, Rider

</details>

---

<details>
<summary><strong>Medical Baseline</strong></summary>

**Definition:**
Additional baseline allowance (at lower tier rates) for California households with qualifying medical equipment requiring electricity.

**Significance:**
Affects tier calculations in tiered rate structures, providing more low-cost energy for eligible customers.

</details>

---

<details>
<summary><strong>Baseline Allowance</strong></summary>

**Definition:**
In tiered rate structures, the quantity of electricity (kWh) allocated at the lowest tier rate, intended to cover basic needs. Varies by climate zone and season in California.

**Significance:**
Essential for calculating tiered rate charges; consumption above baseline is charged at progressively higher rates.

**See also:** Rate Tariff

</details>

---

<details>
<summary><strong>URPX – Utility Rate Database Project</strong></summary>

**Definition:**
An LF Energy project (building on OpenEI's Utility Rate Database) to standardize utility rate tariff data representation.

**Significance:**
A candidate external schema for tariff normalization rather than maintaining bespoke tariff models within each ontology implementation.

**See also:** Rate Tariff

</details>

---

<details>
<summary><strong>LCOE – Levelized Cost of Energy</strong></summary>

**Definition:**
The average cost per kWh of electricity generated over a system's lifetime, accounting for upfront capital, operating expenses, financing, and degradation.

**Significance:**
Used to compare the true cost of different generation technologies. Formula: NPV(total costs) / NPV(total generation).

**See also:** NPV

</details>

---

<details>
<summary><strong>NPV – Net Present Value</strong></summary>

**Definition:**
The present value of future cash flows, discounted to account for the time value of money.

**Significance:**
Core financial metric for evaluating DER investments. Accounts for discount rates, system degradation, and operational costs over project lifetime (typically 25 years for solar).

**See also:** LCOE

</details>

---

<details>
<summary><strong>Inverter</strong></summary>

**Definition:**
A device that converts DC electricity (from solar panels or batteries) to AC electricity compatible with the grid and household loads.

**Significance:**
Inverters introduce conversion losses (typically 2-4%) that must be modeled in energy calculations. Efficiency varies with load ratio and is captured via efficiency curves.

**See also:** CEC Efficiency, Coupling

</details>

---

<details>
<summary><strong>CEC Efficiency</strong></summary>

**Definition:**
California Energy Commission's weighted average efficiency metric for inverters, calculated across different load points (10%, 20%, 30%, 50%, 75%, 100% of rated capacity).

**Significance:**
Standard benchmark for comparing inverter performance. Typical values: 96-98%. Used in Golden Grid inverter models.

**See also:** Euro Efficiency, Inverter

</details>

---

<details>
<summary><strong>Euro Efficiency</strong></summary>

**Definition:**
European-standard weighted average inverter efficiency metric, similar to CEC but with different load point weightings.

**Significance:**
Alternative to CEC efficiency used in international markets. Both metrics capture how efficiency varies across the operating range.

**See also:** CEC Efficiency, Inverter

</details>

---

<details>
<summary><strong>Coupling (AC/DC)</strong></summary>

**Definition:**
Describes how a battery or other storage device connects to a solar system. AC-coupled batteries connect on the AC side (after the solar inverter); DC-coupled batteries connect on the DC side (before the inverter).

**Significance:**
Affects round-trip efficiency: DC-coupled systems avoid one AC/DC conversion but are less flexible. AC-coupled systems are more modular but incur additional conversion losses.

**See also:** Round-trip Efficiency

</details>

---

<details>
<summary><strong>Round-trip Efficiency</strong></summary>

**Definition:**
The percentage of energy recovered from storage compared to energy put into storage, accounting for all conversion and chemical losses.

**Significance:**
Typical lithium-ion battery round-trip efficiency: 85-95%. Must account for inverter losses in AC-coupled systems.

**See also:** Coupling, SoC

</details>

---

<details>
<summary><strong>SoC – State of Charge</strong></summary>

**Definition:**
The current energy level of a battery as a percentage of its usable capacity (0% = empty, 100% = full).

**Significance:**
Critical for modeling battery dispatch strategies and assessing available capacity for VPP participation or backup power.

</details>

---

<details>
<summary><strong>Self-consumption Ratio</strong></summary>

**Definition:**
The percentage of solar generation used on-site rather than exported to the grid. Formula: self_consumed / total_generation.

**Significance:**
Higher self-consumption maximizes bill savings under NEM 3.0 by avoiding lower export rates. Batteries increase self-consumption by storing midday solar for evening use.

**See also:** NEM 3.0

</details>

---

<details>
<summary><strong>Grid Export</strong></summary>

**Definition:**
Electricity generated on-site (e.g., by solar) that exceeds immediate consumption and flows to the grid.

**Significance:**
Compensated according to the customer's net metering or net billing tariff. Under NEM 3.0, export value is significantly lower than retail rates.

**See also:** NEM 3.0, Self-consumption Ratio

</details>

---

<details>
<summary><strong>Capacity Factor</strong></summary>

**Definition:**
The ratio of actual energy production to theoretical maximum production if the system operated at rated capacity 24/7. Expressed as a percentage.

**Significance:**
California residential solar typically achieves ~19% capacity factor due to nighttime hours, weather, and seasonal variations. Used to project annual generation from system size.

</details>

---

<details>
<summary><strong>kW vs kWh</strong></summary>

**Definition:**
kW (kilowatts) measures power—the instantaneous rate of energy flow. kWh (kilowatt-hours) measures energy—power sustained over time.

**Significance:**
Critical distinction: demand charges use kW (peak power), energy charges use kWh (total consumption). Example: A 5 kW system running for 2 hours produces 10 kWh.

**See also:** Demand Charge

</details>

---

<details>
<summary><strong>EVSE – Electric Vehicle Supply Equipment</strong></summary>

**Definition:**
The charging station or "charger" that delivers electricity to an electric vehicle.

**Significance:**
Represents a controllable load in home energy systems. Level 2 EVSEs (240V) typically draw 7-11 kW, making them significant for load shaping and demand charge management.

</details>

---

<details>
<summary><strong>HPWH – Heat Pump Water Heater</strong></summary>

**Definition:**
An electric water heater that uses heat pump technology to achieve 2-3x efficiency versus resistance electric water heaters.

**Significance:**
A key electrification technology. Can act as flexible thermal storage—preheating during off-peak hours or high solar production periods.

</details>

---

<details>
<summary><strong>PVWatts</strong></summary>

**Definition:**
NREL's online calculator for estimating solar PV system energy production based on location, system size, tilt, azimuth, and equipment specifications.

**Significance:**
Widely used for feasibility studies and financial modeling. Can generate synthetic hourly generation profiles (8760 data) for ontology modeling workflows.

**See also:** ResStock, EnergyPlus

</details>

---

<details>
<summary><strong>EnergyPlus</strong></summary>

**Definition:**
A whole-building energy simulation program from the U.S. Department of Energy, used to model heating, cooling, lighting, and other energy flows.

**Significance:**
Produces detailed building load profiles that can feed into the ontology's timeseries adapters for policy scenario analysis without requiring real telemetry data.

**See also:** PVWatts, ResStock

</details>

---

<details>
<summary><strong>Customer Class</strong></summary>

**Definition:**
Utility classification of customers based on usage patterns and service requirements. Common classes: residential, commercial, industrial, agricultural.

**Significance:**
Determines which rate tariffs apply. Different classes face different rate structures, demand charge thresholds, and program eligibility.

**See also:** Rate Tariff

</details>

---

<details>
<summary><strong>Site Load</strong></summary>

**Definition:**
Total consumption behind the meter, including all loads and losses.

**Significance:**
Represents the full energy demand served by onsite generation, storage, and the grid.

Canonical: See [Site Load](load_definitions.md#site-load)

</details>

---

<details>
<summary><strong>Home Load</strong></summary>

**Definition:**
The home's consumption as if the DER system wasn't there (excludes DER equipment losses/charging).

**Significance:**
Useful for sizing, electrification planning, and load shaping independent of DER overhead.

Canonical: See [Home Load](load_definitions.md#home-load)

</details>

---

<details>
<summary><strong>Generation (AC)</strong></summary>

**Definition:**
Usable AC energy output from DER (after inverter and other losses), net of any AC charging.

**Significance:**
Represents energy available to serve load or export to the grid.

Canonical: See [Generation](load_definitions.md#generation)

</details>
