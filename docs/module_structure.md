# Module Structure Guide

This guide summarizes the reorganized package layout for adapters, extensions, finance, and physics. Each section includes a diagram of the key modules and their relationships.

## Adapters Package

The adapters package now exposes a reusable base class, individual adapter modules, and a factory.

```mermaid
graph TD
  subgraph golden_grid/adapters
    Base["base.py<br/>AdapterBase"]
    Utility["utility_api.py<br/>UtilityAPIAdapter"]
    Green["green_button.py<br/>GreenButtonAdapter"]
    DER["der_api.py<br/>DERAPIAdapter"]
    Timeseries["timeseries.py<br/>TimeseriesAdapter"]
    Control["control.py<br/>ControlAdapter"]
    Factory["factory.py<br/>DataAdapterFactory"]
  end
  Base --> Utility
  Base --> Green
  Base --> DER
  Base --> Timeseries
  Base --> Control
  Factory --> Utility
  Factory --> Green
  Factory --> DER
  Factory --> Timeseries
  Factory --> Control
```

## Extensions Package

Extensions are split into discrete modules covering base definitions, registries, and concrete implementations.

```mermaid
graph TD
  subgraph golden_grid/extensions
    Base["base.py<br/>ExtensionBase/Type"]
    Registry["registry.py<br/>ExtensionRegistry"]
    Dynamic["dynamic.py<br/>DynamicExtensionCreator"]
    Composer["composer.py<br/>ExtensionComposer"]
    Communicator["communicator.py<br/>ExtensionCommunicator"]
    Discovery["discovery.py<br/>ExtensionDiscovery"]
    California["california.py<br/>CaliforniaExtension"]
    V2G["v2g.py<br/>V2GExtension"]
  end
  Base --> Registry
  Base --> Dynamic
  Base --> Composer
  Registry --> Communicator
  Registry --> Discovery
  California --> Registry
  V2G --> Registry
  Dynamic --> Composer
  Composer --> Communicator
```

## Finance Package

Financial utilities are now organized by concern: assumptions, type definitions, and different calculator families.

```mermaid
graph TD
  subgraph golden_grid/finance
    Assumptions["assumptions.py<br/>FinancialAssumptions"]
    Types["types.py<br/>Revenue/Cost"]
    Avoided["avoided_cost.py<br/>AvoidedCostCalculator"]
    ValueStreams["value_streams.py<br/>DERValueStreams"]
    Levelized["levelized_cost.py<br/>LevelizedCostCalculator"]
    NPV["npv.py<br/>NetPresentValueCalculator"]
    Init["__init__.py<br/>Re-export containers"]
  end
  Assumptions --> Levelized
  Assumptions --> Avoided
  Assumptions --> ValueStreams
  Assumptions --> NPV
  Types --> ValueStreams
  Types --> Avoided
  Init --> Assumptions
  Init --> Types
  Init --> Avoided
  Init --> ValueStreams
  Init --> Levelized
  Init --> NPV
```

## Physics Package

Physics logic covers inverters, converters, batteries, and energy flow calculators.

```mermaid
graph TD
  subgraph golden_grid/physics
    Types["types.py<br/>InverterType/EnergyFlow"]
    Inverter["inverter.py<br/>InverterModel"]
    Converter["converter.py<br/>ACDCConverter"]
    Battery["battery.py<br/>BatteryRoundTrip"]
    Flow["energy_flow.py<br/>EnergyFlowCalculator"]
    Init["__init__.py<br/>Public API"]
  end
  Types --> Inverter
  Inverter --> Converter
  Inverter --> Battery
  Converter --> Battery
  Converter --> Flow
  Battery --> Flow
  Init --> Types
  Init --> Inverter
  Init --> Converter
  Init --> Battery
  Init --> Flow
```

For import convenience, each package still re-exports the most common classes through its `__init__.py`, so existing `from golden_grid import …` statements continue to work.
