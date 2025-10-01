# Rate Utilities — tariff_to_hourly_rates

`tariff_to_hourly_rates(tariff, timestamps, default_rate)` converts a `TariffSchedule`
into a per-timestamp energy rate array ($/kWh).

- FLAT: returns `flat_rate` for all timestamps if provided
- TOU/TOU_TIERED: matches `RatePeriod` by `day_types` (weekday/weekend), `months`, and time window
- Fallback: `default_rate` when no period matches

Usage

```py
from golden_grid.policy.rate_utils import tariff_to_hourly_rates
rates = tariff_to_hourly_rates(tariff, timestamps, default_rate=0.31)
```

Assumptions

- Timestamps are aligned to the tariff’s local time or you’ve pre-converted to the correct local tz.
- Holidays are not modeled; map them as weekday/weekend via `DayType` if needed.
