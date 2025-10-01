"""
Complete Data Flow Example for Golden Grid Ontology for Home Modeling

This example demonstrates the full data transformation pipeline from
raw data sources through to final ontological representation.
Reference: [`docs/home_modeling.md`](/Users/fchen/Work/agile-electrification-ontology-private/docs/home_modeling.md)

"""

# Import all our modules
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

sys.path.append(str(Path(__file__).parent.parent))

from golden_grid import (
  CleanIntervals,
  CurrentType,
  DataSource,
  MeasurementType,
  OntologyIntervals,
  ServiceType,
  TransformIntervals,
)
from golden_grid.adapters import DataAdapterFactory
from golden_grid.finance import AvoidedCostCalculator, FinancialAssumptions, LevelizedCostCalculator
from golden_grid.home.time_utils import ensure_utc
from golden_grid.physics import ACDCConverter, InverterModel, InverterType
from golden_grid.policy import CustomerClass, RateType, TariffSchedule


def generate_sample_data():
  """Generate sample data for demonstration"""

  # Account information
  account_id = uuid4()

  # Generate hourly data for one day
  base_time = datetime(2024, 7, 15, 0, 0, 0)  # Summer day
  timestamps = [base_time + timedelta(hours=i) for i in range(24)]

  # Realistic residential consumption pattern (kW) - typical CA home
  baseline_consumption = [
    0.8,
    0.7,
    0.6,
    0.6,
    0.7,
    0.9,  # Night (0-5) - baseload only
    1.5,
    2.2,
    2.0,
    1.8,
    1.5,
    1.3,  # Morning (6-11) - getting ready
    1.8,
    2.2,
    2.5,
    2.8,
    3.5,
    4.2,  # Afternoon/Evening (12-17) - AC use
    4.5,
    4.0,
    3.2,
    2.5,
    1.8,
    1.2,  # Evening/Night (18-23) - cooking, TV
  ]

  # Realistic solar generation pattern (DC) for 7.6kW system in California
  # Peak around 1pm, following typical solar irradiance curve
  solar_dc = [
    0,
    0,
    0,
    0,
    0,
    0.2,  # Dawn (0-5)
    0.8,
    2.5,
    4.2,
    5.8,
    6.9,
    7.4,  # Morning ramp (6-11)
    7.8,
    8.0,
    7.9,
    7.5,
    6.8,
    5.5,  # Peak and afternoon (12-17)
    3.8,
    1.5,
    0.3,
    0,
    0,
    0,  # Evening decline (18-23)
  ]

  return {
    "account_id": account_id,
    "timestamps": timestamps,
    "baseline_consumption": baseline_consumption,
    "solar_dc_generation": solar_dc,
  }


def step1_create_raw_data(sample_data):
  """Step 1: Create raw data from various sources"""
  print("\n=== STEP 1: RAW DATA LAYER ===")

  # Simulate raw meter data (net metering)
  raw_intervals = []

  # Create raw interval from utility API
  utility_data = {
    "meters": [
      {
        "meter_id": "NEM-12345",
        "type": "net_meter",
        "intervals": [
          {
            "start": sample_data["timestamps"][0].isoformat(),
            "end": sample_data["timestamps"][-1].isoformat(),
            "values": sample_data["baseline_consumption"],  # This would be net in real scenario
            "interval_seconds": 3600,
          }
        ],
      }
    ]
  }

  # Use adapter to parse
  adapter = DataAdapterFactory.create_adapter(DataSource.UTILITY_API)
  raw_intervals = adapter.parse_intervals(utility_data, sample_data["account_id"])

  # Simulate DER API data for solar - single interval with all values
  der_data = {
    "resources": [
      {
        "id": "INV-7890",
        "type": "solar",
        "inverter_id": "SolarEdge-SE7600",
        "data": [
          {
            "timestamp": sample_data["timestamps"][0].isoformat(),
            "end_timestamp": sample_data["timestamps"][-1].isoformat(),
            "values": sample_data["solar_dc_generation"],
            "current_type": "dc",
            "duration_seconds": 3600,
            "units": "kW",
          }
        ],
      }
    ]
  }

  der_adapter = DataAdapterFactory.create_adapter(DataSource.DER_API)
  solar_intervals = der_adapter.parse_intervals(der_data, sample_data["account_id"])
  raw_intervals.extend(solar_intervals)

  print(f"Created {len(raw_intervals)} raw interval records")
  print(f"Sources: {set(r.source for r in raw_intervals)}")

  return raw_intervals


