"""Core extension types and abstract base classes."""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, Dict

from pydantic import BaseModel


class ExtensionType(str, Enum):
  """Enumeration of supported extension categories."""

  REGIONAL = "regional"
  TECHNOLOGY = "technology"
  POLICY = "policy"
  FINANCIAL = "financial"
  EXPERIMENTAL = "experimental"


class ExtensionBase(BaseModel, ABC):
  """Base class for all extension definitions."""

  extension_id: str
  extension_type: ExtensionType
  version: str
  description: str
  namespace: str

  @abstractmethod
  def validate_compatibility(self, core_version: str) -> bool:
    """Check if the extension is compatible with the provided core version."""

  @abstractmethod
  def get_extended_fields(self) -> Dict[str, Any]:
    """Return the additional fields added by the extension."""
