"""Dynamic extension creation utilities."""

from typing import Any, Dict, Type, cast

from pydantic import BaseModel, create_model


class DynamicExtensionCreator:
  """Create extensions dynamically at runtime."""

  @staticmethod
  def create_extension(
    extension_id: str, fields: Dict[str, Type[Any]], namespace: str, description: str
  ) -> Type[BaseModel]:
    field_definitions: Dict[str, Any] = {name: (typ, None) for name, typ in fields.items()}

    model = create_model(
      f"DynamicExtension_{extension_id}",
      extension_id=(str, extension_id),
      namespace=(str, namespace),
      description=(str, description),
      **field_definitions,
    )
    return cast(Type[BaseModel], model)