def step2_clean_data(raw_intervals):
  """Step 2: Clean and normalize the raw data"""
  print("\n=== STEP 2: CLEAN DATA LAYER ===")

  clean_intervals = []

  for raw in raw_intervals:
    # Extract year
    year = raw.start.year

    # Determine measurement type
    if raw.source == DataSource.DER_API:
      measurement_type = MeasurementType.GENERATION
      current_type = CurrentType.DC
    else:
      measurement_type = MeasurementType.NET
      current_type = CurrentType.AC

    # Clean values (interpolate nulls, etc.)
    cleaned_values = []
    null_count = 0

    # Determine interval duration and units
    interval_seconds = int(raw.source_metadata.get("interval_seconds", 3600))
    units = (raw.units or "kWh").lower()

    # Convert values to kWh and fill nulls
    for value in raw.values:
      if value is None:
        # Simple interpolation
        cleaned_values.append(0.0)
        null_count += 1
      else:
        v = float(value)
        if units == "kw":
          # Convert power to energy over the interval
          v = v * (interval_seconds / 3600.0)
        elif units == "wh":
          v = v / 1000.0
        # else assume already kWh or other energy unit
        cleaned_values.append(v)

    completeness = 1 - (null_count / len(raw.values))

    # Create clean record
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
      timestamps=[ensure_utc(raw.start) + timedelta(seconds=interval_seconds * i) for i in range(len(cleaned_values))],
      values=cleaned_values,
      units="kWh",
      interval_seconds=interval_seconds,
      completeness=completeness,
      interpolated_count=null_count,
      process_metadata={"cleaning_method": "linear_interpolation", "original_null_count": null_count},
    )

    clean_intervals.append(clean)

  print(f"Created {len(clean_intervals)} clean interval records")
  print(f"Average completeness: {sum(c.completeness for c in clean_intervals) / len(clean_intervals):.2%}")

  return clean_intervals


