"""Factory utilities for adapter instantiation and detection."""

from typing import Any, Dict, Type, Union

from golden_grid.home.enums import DataSource

from .base import AdapterBase
from .der_api import DERAPIAdapter
from .control import ControlAdapter
from .green_button import GreenButtonAdapter
from .timeseries import TimeseriesAdapter
from .utility_api import UtilityAPIAdapter


class DataAdapterFactory:
  """Factory to create appropriate adapter based on data source or payload."""

  _ADAPTERS: Dict[DataSource, Type[AdapterBase]] = {
    DataSource.UTILITY_API: UtilityAPIAdapter,
    DataSource.GREEN_BUTTON: GreenButtonAdapter,
    DataSource.DER_API: DERAPIAdapter,
    DataSource.TIMESERIES: TimeseriesAdapter,
    DataSource.CONTROL: ControlAdapter,
  }

  @classmethod
  def create_adapter(cls, source: DataSource) -> AdapterBase:
    try:
      adapter_cls = cls._ADAPTERS[source]
    except KeyError as exc:
      raise ValueError(f"No adapter available for source: {source}") from exc
    return adapter_cls()

  @staticmethod
  def detect_format(data: Union[str, Dict[str, Any]]) -> DataSource:
    if isinstance(data, dict):
      if "meters" in data and "intervals" in str(data):
        return DataSource.UTILITY_API
      if "resources" in data:
        return DataSource.DER_API
    elif isinstance(data, str):
      if data.strip().startswith("<?xml") or "<IntervalReading" in data:
        return DataSource.GREEN_BUTTON
    raise ValueError("Unable to detect data format")
