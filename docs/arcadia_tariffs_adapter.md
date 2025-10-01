# Arcadia Tariffs Adapter

This adapter parses Arcadia’s Tariffs API responses into RawArcadiaTariff objects and can convert them to our Ontology TariffSchedule.

What we parse (Arcadia Tariff object)

- Identification: `tariffId`, `masterTariffId`, `tariffCode`, `tariffName`, `lseId`, `territoryId`
- Status/dates: `effectiveDate`, `endDate`, `active`
- Flags: `hasTimeOfUseRates`, `hasTieredRates`, `isVariableRate`, `isNetMeteringEligible`
- Properties: key/value pairs (captured as RawArcadiaTariffProperty)
- Rates: `tariffRates` with charge type/class/period, transaction type, TOU/season refs, and `tariffRateBands`

Mapping to Raw* models

- RawArcadiaTariff stores the full `tariff` payload under `raw_data` and extracts top-level fields.
- RawArcadiaTariffRate/Band map Arcadia `tariffRates`/`tariffRateBands` 1:1.

Conversion to Ontology TariffSchedule (best-effort)

- `rate_type` deduced: TOU if `hasTimeOfUseRates`, else TIERED if `hasTieredRates`, else FLAT.
- `monthly_customer_charge` derived by summing FIXED_PRICE/MONTHLY bands.
- TOU windows are not expanded by default because Arcadia exposes Time Of Use intervals via a separate endpoint; we can enrich with those later.
- Export credit and NBC mapping are API/utility-specific; leave unset unless explicit rates appear in `tariffRates`.

Code

- Adapter: `golden_grid/policy/arcadia_tariff_adapter.py`
- Raw models: `golden_grid/policy/raw_tariffs.py`

Usage example

```py
from golden_grid.policy import ArcadiaTariffAdapter

adapter = ArcadiaTariffAdapter()
raw = adapter.parse_tariff(arcadia_tariff_json)
schedule = adapter.to_tariff_schedule(raw)
```

Notes

- `RawArcadiaTariff.source` is set to `DataSource.ARCADIA`.
- Keep `Raw*`/`Clean*`/`Transform*`/`Ontology*` naming consistent when adding future cleaning or transform stages for tariffs.
