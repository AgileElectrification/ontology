from datetime import datetime, timezone
from typing import List


def ensure_utc(dt: datetime) -> datetime:
  if dt.tzinfo is None:
    return dt.replace(tzinfo=timezone.utc)
  return dt.astimezone(timezone.utc)


def ensure_utc_list(dts: List[datetime]) -> List[datetime]:
  return [ensure_utc(dt) for dt in dts]
