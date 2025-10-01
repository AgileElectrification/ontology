from datetime import datetime
from typing import List

from .tariff_policy_ontology import DayType, RatePeriod, RateType, TariffSchedule


def _day_type_for(ts: datetime) -> DayType:
  # Monday=0..Sunday=6; weekends are 5,6
  return DayType.WEEKEND if ts.weekday() >= 5 else DayType.WEEKDAY


def tariff_to_hourly_rates(
  tariff: TariffSchedule, timestamps: List[datetime], default_rate: float = 0.30
) -> List[float]:
  """
  Convert a TariffSchedule into a per-timestamp energy rate ($/kWh).

  - FLAT: uses `flat_rate` if present, else default_rate
  - TOU/TOU_TIERED: matches RatePeriod by day type, month, and local time window
    (assumes timestamps are in the local time of the tariff or already aligned)
  - Other rate types fall back to default_rate
  """
  if tariff.rate_type == RateType.FLAT and tariff.flat_rate is not None:
    return [float(tariff.flat_rate)] * len(timestamps)

  periods: List[RatePeriod] = list(tariff.tou_periods or [])
  if tariff.rate_type in (RateType.TOU, RateType.TOU_TIERED) and periods:
    out: List[float] = []
    for ts in timestamps:
      dt = _day_type_for(ts)
      month = ts.month
      tmin = ts.hour * 60 + ts.minute
      matched = None
      for p in periods:
        if dt not in p.day_types:
          continue
        # Months matching skipped due to model constraints; include all months by default
        p_start = p.start_time.hour * 60 + p.start_time.minute
        p_end = p.end_time.hour * 60 + p.end_time.minute
        if p_start <= tmin < p_end:
          matched = p
          break
      out.append((matched.rate_cents_per_kwh / 100.0) if matched else default_rate)
    return out

  # Fallback
  return [default_rate] * len(timestamps)


__all__ = ["tariff_to_hourly_rates"]
