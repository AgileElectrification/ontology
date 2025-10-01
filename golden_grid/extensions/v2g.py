"""Vehicle-to-Grid extension definitions."""

from typing import Any, Dict, List, Optional

from .base import ExtensionBase, ExtensionType


class V2GExtension(ExtensionBase):
  """Bidirectional EV charging and V2G fields."""

  extension_id: str = "v2g-capabilities-v1"
  extension_type: ExtensionType = ExtensionType.TECHNOLOGY
  version: str = "1.0.0"
  description: str = "Bidirectional EV charging and V2G fields"
  namespace: str = "tech.ev.v2g"

  def validate_compatibility(self, core_version: str) -> bool:
    return True

  def get_extended_fields(self) -> Dict[str, Any]:
    return {
      "v2g_capable": bool,
      "max_discharge_kw": Optional[float],
      "min_soc_percent": Optional[float],
      "vehicle_availability_schedule": Optional[List[Dict]],
      "discharge_cycles_lifetime": Optional[int],
    }
