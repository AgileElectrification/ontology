def kw_to_kwh(power_kw: float, interval_seconds: int) -> float:
  return power_kw * (interval_seconds / 3600.0)


def kwh_to_kw(energy_kwh: float, interval_seconds: int) -> float:
  return energy_kwh / (interval_seconds / 3600.0)