def step3_transform_data(clean_intervals, sample_data):
  """Step 3: Transform and calculate derived metrics"""
  print("\n=== STEP 3: TRANSFORM DATA LAYER ===")

  transform_intervals = []

  # Define inverter for AC/DC conversion
  inverter = InverterModel(
    inverter_type=InverterType.STRING,
    rated_power_kw=7.6,
    max_efficiency=0.98,
    euro_efficiency=0.97,
    cec_efficiency=0.97,
    tare_loss_watts=20,
  )

  # Process each clean interval
  for clean in clean_intervals:
    if clean.measurement_type == MeasurementType.GENERATION:
      # Convert DC to AC for solar
      # Clean values are energy (kWh). Convert via average power per interval.
      ac_values = []
      for dc_energy_kwh in clean.values:
        dc_kw = dc_energy_kwh * (3600.0 / clean.interval_seconds)
        ac_kw = max(0, ACDCConverter.dc_to_ac(dc_kw, inverter))
        ac_energy_kwh = ac_kw * (clean.interval_seconds / 3600.0)
        ac_values.append(ac_energy_kwh)

      transform = TransformIntervals(
        id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        clean_id=clean.id,
        account_id=clean.account_id,
        year=clean.year,
        service_type=ServiceType.ELECTRIC,  # Solar is electric generation
        values=ac_values,
        timestamps=clean.timestamps,
        units="kWh",
        current_type=CurrentType.AC,
        inverter_efficiency=inverter.cec_efficiency,
        selection_metadata={"reason": "solar_dc_to_ac_conversion", "inverter_model": "SolarEdge-SE7600"},
        generation=ac_values,
      )
    else:
      # Net meter data - calculate site/home loads
      net_values = clean.values
      # Find solar generation data that was already transformed
      solar_ac = None
      for t in transform_intervals:
        if t.generation is not None and len(t.generation) > 0:
          solar_ac = t.generation
          break
      if solar_ac is None:
        solar_ac = [0] * len(net_values)

      # Calculate loads
      site_loads = []
      home_loads = []

      for net, solar in zip(net_values, solar_ac):
        # Site load = net import + solar generation
        site_load = net + solar
        site_loads.append(site_load)

        # For this example, home load = site load (no battery)
        home_loads.append(site_load)

      transform = TransformIntervals(
        id=uuid4(),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        clean_id=clean.id,
        account_id=clean.account_id,
        year=clean.year,
        service_type=clean.service_type,
        values=net_values,
        timestamps=clean.timestamps,
        units="kWh",
        current_type=CurrentType.AC,
        inverter_efficiency=None,  # Not applicable for net meter data
        selection_metadata={"reason": "primary_net_meter_data"},
        site_load=site_loads,
        home_load=home_loads,
      )

    transform_intervals.append(transform)

  print(f"Created {len(transform_intervals)} transform records")

  # Show peak solar generation and debug info
  solar_transforms = [t for t in transform_intervals if t.generation is not None]
  if solar_transforms:
    solar_transform = solar_transforms[0]
    peak_solar = max(solar_transform.generation) if solar_transform.generation else 0
    total_solar = sum(solar_transform.generation) if solar_transform.generation else 0
    print(f"Peak solar AC output: {peak_solar:.2f} kW")
    print(f"Total solar generation: {total_solar:.2f} kWh")
    print(f"Solar values sample: {solar_transform.generation[:5] if solar_transform.generation else 'None'}")
  else:
    print("No solar generation data found")

  return transform_intervals


def step4_create_ontology(transform_intervals, sample_data):
  """Step 4: Create final ontological representation"""
  print("\n=== STEP 4: ONTOLOGY LAYER ===")

  # Aggregate transforms by type
  net_transform = None
  solar_transform = None

  for t in transform_intervals:
    if t.generation is not None and any(g > 0 for g in t.generation):
      solar_transform = t
    elif t.site_load is not None:
      net_transform = t

  # Calculate totals
  if not net_transform:
    raise ValueError("No net meter transform data found")

  total_consumption = sum(net_transform.site_load) if net_transform.site_load else 0
  total_generation = sum(solar_transform.generation) if solar_transform and solar_transform.generation else 0
  net_grid = sum(net_transform.values)

  # Calculate self-consumption
  self_consumed = min(total_consumption, total_generation)
  self_consumption_ratio = self_consumed / total_generation if total_generation > 0 else 0

  # Create hourly profile (8760 hours for full year, using our 24-hour sample)
  hourly_profile = net_transform.site_load * 365  # Simplified

  # Monthly totals (simplified)
  monthly_totals = {i: total_consumption / 12 for i in range(1, 13)}

  # Peak demand
  peak_demand = max(net_transform.site_load)
  peak_time = net_transform.timestamps[net_transform.site_load.index(peak_demand)]

  ontology = OntologyIntervals(
    id=uuid4(),
    created_at=datetime.now(timezone.utc),
    updated_at=datetime.now(timezone.utc),
    account_id=sample_data["account_id"],
    year=2024,
    transform_ids=[t.id for t in transform_intervals],
    total_consumption_kwh=total_consumption,
    total_generation_kwh=total_generation,
    net_grid_kwh=net_grid,
    total_cost=0,  # Would be calculated with tariff
    hourly_profile=hourly_profile[:8760],  # Limit to year
    monthly_totals=monthly_totals,
    peak_demand_kw=peak_demand,
    peak_demand_time=peak_time,
    self_consumption_ratio=self_consumption_ratio,
    grid_export_hours=sum(1 for v in net_transform.values if v < 0),
    data_completeness=0.98,
    data_sources=[DataSource.UTILITY_API, DataSource.DER_API],
    lineage_metadata={
      "pipeline_version": "1.0.0",
      "processing_date": datetime.now(timezone.utc).isoformat(),
      "transform_count": len(transform_intervals),
    },
  )

  print("\nOntology Summary:")
  print(f"  Total Consumption: {total_consumption:.1f} kWh")
  print(f"  Total Generation: {total_generation:.1f} kWh")
  print(f"  Net Grid: {net_grid:.1f} kWh")
  print(f"  Self Consumption: {self_consumption_ratio:.1%}")
  print(f"  Peak Demand: {peak_demand:.1f} kW at {peak_time.strftime('%H:%M')}")

  return ontology


