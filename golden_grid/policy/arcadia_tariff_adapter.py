"""
Arcadia Tariff Adapter

Parses Arcadia Tariffs API responses into RawArcadiaTariff and provides a
lightweight converter to our Ontology TariffSchedule.

Docs reference: Arcadia Tariffs API (Signal/Switch Tariffs)
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel

from ..home.enums import DataSource
from .raw_tariffs import RawArcadiaTariff, RawArcadiaTariffProperty, RawArcadiaTariffRate, RawArcadiaTariffRateBand
from .tariff_policy_ontology import RatePeriod, RateType, TariffSchedule


class ArcadiaTariffAdapter(BaseModel):
  source: DataSource = DataSource.ARCADIA

  def parse_tariff(self, payload: Dict[str, Any]) -> RawArcadiaTariff:
    t = payload.get("tariff") or payload  # support either wrapper or direct object
    tariff_id = str(t.get("tariffId") or t.get("id") or t.get("masterTariffId") or "")
    now = datetime.utcnow()
    raw = RawArcadiaTariff(
      id=uuid4(),
      created_at=now,
      updated_at=now,
      metadata={},
      source=self.source,
      source_id=tariff_id,
      tariff_code=t.get("tariffCode"),
      tariff_name=t.get("tariffName"),
      master_tariff_id=t.get("masterTariffId"),
      lse_id=t.get("lseId"),
      lse_name=(t.get("lseName") or t.get("lseId")),
      territory_id=t.get("territoryId"),
      service_type=t.get("serviceType"),
      customer_class=t.get("customerClass"),
      effective_date=self._parse_date(t.get("effectiveDate")),
      end_date=self._parse_date(t.get("endDate")),
      has_time_of_use_rates=t.get("hasTimeOfUseRates"),
      has_tiered_rates=t.get("hasTieredRates"),
      has_contracted_rates=t.get("hasContractedRates"),
      has_interest_rates=t.get("hasInterestRates"),
      is_active=t.get("active"),
      is_net_metering_eligible=t.get("isNetMeteringEligible"),
      is_variable_rate=t.get("isVariableRate"),
      raw_data=t,
    )

    # Properties
    for p in t.get("properties") or []:
      raw.properties.append(
        RawArcadiaTariffProperty(
          id=uuid4(),
          created_at=now,
          updated_at=now,
          metadata={},
          arcadia_id=p.get("id"),
          key=p.get("key"),
          value=str(p.get("value")),
          display_name=p.get("displayName"),
        )
      )

    # Rates
    for r in t.get("rates") or t.get("tariffRates") or []:
      rr = RawArcadiaTariffRate(
        id=uuid4(),
        created_at=now,
        updated_at=now,
        metadata={},
        arcadia_id=r.get("tariffRateId") or r.get("id"),
        name=r.get("rateName") or r.get("name"),
        description=r.get("rateDescription") or r.get("description"),
        charge_type=r.get("chargeType"),
        charge_class=r.get("chargeClass") or r.get("chargeClassCategory"),
        charge_period=r.get("chargePeriod"),
        transaction_type=r.get("transactionType"),
        applies_to=r.get("appliesTo"),
        tou_id=(r.get("timeOfUse") or {}).get("id"),
        tou_name=(r.get("timeOfUse") or {}).get("name"),
        season_id=(r.get("season") or {}).get("id"),
        season_name=(r.get("season") or {}).get("name"),
        rate_units=r.get("rateUnit"),
        currency=r.get("currency"),
        is_credit=r.get("isCredit"),
        is_surcharge=r.get("isSurcharge"),
        is_tax=r.get("isTax"),
        min_charge=r.get("minCharge"),
        max_charge=r.get("maxCharge"),
      )
      for b in r.get("rateBands") or r.get("tariffRateBands") or []:
        rr.rate_bands.append(
          RawArcadiaTariffRateBand(
            id=uuid4(),
            created_at=now,
            updated_at=now,
            metadata={},
            arcadia_id=b.get("tariffRateBandId") or b.get("id"),
            rate_amount=b.get("rateAmount") or b.get("rate"),
            has_consumption_limit=b.get("hasConsumptionLimit"),
            has_demand_limit=b.get("hasDemandLimit"),
            bex_for_tier=b.get("bexForTier") or b.get("bexIncludingCommunalDelta"),
            bex_within_tier=b.get("bexWithinTier"),
            is_credit=b.get("isCredit"),
            sales_tax_exempt=b.get("salesTaxExempt"),
          )
        )
      raw.rates.append(rr)

    # Documents or metadata
    for doc in t.get("documents") or []:
      raw.documents.append(doc)
    return raw

  def to_tariff_schedule(self, raw: RawArcadiaTariff) -> TariffSchedule:
    """Best-effort conversion of RawArcadiaTariff to Ontology TariffSchedule.
    - Derives rate_type from has_time_of_use_rates / has_tiered_rates
    - Attempts to extract monthly customer charge from FIXED_PRICE monthly rates
    - Leaves TOU periods empty unless provided (TimeOfUse intervals require extra API calls)
    """
    rate_type = RateType.FLAT
    if raw.has_time_of_use_rates:
      rate_type = RateType.TOU
    elif raw.has_tiered_rates:
      rate_type = RateType.TIERED

    monthly_customer_charge = 0.0
    for r in raw.rates:
      if (r.charge_type or "").upper() == "FIXED_PRICE" and (r.charge_period or "").upper() == "MONTHLY":
        for b in r.rate_bands:
          if b.rate_amount is not None:
            monthly_customer_charge += float(b.rate_amount)

    schedule = TariffSchedule(
      id=uuid4(),
      utility_name=raw.lse_name or "",
      schedule_name=(raw.tariff_code or "") + (f" {raw.tariff_name}" if raw.tariff_name else ""),
      effective_date=raw.effective_date or datetime(1970, 1, 1),
      customer_classes=[],
      rate_type=rate_type,
      monthly_customer_charge=monthly_customer_charge,
      is_nem_eligible=bool(raw.is_net_metering_eligible),
    )
    return schedule

  def _parse_date(self, v: Optional[str]) -> Optional[datetime]:
    if not v:
      return None
    try:
      return datetime.fromisoformat(v.replace("Z", "+00:00"))
    except Exception:
      return None

  # --- Optional enrichment helpers ---

  def parse_tou_periods(self, payload: Any) -> List[RatePeriod]:
    """Parse Time-of-Use periods from Arcadia-like payloads.

    Supported shapes (examples):
    1) { "timeOfUse": { "periods": [ {"name":"peak","startHour":16,"endHour":21,"rateCentsPerKWh":58.0,"dayTypes":["weekday","weekend"],"months":[6,7,8]} ] } }
    2) [ {"name":..., "start": "16:00", "end":"21:00", "rateCentsPerKWh":58.0, "dayTypes":[...], "months":[...] } ]
    3) [ {"name":..., "startHour": 16, "endHour": 21, "rateCentsPerKWh": 58.0, ... } ]
    """
    import datetime as _dt

    def parse_time(val: Any) -> _dt.time:
      if isinstance(val, str):
        # HH:MM
        try:
          hh, mm = val.split(":")
          return _dt.time(int(hh), int(mm))
        except Exception:
          pass
      if isinstance(val, (int, float)):
        h = int(val)
        if h >= 24:
          return _dt.time(23, 59)
        if h < 0:
          h = 0
        return _dt.time(h, 0)
      return _dt.time(0, 0)

    def norm_daytype(s: str) -> str:
      s = s.strip().lower()
      if s in ("weekday", "weekdays"):
        return "weekday"
      if s in ("weekend", "weekends"):
        return "weekend"
      if s in ("holiday", "holidays"):
        return "holiday"
      return "weekday"

    # Unwrap
    periods_payload = payload
    if isinstance(payload, dict):
      if "timeOfUse" in payload and isinstance(payload["timeOfUse"], dict):
        periods_payload = payload["timeOfUse"].get("periods", [])
      elif "periods" in payload:
        periods_payload = payload["periods"]

    result: List[RatePeriod] = []
    if not isinstance(periods_payload, list):
      return result

    for p in periods_payload:
      name = p.get("name") or p.get("label") or "tou"
      rate_cents = p.get("rateCentsPerKWh") or p.get("rate_cents_per_kwh") or p.get("rate") or 0.0
      start = p.get("start") or p.get("startHour") or 0
      end = p.get("end") or p.get("endHour") or 24
      start_time = parse_time(start)
      end_time = parse_time(end)
      day_types_raw = p.get("dayTypes") or p.get("day_types") or ["weekday", "weekend"]
      day_types = []
      from .tariff_policy_ontology import DayType

      for d in day_types_raw:
        try:
          day_types.append(DayType(norm_daytype(str(d))))
        except Exception:
          day_types.append(DayType.WEEKDAY)
      result.append(
        RatePeriod(
          name=str(name),
          start_time=start_time,
          end_time=end_time,
          rate_cents_per_kwh=float(rate_cents),
          day_types=day_types,
        )
      )
    return result

  def enrich_tariff_schedule_with_tou(self, schedule: TariffSchedule, tou_periods: List[RatePeriod]) -> TariffSchedule:
    if not tou_periods:
      return schedule
    schedule.rate_type = RateType.TOU
    schedule.tou_periods = tou_periods
    return schedule
