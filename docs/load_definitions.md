# Golden Grid Load Definitions

This document provides clear definitions for the different types of electrical loads and generation measurements used in the Golden Grid ontology, based on Carl Lenox's definitions from the 2025-07-03 meeting.

## Core Definitions

### Site Load

**Definition**: Total consumption behind the meter, including all loads and losses.

**Calculation**:

```md
Site Load = Solar Generation + Battery Discharge + Net Grid Import
```

**What it includes**:

- All household consumption
- DER equipment consumption (inverter tare losses)
- Battery charging loads
- Any other behind-the-meter consumption

**Use case**: Understanding total energy needs of the site, regardless of source.

See also: [DER](glossary.md#der--distributed-energy-resource), [TOU – Time-of-Use](glossary.md#tou--time-of-use)

### Home Load

**Definition**: The home's consumption as if the DER system wasn't there. Excludes any load added by the DER equipment itself.

**Calculation**:

```md
Home Load = Site Load - Battery Charging - Inverter Losses
```

**What it includes**:

- Actual household appliance consumption
- HVAC, lighting, plug loads
- EV charging (if behind the meter)

**What it excludes**:

- AC coupled battery round-trip efficiency losses
- Inverter tare losses
- Any DER operational consumption

**Use case**: Understanding the "true" home energy needs for sizing and planning.

See also: [DER](glossary.md#der--distributed-energy-resource)

### Generation

**Definition**: The AC energy output of the DER system, net of any AC energy input to the system and losses.

**Calculation**:

```
Generation = Solar AC Output + Battery AC Discharge Output
```

**Key points**:

- Measured at AC side (after inverter losses)
- Net of any grid charging (uncommon in CA, common in TX)
- Represents energy available for use

**Use case**: Understanding actual usable energy production from DER assets.

See also: [DER](glossary.md#der--distributed-energy-resource)

## Flow Relationships

```mermaid
graph LR
    Solar[Solar DC] -->|Inverter η| SolarAC[Solar AC]
    Battery[Battery Storage] -->|Discharge η| BatteryAC[Battery AC Out]
    Grid[Grid Import] --> Site[Site Load]
    SolarAC --> Site
    BatteryAC --> Site

    Site --> Home[Home Load]
    Site --> BatteryCharge[Battery Charging]
    Site --> Losses[Equipment Losses]
```

## Measurement Points

### Net Metering

- **Net**: Grid import minus grid export
- **Import**: Energy flowing from grid to home
- **Export**: Energy flowing from home to grid

### Gross Metering

- Separate measurement of total generation
- Separate measurement of total consumption
- Used in some feed-in tariff arrangements

## Example Calculations

**Scenario**: Midday with solar production

- Solar Generation (AC): 5 kW
- Home consumption: 2 kW
- Battery charging: 2 kW
- Grid export: 1 kW

Results:

- Site Load: 4 kW (2 kW home + 2 kW battery)
- Home Load: 2 kW
- Generation: 5 kW
- Self-consumption: 4 kW (80%)

## Implementation Notes

1. **Time Resolution**: All measurements should use consistent time intervals (15-min, hourly)
2. **Units**: kW for power, kWh for energy over time periods
3. **Losses**: Always account for conversion losses at each transformation
4. **Direction**: Use consistent sign conventions (positive = consumption/import)

See also: [NBT – Net Billing Tariff](glossary.md#nbt--net-billing-tariff), [TOU – Time-of-Use](glossary.md#tou--time-of-use)
