"""Adapter for energy time series telemetry feeds."""

from datetime import datetime
from typing import Any, Dict, List
from uuid import UUID, uuid4

from golden_grid.home.enums import DataSource, ServiceType
from golden_grid.home.intervals import RawIntervals

from .base import AdapterBase


class TimeseriesAdapter(AdapterBase):
  """Adapter for energy time series telemetry (load, generation, SoC states)."""

  source: DataSource = DataSource.TIMESERIES

  def parse_intervals(self, json_data: Dict[str, Any], account_id: UUID) -> List[RawIntervals]:
    intervals: List[RawIntervals] = []
    timestamps = json_data.get("timestamps") or []
    interval_seconds = int(json_data.get("interval_seconds", 3600))
    start = self.parse_timestamp(timestamps[0]) if timestamps else datetime.utcnow()
    end = self.parse_timestamp(timestamps[-1]) if timestamps else start
    for key in ("site_load_kw", "home_load_kw"):
      if key in json_data:
        values = json_data[key]
        units = "kW" if json_data.get("units", "kW").lower() == "kw" else json_data.get("units", "kW")
        intervals.append(
          RawIntervals(
            id=uuid4(),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            account_id=account_id,
            source=self.source,
            source_id=json_data.get("timeseries_id") or json_data.get("hems_id") or "timeseries",
            start=start,
            end=end,
            values=[float(v) if v is not None else None for v in values],
            raw_data=json_data,
            service_type=ServiceType.ELECTRIC,
            units=units,
            source_metadata={
              "stream": key,
              "interval_seconds": interval_seconds,
              "provider": json_data.get("provider"),
            },
          )
        )
    return intervals
