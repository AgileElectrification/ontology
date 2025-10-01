# Naming Conventions

- Stage prefixes
  - Raw*: source captures, provider payloads (may contain nulls, mixed units)
  - Clean*: normalized arrays with explicit units and `interval_seconds`, no nulls
  - Transform*: selections and derived arrays (e.g., site_load, generation after AC/DC)
  - Ontology*: user-facing, aggregated, stable objects for interop and apps

- Intervals
  - RawIntervals → CleanIntervals → TransformIntervals → OntologyIntervals

- Billing
  - RawBills → CleanBills → TransformBills → OntologyBills
  - OntologyBills contains OntologyBillPeriod (monthly) and OntologyAnnualBillSummary (annual)

- Home Container and Subtypes
  - OntologyHome, OntologyHomeIdentity, OntologyMeter
  - OntologyAsset base with OntologyPVAsset, OntologyBatteryAsset, OntologyEVSEAsset, OntologyHPWHAsset
  - OntologyTariffAgreement, OntologyProgramEnrollment, OntologyFinancials

- Control / Programs
  - RawControlEvent → CleanControlEvent → OntologyControlEvent; aggregated into OntologyControlSchedule
