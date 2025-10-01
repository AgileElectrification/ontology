# -*- coding: utf-8 -*-
"""
Arcadia Tariff Adapter Example

Loads an Arcadia tariff payload and TOU periods from workflows/payloads, parses
to RawArcadiaTariff, converts to TariffSchedule, enriches with TOU periods, and
prints a schedule summary and hourly rates for a sample day.
"""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from golden_grid.policy import ArcadiaTariffAdapter
from golden_grid.policy.rate_utils import tariff_to_hourly_rates


def load(rel_path: str):
  here = Path(__file__).parent / "payloads"
  with open(here / rel_path, "r") as f:
    return json.load(f)


def main():
  arcadia_tariff = load("arcadia_tariff.json")
  arcadia_tou = load("arcadia_tou_windows.json")

  adapter = ArcadiaTariffAdapter()
  raw = adapter.parse_tariff(arcadia_tariff)
  schedule = adapter.to_tariff_schedule(raw)
  tou_periods = adapter.parse_tou_periods(arcadia_tou)
  schedule = adapter.enrich_tariff_schedule_with_tou(schedule, tou_periods)

  print("TariffSchedule summary:")
  print("  utility=", schedule.utility_name)
  print("  schedule=", schedule.schedule_name)
  print("  rate_type=", schedule.rate_type)
  print("  customer_charge=$", schedule.monthly_customer_charge)
  if schedule.tou_periods:
    print("  TOU periods:")
    for p in schedule.tou_periods:
      print(
        f"    - {p.name}: {p.start_time.strftime('%H:%M')}–{p.end_time.strftime('%H:%M')} @ {p.rate_cents_per_kwh:.1f} c/kWh"
      )

  # Build hourly rates for a day
  base = datetime(2024, 7, 15)
  ts = [base + timedelta(hours=i) for i in range(24)]
  rates = tariff_to_hourly_rates(schedule, ts, default_rate=0.31)
  print("\nHourly rates (first 24h):")
  for t, r in zip(ts, rates):
    print(t.strftime("%H:%M"), f"$ {r:.2f}/kWh")


if __name__ == "__main__":
  main()
