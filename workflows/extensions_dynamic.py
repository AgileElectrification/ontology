"""
Dynamic extension creation example.

Run:
  python workflows/extensions_dynamic.py
"""

from pprint import pprint
from typing import Type

from pydantic import BaseModel

from golden_grid.extensions import DynamicExtensionCreator


def build_dynamic_extension() -> Type[BaseModel]:
  """Create a dynamic extension model with custom fields."""
  fields = {
    "custom_field": (str, ...),
    "custom_metric": (float, 0.0),
    "notes": (str, None),
  }
  # Note: DynamicExtensionCreator expects value types, not (type, default) tuples.
  # Convert to the shape {name: type}, defaults will be supplied at instantiation.
  field_types = {name: spec[0] for name, spec in fields.items()}

  DynamicModel = DynamicExtensionCreator.create_extension(
    extension_id="my-ext-v1",
    fields=field_types,
    namespace="org.mycompany",
    description="My custom dynamic extension",
  )
  return DynamicModel


def main() -> None:
  DynamicModel = build_dynamic_extension()
  instance = DynamicModel(custom_field="hello", custom_metric=3.14, notes="demo")
  print("\n== Dynamic Extension Model Schema ==")
  pprint(DynamicModel.schema())
  print("\n== Instance ==")
  pprint(instance.dict())


if __name__ == "__main__":
  main()
