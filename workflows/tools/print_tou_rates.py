"""
Small helper to print hourly TOU rates for a given TariffSchedule.

Usage: python workflows/tools/print_tou_rates.py
"""

from datetime import datetime, timedelta
from uuid import uuid4

from golden_grid.policy import TariffSchedule, RateType, RatePeriod, DayType
from golden_grid.policy.rate_utils import tariff_to_hourly_rates


def main():
  start = datetime(2024, 7, 15)
  timestamps = [start + timedelta(hours=i) for i in range(24)]
  tariff = TariffSchedule(
    id=uuid4(),
    utility_name="PG&E",
    schedule_name="EV-A",
    effective_date=datetime(2024, 1, 1),
    customer_classes=[],
    rate_type=RateType.TOU,
    monthly_customer_charge=10.0,
    tou_periods=[
      RatePeriod(name="peak", start_time=datetime(2000,1,1,16,0).time(), end_time=datetime(2000,1,1,21,0).time(), rate_cents_per_kwh=58.0, day_types=[DayType.WEEKDAY, DayType.WEEKEND]),
      RatePeriod(name="off", start_time=datetime(2000,1,1,0,0).time(), end_time=datetime(2000,1,1,16,0).time(), rate_cents_per_kwh=31.0, day_types=[DayType.WEEKDAY, DayType.WEEKEND]),
      RatePeriod(name="off2", start_time=datetime(2000,1,1,21,0).time(), end_time=datetime(2000,1,1,23,59).time(), rate_cents_per_kwh=31.0, day_types=[DayType.WEEKDAY, DayType.WEEKEND]),
    ],
  )
  rates = tariff_to_hourly_rates(tariff, timestamps, default_rate=0.31)
  for ts, r in zip(timestamps, rates):
    print(ts.strftime("%Y-%m-%d %H:%M"), f"$ {r:.2f}/kWh")


if __name__ == "__main__":
  main()

