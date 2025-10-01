"""Adapter for control schedule payloads."""

from typing import Any, Dict, List

from golden_grid.home.enums import DataSource

from .base import AdapterBase


class ControlAdapter(AdapterBase):
  """Adapter for control schedule events (non-interval payloads)."""

  source: DataSource = DataSource.CONTROL

  def parse_control_events(self, json_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Return a normalized list of control events."""
    events = json_data.get("events") if isinstance(json_data, dict) else json_data
    if not isinstance(events, list):
      return []
    return events
