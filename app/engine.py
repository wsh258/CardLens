"""Decimal fee engine. Never let a missing rate participate in ranking."""

from datetime import date, datetime, timezone
from decimal import Decimal as D, ROUND_HALF_UP
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from .rates import CCY, convert, latest
from .catalog import CARDS, OFFERS
from .sheet import sheet_rates

Money = Annotated[D, Field(ge=0, le=100000000, decimal_places=8, allow_inf_nan=False)]
Pct = Annotated[D, Field(ge=0, le=100, decimal_places=6, allow_inf_nan=False)]
Z = D(0)
SCENES = ("ai", "daily", "japan", "uk", "travel", "shop", "games", "other")


def fmt(x, n=6):
    if x is None:
        return None
    d = x.quantize(D(1).scaleb(-n), rounding=ROUND_HALF_UP)
    if not d:
        return "0"
    return format(d, "f").rstrip("0").rstrip(".") if n else str(d)


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Spend(Strict):
    amount: Money = Field(gt=0)
    currency: str = "USD"
    source: str = "USD"
    scene: str = "other"
    cards: list[str] = Field(default_factory=list, max_length=len(CARDS))
    funding: Literal["balance", "USDC", "USDT", "quoted"] = "balance"
    chain: Literal["Solana", "Ethereum", "Base", "Arbitrum", "Tron", "Polygon"] = (
        "Solana"
    )
    gas: Money | None = None
    topup_pct: Pct | None = None
    conversion_pct: Pct | None = None
    # Explicit terms for an individual card only, never shared across a shortlist.
    quote_fx: Pct | None = None
    # Accepted for previous clients only. Personal pricing is automatic.
    infini_confirm: bool = Field(default=False, exclude=True, deprecated=True)
    ai_direct: bool = False
    ai_used: D = Field(default=Z, ge=0, le=10, decimal_places=8, allow_inf_nan=False)
    monthly: Money = Field(default=D("500"), gt=0)
    previous: Money = Z
    tier: Literal["standard", "premium", "private"] = "standard"
    rewards: bool = False
    new: bool = False
    plasma_activation: Literal["unknown", "balance", "fee"] = "unknown"
    kast_issuance: Literal["unknown", "0", "2"] = "unknown"
    etherfi_issuance: Literal["unknown", "0", "10"] = "unknown"
    welcome: bool = False
    mcc: str = Field(default="", pattern=r"^([0-9]{4})?$")

    @field_validator("currency", "source")
    @classmethod
    def known_currency(cls, v):
        if v not in CCY:
            raise ValueError("Unsupported currency")
        return v

    @model_validator(mode="after")
    def valid(self):
        if self.scene not in SCENES or any(k not in CARDS for k in self.cards):
            raise ValueError("Unknown scene or edition")
        if self.ai_direct and self.scene != "ai":
            raise ValueError("Direct subscription billing requires the AI scenario")
        if self.quote_fx is not None and len(self.cards) != 1:
            raise ValueError("Apply one FX quote to one card only")
        if self.funding == "quoted" and (
            self.conversion_pct is None or self.topup_pct is None or self.gas is None
        ):
            raise ValueError("Enter all quoted funding costs")
        if self.funding in ("USDC", "USDT") and self.source != "USD":
            raise ValueError("Use USD equivalent for stablecoin inputs")
        return self


def get_card_rewards(
    key,
    scene,
    amount,
    prior,
    tier,
    *,
    ai_direct=False,
    ai_used=Z,
    currency="USD",
    new=False,
):
    """Reward value at credit. The caller must opt in to merchant eligibility."""

    def eligible(cap):
        return max(Z, min(amount, D(cap) - prior))

    if key == "kast":
        cap, pct, _ = KAST[tier]
        return eligible(cap) * D(pct) / 100
    if key in ("jupiter", "jupiter-dcs"):
        # Base tier. The $100 monthly reward cap is shared across the Global ID.
        return eligible(5000) * D(".02")
    if key == "bybit":
        return amount * D(".01")
    if key == "hyperbeat":
        return amount * D(".002")
    if key == "etherfi":
        # All currencies draw on the same monthly qualifying spend counter.
        eur = currency in ("EUR", "CHF")
        first, second = (800, 1500) if eur else (2000, 3000)
        day = datetime.now(timezone.utc).date()
        rate = D(".03")
        if day >= date(2027, 2, 8) and not new:
            rate = D(".02")  # Existing member, ordinary purchase
        return (
            eligible(first) * rate
            + (eligible(second) - eligible(first)) * D(".01")
            + (amount - eligible(second)) * D(".001" if eur else ".005")
        )
    if key == "plasma":
        return eligible(500) * D(".01") + (amount - eligible(500)) * D(".001")
    if key == "solid":
        # The monthly band and the later per-purchase ceiling are independent.
        day = datetime.now(timezone.utc).date()
        basis = min(amount, D(500)) if day >= date(2026, 12, 26) else amount
        return basis * D(".01") + min(basis, eligible(500)) * D(".02")
    if key in ("infini", "infini-pro"):
        if scene != "ai":
            return amount * D(".015")
        if ai_direct and key == "infini":
            return min(amount * D(".30"), D(10) - ai_used)
        return None
    if key == "ethena":
        return (
            (eligible(2500) * D(".04") + (eligible(4000) - eligible(2500)) * D(".01"))
            if amount >= 1
            else Z
        )
    if key == "cashi":
        if scene == "ai" and ai_direct:
            return amount * D(".03")
        if scene == "shop":
            return eligible(500) * D(".02")
        if scene == "travel":
            return eligible(2000) * D(".01") if amount <= 2000 else Z
        return None
    if key.startswith("krak"):
        return Z
    return None


