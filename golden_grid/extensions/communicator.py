"""Serialization helpers for systems exchanging extensions."""

from typing import Any, Dict, List, Type

from pydantic import BaseModel

from .registry import ExtensionRegistry


class ExtensionCommunicator:
  """Handle serialization/deserialization across extension boundaries."""

  def __init__(self, registry: ExtensionRegistry) -> None:
    self.registry = registry

  def serialize_with_extensions(self, data: BaseModel, include_extensions: List[str]) -> Dict[str, Any]:
    result = data.dict()
    result["_extensions"] = include_extensions
    result["_extension_data"] = {}
    for ext_id in include_extensions:
      extension = self.registry.get_extension(ext_id)
      if extension:
        ext_data: Dict[str, Any] = {}
        for field in extension.get_extended_fields():
          if hasattr(data, field):
            ext_data[field] = getattr(data, field)
        result["_extension_data"][ext_id] = ext_data
    return result

  def deserialize_with_extensions(self, data: Dict[str, Any], base_model: Type[BaseModel]) -> BaseModel:
    model_fields = getattr(base_model, "model_fields", None)
    if model_fields is not None:
      base_field_names = set(model_fields.keys())
    else:
      base_field_names = set(getattr(base_model, "__fields__", {}).keys())

    core_data = {k: v for k, v in data.items() if not k.startswith("_") and k in base_field_names}
    instance = base_model(**core_data)
    if "_extensions" in data:
      for ext_id in data["_extensions"]:
        if not self.registry.get_extension(ext_id):
          print(f"Warning: Unknown extension {ext_id}")
    return instance
