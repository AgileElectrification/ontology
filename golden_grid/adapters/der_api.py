"""Adapters for DER API payloads."""

from datetime import datetime
from typing import Any, Dict, List, Union
from uuid import UUID, uuid4

from golden_grid.home.enums import DataSource, MeasurementType, ServiceType
from golden_grid.home.intervals import RawIntervals

from .base import AdapterBase


class DERAPIAdapter(AdapterBase):
  """Adapter for DER (Distributed Energy Resource) API formats."""

  source: DataSource = DataSource.DER_API

  def parse_intervals(self, json_data: Dict[str, Any], account_id: UUID) -> List[RawIntervals]:
    """Parse DER API interval data (solar, battery, consumption) from multiple shapes."""
    intervals: List[RawIntervals] = []

    if isinstance(json_data, dict) and "resources" in json_data:
      for resource in json_data.get("resources", []):
        resource_type = resource.get("type", "unknown")
        resource_id = resource.get("id", "unknown")
        for period in resource.get("data", []):
          measurement_type = self._get_measurement_type(resource_type, period)
          service_type = self._get_service_type(resource_type)
          start_ts = period.get("timestamp") or period.get("start")
          end_ts = period.get("end_timestamp") or period.get("end") or start_ts
          raw_interval = RawIntervals(
            id=uuid4(),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            account_id=account_id,
            source=self.source,
            source_id=resource_id,
            start=self.parse_timestamp(str(start_ts)),
            end=self.parse_timestamp(str(end_ts)),
            values=self._extract_values(period),
            raw_data=period,
            service_type=service_type,
            units=period.get("units", "kWh"),
            source_metadata={
              "resource_type": resource_type,
              "resource_id": resource_id,
              "measurement_type": str(measurement_type),
              "inverter_id": resource.get("inverter_id"),
              "current_type": period.get("current_type", "dc" if resource_type == "solar" else "ac"),
            },
          )
          intervals.append(raw_interval)
      return intervals

    def parse_items(
      items: List[Dict[str, Any]],
      default_stream: str = "consumption",
      source_id: str = "derapi",
    ) -> List[RawIntervals]:
      if not items:
        return []
      start = (
        self.parse_timestamp(items[0]["start"])
        if isinstance(items[0].get("start"), str)
        else datetime.fromisoformat(items[0]["start"])
      )  # type: ignore[arg-type]
      end = (
        self.parse_timestamp(items[-1]["end"])
        if isinstance(items[-1].get("end"), str)
        else datetime.fromisoformat(items[-1]["end"])
      )  # type: ignore[arg-type]
      values: List[Union[float, None]] = []
      missing_any = False
      for it in items:
        v = it.get("energyKWh") or it.get("energy_kwh") or it.get("value")
        if it.get("missing") is True or v is None:
          values.append(None)
          missing_any = True
        else:
          try:
            values.append(float(v))
          except Exception:
            values.append(None)
            missing_any = True
      units = items[0].get("units", "kWh")
      summary = str(items[0].get("summaryLevel", "15mins"))
      interval_seconds = 900 if "15" in summary else 3600 if "hour" in summary else 86400 if "day" in summary else 3600
      stream = default_stream
      if any("soc" in k for k in items[0].keys()):
        stream = "battery"
      raw_interval = RawIntervals(
        id=uuid4(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        account_id=account_id,
        source=self.source,
        source_id=source_id,
        start=start,
        end=end,
        values=values,
        raw_data={"items_count": len(items)},
        service_type=ServiceType.ELECTRIC,
        units=units,
        source_metadata={
          "stream": stream,
          "interval_seconds": interval_seconds,
          "summary_level": summary,
          "missing_values": missing_any,
        },
      )
      return [raw_interval]

    if isinstance(json_data, list) and json_data and isinstance(json_data[0], dict) and "start" in json_data[0]:
      intervals.extend(
        parse_items(json_data, default_stream=str(json_data[0].get("stream", "consumption")), source_id="derapi_list")
      )
      return intervals
    if isinstance(json_data, dict) and "data" in json_data and isinstance(json_data["data"], list):
      sid = str(json_data.get("asset_id") or json_data.get("site_id") or "derapi")
      intervals.extend(
        parse_items(json_data["data"], default_stream=str(json_data.get("stream", "consumption")), source_id=sid)
      )
      return intervals

    return intervals

  def _get_measurement_type(self, resource_type: str, data: Dict[str, Any]) -> MeasurementType:
    if resource_type == "solar":
      return MeasurementType.GENERATION
    if resource_type == "battery":
      if data.get("power", 0) > 0:
        return MeasurementType.OUT
      return MeasurementType.IN
    if resource_type == "consumption":
      return MeasurementType.CONSUMPTION
    return MeasurementType.NET

  def _get_service_type(self, resource_type: str) -> ServiceType:
    if resource_type in ["solar", "battery"]:
      return ServiceType.SOLAR
    return ServiceType.ELECTRIC

  def _extract_values(self, period: Dict[str, Any]) -> List[Union[float, None]]:
    if "values" in period:
      return [float(v) if v is not None else None for v in period["values"]]
    if "value" in period:
      v = period["value"]
      return [float(v) if v is not None else None]
    if "power" in period:
      v = period["power"]
      return [float(v) if v is not None else None]
    return []