KAST = {
    "standard": (2000, "1.5", 0),
    "premium": (10000, "2", 1000),
    "private": (40000, "3", 10000),
}


def fee_for_funding(q, card, settled):
    if q.funding == "balance":
        return Z, Z, Z, None
    if q.gas is None:
        return None, None, None, "gas"
    if q.funding == "quoted":
        swap = settled * q.conversion_pct / 100
        return (settled + swap) * q.topup_pct / 100, swap, q.gas, None
    key = card["id"]
    if key.startswith("jupiter") and q.chain == "Solana":
        if settled < 3:
            return None, None, q.gas, "minimum"
        if key == "jupiter-dcs" and q.funding == "USDT":
            return Z, None, q.gas, "dcsSwap"
        # Values are in pre-acquired USD equivalent. No token market pricing.
        return Z, Z, q.gas, None
    if key == "kast" and not (
        (q.chain == "Tron" and q.funding != "USDT")
        or (q.chain == "Base" and q.funding != "USDC")
    ):
        return Z, Z, q.gas, None
    return None, None, q.gas, "route"


def calculate_spending_cost(q, card, fx):
    key = card["id"]
    usd = lambda v: convert(v, "USD", q.source, fx)
    base = convert(q.amount, q.currency, q.source, fx)
    basis = convert(q.amount, q.currency, "USD", fx)
    cross = card["settlement"] != q.currency
    missing = []
    flags = []

    def unknown(why):
        missing.append(why)
        return None

    def literal(v):
        return D(v) if v is not None else None

    if key == "infini-pro" and q.ai_direct:
        missing.append("unsupportedAI")
    if q.new and card["status"] == "paused":
        missing.append("paused")
    if card.get("condition"):
        missing.append(card["condition"])
    elif not card["settlement"] or card["purchase"] is None:
        missing.append(
            {"wirex": "account", "startale": "ceilings"}.get(key, "schedule")
        )
    if fx.get("stale") and (cross or q.source != q.currency):
        missing.append("stale")
    if (
        datetime.now(timezone.utc).date() - date.fromisoformat(card["checked"])
    ).days > 45:
        missing.append("age")
    if key == "cashi" and basis + q.previous > 20000:
        missing.append("limit")
    if key == "bybit" and convert(basis + q.previous, "USD", "EUR", fx) > 10000:
        missing.append("limit")
    if key == "jupiter-dcs" and basis > 50000:
        missing.append("limit")
    if key == "gate-ai" and (basis > 25000 or basis + q.previous > 1000000):
        missing.append("limit")
    if key == "hyperbeat" and basis + q.previous > 100000:
        missing.append("limit")
    percent = literal(card["fx"]) if cross else Z
    if key == "etherfi" and q.currency == "EUR":
        # Once funding priority matters we need an explicit all-in quote.
        percent = Z if datetime.now(timezone.utc).date() < date(2027, 1, 8) else None
    if cross and q.quote_fx is not None:
        percent = q.quote_fx
        flags.append("override")
    if cross and percent is None and card["settlement"]:
        unknown("fx")
    fx_fee = base * percent / 100 if percent is not None else None
    if (
        key == "solid"
        and q.quote_fx is None
        and basis * (percent or Z) / 100 < D(".01")
    ):
        fx_fee = Z
    purchase = (
        base * D(card["purchase"]) / 100 if card["purchase"] is not None else None
    )
    if card.get("perPurchaseUSD"):
        purchase += usd(D(card["perPurchaseUSD"]))
    small = usd(D(".10")) if key == "kast" and cross and basis < 25 else Z
    member = Z
    if key == "kast":
        member = usd(D(KAST[q.tier][2]) / 12 * min(D(1), basis / q.monthly))
        if q.tier != "standard":
            flags.append("allocated")
    elif card["annual"] is None and card["monthly"] is None:
        member = (
            None
            if key in ("wirex", "startale") or card.get("condition")
            else unknown("membership")
        )
    # Yearly and monthly prices are alternative schedules for the modeled editions.
    elif card["annual"] or card["monthly"]:
        monthly = (
            D(card["monthly"])
            if card["monthly"] is not None
            else D(card["annual"]) / 12
        )
        member = usd(monthly * min(D(1), basis / q.monthly))
    opening = Z
    credit = Z
    if q.new and card["status"] == "paused":
        opening = None
    elif q.new:
        activation = card.get("activation", card["virtual"])
        if key == "plasma":
            activation = {"balance": "0", "fee": "10"}.get(q.plasma_activation)
        if key == "kast" and q.tier == "standard" and q.kast_issuance != "unknown":
            activation = q.kast_issuance
        if key == "etherfi" and q.etherfi_issuance != "unknown":
            activation = q.etherfi_issuance
        if activation is None or not card["settlement"]:
            opening = unknown("opening")
        else:
            opening = convert(D(activation), card["settlement"], q.source, fx)
        if q.welcome and key == "cashi":
            credit = usd(min(D(5), basis))
            flags.append("credit")
        elif q.welcome:
            flags.append("noWelcome")
    excluded = q.mcc in {
        "6010",
        "6011",
        "6051",
        "4829",
        "7995",
        "6540",
        "6211",
        "6300",
        "9311",
    }
    reward = Z
    if q.rewards:
        if excluded:
            flags.append("mcc")
        else:
            earned = get_card_rewards(
                key,
                q.scene,
                basis,
                q.previous,
                q.tier,
                ai_direct=q.ai_direct,
                ai_used=q.ai_used,
                currency=q.currency,
                new=q.new,
            )
            if earned is None:
                if "unsupportedAI" in missing:
                    reward = None
                elif q.scene == "ai" and key in ("infini", "infini-pro", "cashi"):
                    reward = unknown("billing")
                else:
                    reward = unknown("reward")
            else:
                reward = usd(earned)
                if (
                    key
                    in (
                        "cashi",
                        "ethena",
                        "solid",
                        "jupiter",
                        "jupiter-dcs",
                        "bybit",
                        "plasma",
                        "etherfi",
                        "hyperbeat",
                    )
                    and earned
                ):
                    flags.append("noncash")
    total = None
    deposit = swap = gas = None
    if purchase is not None and fx_fee is not None:
        deposit, swap, gas, err = fee_for_funding(
            q, card, base + purchase + fx_fee + small
        )
        if err:
            missing.append(err)
        if q.funding == "quoted":
            flags.append("custom")
    parts = {
        "base": base,
        "fx": fx_fee,
        "purchase": purchase,
        "small": small,
        "deposit": deposit,
        "conversion": swap,
        "gas": gas,
        "membership": member,
        "opening": opening,
    }
    if not [x for x in missing if x != "reward"] and all(
        v is not None for v in parts.values()
    ):
        total = sum(parts.values())
    net = total - reward - credit if total is not None and reward is not None else None
    regular = net - opening + credit if net is not None else None
    band = None
    if card.get("fxRange") and cross and percent is None:
        band = [fmt(base * D(x) / 100 + small) for x in card["fxRange"]]
    return dict(
        id=key,
        parts={k: fmt(v, 8) for k, v in parts.items()},
        missing=missing,
        flags=flags,
        gross=fmt(total, 8),
        cashback=fmt(reward, 8),
        welcome=fmt(credit, 8),
        net=fmt(net, 8),
        ongoing=fmt(regular, 8),
        rate=fmt(net / q.amount, 10) if net is not None else None,
        reference=fmt(base / q.amount, 10),
        loss=fmt(net - base, 8) if net is not None else None,
        pct=fmt((net - base) * 100 / base) if net is not None else None,
        fxBand=band,
        sheetRates=sheet_rates(card, q.currency, q.amount, missing),
        rank=None,
        _order=net,
    )


def compare_cards(q, fx=None):
    fx = fx or latest()
    rows = [
        calculate_spending_cost(q, CARDS[k], fx)
        for k in dict.fromkeys(q.cards or CARDS)
    ]
    rows.sort(key=lambda r: (r["_order"] is None, r["_order"] or Z, r["id"]))
    last = None
    rank = None
    for i, row in enumerate(rows):
        val = row.pop("_order")
        # Compare the same unrounded amounts in the browser, even for close ties.
        row["exactNet"] = format(val or Z, "f") if val is not None else None
        if val is not None:
            if val != last:
                rank = i + 1
            row["rank"] = rank
            last = val
    return dict(
        rows=rows,
        best=[r["id"] for r in rows if r["rank"] == 1],
        query=q.model_dump(mode="json"),
        fx=fx,
    )


def offers_today(day=None):
    today = (day or datetime.now(timezone.utc).date()).isoformat()
    return [
        {
            **r,
            "status": "expired"
            if r["expires"] and r["expires"] < today
            else "listed"
            if r["expires"]
            else "undated",
        }
        for r in OFFERS
    ]
