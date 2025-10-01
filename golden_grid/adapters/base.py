"""Shared adapter base classes and utilities."""

from datetime import datetime
from typing import List

from pydantic import BaseModel

from golden_grid.home.enums import DataSource


class AdapterBase(BaseModel):
  """Common functionality for data source adapters."""

  source: DataSource

  def parse_timestamp(self, timestamp_str: str) -> datetime:
    """Parse timestamps from a variety of common formats."""
    formats: List[str] = [
      "%Y-%m-%dT%H:%M:%S%z",
      "%Y-%m-%dT%H:%M:%SZ",
      "%Y-%m-%dT%H:%M:%S",
      "%Y-%m-%d %H:%M:%S",
      "%Y-%m-%d",
    ]
    for fmt in formats:
      try:
        return datetime.strptime(timestamp_str, fmt)
      except ValueError:
        continue
    raise ValueError(f"Unable to parse timestamp: {timestamp_str}")
