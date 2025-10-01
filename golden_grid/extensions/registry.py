"""Registry for managing ontology extensions."""

from typing import Dict, List, Optional

from .base import ExtensionBase, ExtensionType


class ExtensionRegistry:
  """Register and query available extensions."""

  def __init__(self) -> None:
    self._extensions: Dict[str, ExtensionBase] = {}
    self._namespaces: Dict[str, List[str]] = {}

  def register_extension(self, extension: ExtensionBase) -> None:
    if extension.extension_id in self._extensions:
      raise ValueError(f"Extension {extension.extension_id} already registered")
    self._extensions[extension.extension_id] = extension
    self._namespaces.setdefault(extension.namespace, []).append(extension.extension_id)

  def get_extension(self, extension_id: str) -> Optional[ExtensionBase]:
    return self._extensions.get(extension_id)

  def list_extensions(
    self, extension_type: Optional[ExtensionType] = None, namespace: Optional[str] = None
  ) -> List[ExtensionBase]:
    extensions = list(self._extensions.values())
    if extension_type:
      extensions = [e for e in extensions if e.extension_type == extension_type]
    if namespace:
      extensions = [e for e in extensions if e.namespace == namespace]
    return extensions
