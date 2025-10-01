"""Discovery helpers for negotiating extension support."""

from typing import Any, Dict, List, Tuple

from .registry import ExtensionRegistry


class ExtensionDiscovery:
  """Protocol for systems to discover available extensions."""

  def __init__(self, registry: ExtensionRegistry) -> None:
    self.registry = registry

  def get_capabilities(self) -> Dict[str, Any]:
    return {
      "core_version": "1.0.0",
      "supported_extensions": [
        {
          "id": ext.extension_id,
          "type": ext.extension_type,
          "version": ext.version,
          "namespace": ext.namespace,
          "fields": list(ext.get_extended_fields().keys()),
        }
        for ext in self.registry.list_extensions()
      ],
    }

  def negotiate_extensions(
    self, requested_extensions: List[str], required_extensions: List[str]
  ) -> Tuple[List[str], List[str]]:
    available = {ext.extension_id for ext in self.registry.list_extensions()}
    agreed = [ext for ext in requested_extensions if ext in available]
    missing = [ext for ext in required_extensions if ext not in available]
    return agreed, missing