def step5_apply_tariff(ontology, transform_intervals):
  """Step 5: Apply tariff calculations"""
  print("\n=== STEP 5: TARIFF APPLICATION ===")

  # Define a simple TOU tariff
  tariff = TariffSchedule(
    id=uuid4(),
    utility_name="PG&E",
    schedule_name="EV-A",
    effective_date=datetime(2024, 1, 1),
    customer_classes=[CustomerClass.RESIDENTIAL],
    rate_type=RateType.TOU,
    monthly_customer_charge=10.00,
    is_nem_eligible=True,
    export_rate_cents=0.08,  # NEM 3.0 export rate
    nbc_rate_cents=0.03,  # Non-bypassable charges
  )

  # Get hourly consumption for billing
  net_transform = next(t for t in transform_intervals if not t.generation)
  hourly_consumption = net_transform.values

  # PG&E EV-A TOU rates (summer weekday) - actual 2024 rates
  hourly_rates = []
  for ts in net_transform.timestamps:
    hour = ts.hour
    if 16 <= hour < 21:  # Peak 4-9pm
      rate = 0.58  # Actual PG&E peak rate
    elif 0 <= hour < 15:  # Off-peak midnight-3pm
      rate = 0.31  # Off-peak rate
    elif 21 <= hour < 24:  # Off-peak 9pm-midnight
      rate = 0.31
    else:  # Partial peak 3-4pm
      rate = 0.45
    hourly_rates.append(rate)

  # Calculate costs
  energy_cost = sum(max(0, cons) * rate for cons, rate in zip(hourly_consumption, hourly_rates))

  # Export compensation
  export_kwh = [-cons for cons in hourly_consumption if cons < 0]
  export_revenue = sum(export_kwh) * tariff.export_rate_cents / 100
  nbc_charges = sum(export_kwh) * tariff.nbc_rate_cents / 100

  total_bill = tariff.monthly_customer_charge + energy_cost - export_revenue + nbc_charges

  print("\nTariff Calculation:")
  print(f"  Energy Charges: ${energy_cost:.2f}")
  print(f"  Export Credit: ${export_revenue:.2f}")
  print(f"  NBC Charges: ${nbc_charges:.2f}")
  print(f"  Customer Charge: ${tariff.monthly_customer_charge:.2f}")
  print(f"  Total Bill: ${total_bill:.2f}")

  return total_bill


