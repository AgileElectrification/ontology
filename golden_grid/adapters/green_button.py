"""Green Button XML adapter."""

import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List
from uuid import UUID, uuid4

from golden_grid.home.enums import DataSource, ServiceType
from golden_grid.home.intervals import RawIntervals

from .base import AdapterBase


class GreenButtonAdapter(AdapterBase):
  """Adapter for Green Button XML interval payloads."""

  source: DataSource = DataSource.GREEN_BUTTON

  def parse_intervals(self, xml_data: str, account_id: UUID) -> List[RawIntervals]:
    """Parse Green Button XML interval data."""
    intervals: List[RawIntervals] = []
    root = ET.fromstring(xml_data)
    ns = {"gb": "http://naesb.org/espi"}

    for reading in root.findall(".//gb:IntervalReading", ns):
      time_period = reading.find(".//gb:timePeriod", ns)
      if time_period is None:
        continue

      start_elem = time_period.find("gb:start", ns)
      dur_elem = time_period.find("gb:duration", ns)
      if start_elem is None or dur_elem is None or start_elem.text is None or dur_elem.text is None:
        continue

      start_epoch = int(start_elem.text)
      duration = int(dur_elem.text)

      start = datetime.fromtimestamp(start_epoch)
      end = datetime.fromtimestamp(start_epoch + duration)

      value_elem = reading.find(".//gb:value", ns)
      value = float(value_elem.text) if (value_elem is not None and value_elem.text is not None) else None

      reading_type = self._get_reading_type(root, ns)

      raw_interval = RawIntervals(
        id=uuid4(),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        account_id=account_id,
        source=self.source,
        source_id=f"gb_{start_epoch}",
        start=start,
        end=end,
        values=[value],
        raw_data={"xml": ET.tostring(reading, encoding="unicode")},
        service_type=ServiceType.ELECTRIC,
        units=reading_type.get("units", "Wh"),
        source_metadata={
          "flow_direction": reading_type.get("flow_direction"),
          "commodity": reading_type.get("commodity"),
          "kind": reading_type.get("kind"),
        },
      )

      intervals.append(raw_interval)

    return intervals

  def _get_reading_type(self, root: ET.Element, ns: Dict[str, str]) -> Dict[str, str]:
    """Extract reading type information from the XML payload."""
    reading_type: Dict[str, str] = {}
    rt_elem = root.find(".//gb:ReadingType", ns)

    if rt_elem is not None:
      flow = rt_elem.find("gb:flowDirection", ns)
      if flow is not None and flow.text is not None:
        flow_map = {"1": "forward", "2": "reverse", "4": "net"}
        reading_type["flow_direction"] = flow_map.get(flow.text, "unknown")

      commodity = rt_elem.find("gb:commodity", ns)
      if commodity is not None and commodity.text is not None:
        commodity_map = {"1": "electric", "2": "gas", "3": "water"}
        reading_type["commodity"] = commodity_map.get(commodity.text, "electric")

      uom = rt_elem.find("gb:uom", ns)
      if uom is not None and uom.text is not None:
        uom_map = {"72": "Wh", "31": "J", "132": "Btu"}
        reading_type["units"] = uom_map.get(uom.text, "Wh")

    return reading_type
