"""
Extensions basics: demonstrate registry, composition, communication, and discovery.

Run:
  python workflows/extensions_basics.py
"""

from pprint import pprint
from typing import Dict, List, Tuple
from uuid import UUID

from golden_grid.extensions import (
  CaliforniaAccountExtended,
  CaliforniaExtension,
  ExtensionCommunicator,
  ExtensionComposer,
  ExtensionDiscovery,
  ExtensionRegistry,
  V2GExtension,
)


def build_registry() -> ExtensionRegistry:
  """Create and populate an ExtensionRegistry with example extensions."""
  registry = ExtensionRegistry()
  registry.register_extension(CaliforniaExtension())
  registry.register_extension(V2GExtension())
  return registry


def build_extended_account():
  """Compose an extended account model and instantiate it with demo values."""
  ExtendedAccount = ExtensionComposer.compose_extensions(CaliforniaAccountExtended, [V2GExtension()])
  account = ExtendedAccount(
    account_id=UUID("12345678-1234-5678-1234-567812345678"),
    utility_name="PG&E",
    cpuc_docket_number="R.20-08-020",
    sgip_reservation_id="SGIP-2024-12345",
    v2g_capable=True,
    max_discharge_kw=7.6,
  )
  return account


def serialize_with_extensions(account) -> Dict:
  """Serialize an instance including extension-specific fields."""
  registry = build_registry()
  communicator = ExtensionCommunicator(registry)
  serialized = communicator.serialize_with_extensions(account, ["ca-regulatory-v1", "v2g-capabilities-v1"])
  return serialized


def discover_and_negotiate() -> Tuple[Dict, List[str], List[str]]:
  """Return capabilities and an example negotiation outcome."""
  registry = build_registry()
  discovery = ExtensionDiscovery(registry)
  capabilities = discovery.get_capabilities()
  agreed, missing = discovery.negotiate_extensions(
    requested_extensions=["v2g-capabilities-v1", "unknown-ext"],
    required_extensions=["ca-regulatory-v1"],
  )
  return capabilities, agreed, missing


def main() -> None:
  account = build_extended_account()
  serialized = serialize_with_extensions(account)
  capabilities, agreed, missing = discover_and_negotiate()

  print("\n== Extended Account Instance ==")
  pprint(account.dict())

  print("\n== Serialized with Extensions ==")
  pprint(serialized)

  print("\n== Discovery Capabilities ==")
  pprint(capabilities)

  print("\n== Negotiation Result ==")
  print({"agreed": agreed, "missing": missing})


if __name__ == "__main__":
  main()