def step6_financial_analysis(ontology, sample_data):
  """Step 6: Financial metrics and avoided costs"""
  print("\n=== STEP 6: FINANCIAL ANALYSIS ===")

  # Calculate avoided costs
  baseline = sample_data["baseline_consumption"]
  actual = [b - s for b, s in zip(baseline, ontology.hourly_profile[:24])]

  # Simple flat rate for comparison
  flat_rate = 0.30  # $/kWh
  hourly_rates = [flat_rate] * 24

  avoided = AvoidedCostCalculator.calculate_avoided_energy_cost(
    baseline, actual, hourly_rates, sample_data["timestamps"]
  )

  print("\nAvoided Cost Analysis:")
  print(f"  Daily Avoided Cost: ${avoided['total_avoided_cost']:.2f}")
  print(f"  Annual Avoided Cost: ${avoided['total_avoided_cost'] * 365:.2f}")
  print(f"  Avoided kWh: {avoided['total_avoided_kwh']:.1f}")

  # LCOE calculation with realistic assumptions
  assumptions = FinancialAssumptions(
    discount_rate=0.07,  # Higher discount rate for residential
    system_degradation_rate=0.007,  # Match our degradation assumption
  )
  # More realistic total installed cost including soft costs
  # Hardware: $1.50/W, Installation: $0.50/W, Soft costs: $2.50/W = $4.50/W total
  system_cost = 34200  # $4.50/W for 7.6kW system (includes permitting, financing)

  # Calculate actual AC generation from the ontology
  daily_ac_generation = ontology.total_generation_kwh
  # California average capacity factor ~19%, so adjust generation
  capacity_factor_adjustment = 0.65  # Account for cloudy days, shading, soiling

  # Account for degradation: 0.7% per year (more realistic)
  annual_generation = []
  for year in range(25):
    degradation_factor = (1 - 0.007) ** year
    annual_kwh = daily_ac_generation * 365 * degradation_factor * capacity_factor_adjustment
    annual_generation.append(annual_kwh)

  # More realistic O&M costs: $21/kW/year = $160/year + inverter replacement
  annual_opex = [160] * 25
  annual_opex[10] = 3500  # Inverter replacement at year 10
  annual_opex[20] = 3500  # Second inverter replacement at year 20

  # Only calculate LCOE if there's actual generation
  if daily_ac_generation > 0:
    lcoe = LevelizedCostCalculator.calculate_lcoe(system_cost, annual_opex, annual_generation, assumptions)
  else:
    lcoe = 0

  print(f"\nLevelized Cost of Energy: ${lcoe:.3f}/kWh")

  return avoided, lcoe


def main():
  """Run complete data flow example"""
  print("=== GOLDEN GRID ONTOLOGY - COMPLETE DATA FLOW EXAMPLE ===")

  try:
    # Generate sample data
    sample_data = generate_sample_data()

    # Execute pipeline steps
    raw_intervals = step1_create_raw_data(sample_data)
    if not raw_intervals:
      raise ValueError("Failed to create raw intervals")

    clean_intervals = step2_clean_data(raw_intervals)
    if not clean_intervals:
      raise ValueError("Failed to clean data")

    transform_intervals = step3_transform_data(clean_intervals, sample_data)
    if not transform_intervals:
      raise ValueError("Failed to transform data")

    ontology = step4_create_ontology(transform_intervals, sample_data)
    if not ontology:
      raise ValueError("Failed to create ontology")

    bill = step5_apply_tariff(ontology, transform_intervals)
    avoided, lcoe = step6_financial_analysis(ontology, sample_data)
  except Exception as e:
    print(f"\n!!! ERROR: {str(e)} !!!")
    import traceback

    traceback.print_exc()
    return

  print("\n=== PIPELINE COMPLETE ===")
  print("\nData Lineage:")
  print(f"  Raw Records: {len(raw_intervals)}")
  print(f"  Clean Records: {len(clean_intervals)}")
  print(f"  Transform Records: {len(transform_intervals)}")
  print("  Final Ontology: 1 aggregated record")

  print("\nKey Metrics:")
  print(f"  Solar Self-Consumption: {ontology.self_consumption_ratio:.1%}")
  print(f"  Monthly Bill with Solar: ${bill:.2f}")
  print(f"  Annual Savings: ${avoided['total_avoided_cost'] * 365:.2f}")
  print(f"  LCOE: ${lcoe:.3f}/kWh")


if __name__ == "__main__":
  main()
