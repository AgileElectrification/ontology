"""UtilityAPI adapter supporting legacy and Intervals Blocks payloads."""

from datetime import datetime
from typing import Any, Dict, List
from uuid import UUID, uuid4

from golden_grid.home.billing import RawBills
from golden_grid.home.enums import DataSource, ServiceType
from golden_grid.home.intervals import RawIntervals

from .base import AdapterBase


class UtilityAPIAdapter(AdapterBase):
  """Adapter for UtilityAPI JSON formats (legacy and Blocks)."""

  source: DataSource = DataSource.UTILITY_API

  def parse_intervals(self, json_data: Dict[str, Any], account_id: UUID) -> List[RawIntervals]:
    """Parse UtilityAPI interval data in either legacy or Blocks shape."""
    if "meters" in json_data:
      return self._parse_legacy_intervals(json_data, account_id)
    if json_data.get("object") == "intervals" or "readings" in json_data:
      return self._parse_blocks_intervals(json_data, account_id)
    return []

  def _parse_legacy_intervals(self, json_data: Dict[str, Any], account_id: UUID) -> List[RawIntervals]:
    intervals: List[RawIntervals] = []
    for meter in json_data.get("meters", []):
      for interval_block in meter.get("intervals", []):
        meter_id = meter.get("meter_id", "unknown")
        service_type = self._detect_service_type(meter)
        units = meter.get("units", "kWh")

        start = self.parse_timestamp(interval_block["start"])
        end = self.parse_timestamp(interval_block["end"])
        values = interval_block.get("values", [])
        clean_values = [float(v) if v is not None else None for v in values]

        raw_interval = RawIntervals(
          id=uuid4(),
          created_at=datetime.utcnow(),
          updated_at=datetime.utcnow(),
          account_id=account_id,
          source=self.source,
          source_id=meter_id,
          start=start,
          end=end,
          values=clean_values,
          raw_data=interval_block,
          service_type=service_type,
          units=units,
          source_metadata={
            "meter_id": meter_id,
            "meter_type": meter.get("type"),
            "interval_seconds": interval_block.get("interval_seconds", 3600),
          },
        )
        intervals.append(raw_interval)
    return intervals

  def _parse_blocks_intervals(self, data: Dict[str, Any], account_id: UUID) -> List[RawIntervals]:
    """Parse UtilityAPI Intervals Blocks response and produce discrete streams."""
    intervals: List[RawIntervals] = []
    meter = data.get("meter", {})
    meter_id = meter.get("id", "unknown")
    service_type = ServiceType.ELECTRIC
    for reading in data.get("readings", []):
      start = (
        self.parse_timestamp(reading["start"])
        if isinstance(reading.get("start"), str)
        else datetime.fromisoformat(reading["start"])
      )  # type: ignore[arg-type]
      end = (
        self.parse_timestamp(reading["end"])
        if isinstance(reading.get("end"), str)
        else datetime.fromisoformat(reading["end"])
      )  # type: ignore[arg-type]
      interval_seconds = int(reading.get("interval_seconds") or reading.get("intervalSeconds") or 3600)
      tz = reading.get("timezone")
      dp = reading.get("datapoints", {})

      def make_stream(values: List[Any], stream_name: str, units: str = "kWh") -> RawIntervals:
        clean_values = [float(v) if v is not None else None for v in values]
        return RawIntervals(
          id=uuid4(),
          created_at=datetime.utcnow(),
          updated_at=datetime.utcnow(),
          account_id=account_id,
          source=self.source,
          source_id=meter_id,
          start=start,
          end=end,
          values=clean_values,
          raw_data=reading,
          service_type=service_type,
          units=units,
          source_metadata={
            "meter_id": meter_id,
            "stream": stream_name,
            "interval_seconds": interval_seconds,
            "timezone": tz,
          },
        )

      if isinstance(dp.get("net", {}), dict) and "kwh" in dp.get("net", {}):
        intervals.append(make_stream(dp["net"]["kwh"], "net", "kWh"))
      if isinstance(dp.get("fwd", {}), dict) and "kwh" in dp.get("fwd", {}):
        intervals.append(make_stream(dp["fwd"]["kwh"], "import", "kWh"))
      if isinstance(dp.get("rev", {}), dict) and "kwh" in dp.get("rev", {}):
        intervals.append(make_stream(dp["rev"]["kwh"], "export", "kWh"))
      if isinstance(dp.get("gen", {}), dict) and "kwh" in dp.get("gen", {}):
        intervals.append(make_stream(dp["gen"]["kwh"], "generation", "kWh"))
      if isinstance(dp.get("max", {}), dict) and "kw" in dp.get("max", {}):
        intervals.append(make_stream([], "max_demand_kw", "kW"))

    return intervals

  def parse_bills(self, json_data: Dict[str, Any], account_id: UUID) -> List[RawBills]:
    """Parse UtilityAPI billing data payloads."""
    bills: List[RawBills] = []

    for bill in json_data.get("bills", []):
      raw_bill = RawBills(
        id=uuid4(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        account_id=account_id,
        source=self.source.value,
        source_id=bill.get("bill_id", "unknown"),
        start=self.parse_timestamp(bill["start_date"]),
        end=self.parse_timestamp(bill["end_date"]),
        total_amount=bill.get("total_amount"),
        usage=bill.get("total_usage"),
        raw_data=bill,
        service_type=self._detect_service_type(bill),
        units=bill.get("usage_units", "kWh"),
        tariff_name=bill.get("rate_schedule"),
      )

      bills.append(raw_bill)

    return bills

  def _detect_service_type(self, data: Dict[str, Any]) -> ServiceType:
    """Detect service type field from a utility payload."""
    if "electric" in str(data).lower():
      return ServiceType.ELECTRIC
    if "gas" in str(data).lower():
      return ServiceType.GAS
    if "water" in str(data).lower():
      return ServiceType.WATER
    return ServiceType.ELECTRIC
