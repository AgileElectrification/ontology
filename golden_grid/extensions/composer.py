"""Utilities for composing extensions with base models."""

from typing import Any, Dict, List, Type

from pydantic import BaseModel, create_model

from .base import ExtensionBase


class ExtensionComposer:
  """Compose multiple extensions into a single Pydantic model."""

  @staticmethod
  def compose_extensions(base_model: Type[BaseModel], extensions: List[ExtensionBase]) -> Type[BaseModel]:
    all_fields: Dict[str, Any] = {}
    model_fields = getattr(base_model, "model_fields", None)
    if model_fields is not None:
      for field_name, field in model_fields.items():
        field_type = getattr(field, "annotation", Any)
        default_value = getattr(field, "default", None)
        is_required_attr = getattr(field, "is_required", None)
        is_required = bool(is_required_attr()) if callable(is_required_attr) else False
        all_fields[field_name] = (field_type, ... if is_required else default_value)
    else:
      for field_name, field in getattr(base_model, "__fields__", {}).items():
        field_type = getattr(field, "type_", Any)
        required = bool(getattr(field, "required", False))
        default_value = getattr(field, "default", None)
        all_fields[field_name] = (field_type, ... if required else default_value)

    for extension in extensions:
      for field_name, field_type in extension.get_extended_fields().items():
        if field_name in all_fields:
          raise ValueError(f"Field {field_name} conflicts with existing field")
        all_fields[field_name] = (field_type, None)

    model_name = f"{base_model.__name__}Extended"
    return create_model(model_name, **all_fields)
