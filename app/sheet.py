"""Keep the comparison sheet's combined costs separate from issuer FX and ranks."""

from decimal import Decimal as D
import re

GROUPS = (("USD", "usd"), ("CNY/JPY", "cnyJpy"), ("EUR/GBP", "eurGbp"))
GROUP_BY_CC = {cc: key for names, key in GROUPS for cc in names.split("/")}
# Only the cost column may be applied to a purchase. Never infer an entitlement
# from a net gain, add the issuer FX fee again, or assume an unknown spread is 0.
COST = re.compile(
    r"(?:欧/英MC |原生EUR |原生 |法币 |EUR余额 |实测点差)?"
    r"(?P<bound>>=|~)?(?P<lo>\d+(?:\.\d+)?)%"
    r"(?:~(?P<hi>\d+(?:\.\d+)?)%)?"
    r"(?:交易费|充值|转换| ?\(Visa\)|\(含?币转\)|\(充值\+FX\))?"
)
STOP = {"stale", "age", "limit", "unsupportedAI", "paused", "minimum"}


def edition_pair(ref, key, edition):
    values = ref[key]
    if ref["row"] == 29 and key != "usd":
        program = {"jupiter": "Rain ", "jupiter-dcs": "DCS "}[edition]
        return [
            next(v.removeprefix(program) for v in cell.split(" / ") if v.startswith(program))
            for cell in values
        ]
    return values


def _totals(cost, amount, currency):
    """Purchase-currency equivalent before rewards, using the sheet on its own."""
    if cost == "0%+$0.5/笔" and currency == "USD":
        return [format(amount + D("0.5"), "f")]
    match = COST.fullmatch(cost)
    if not match:
        return []
    ends = [match["lo"], match["hi"]]
    return [format(amount * (100 + D(x)) / 100, "f") for x in ends if x is not None]


def sheet_rates(card, currency, amount, missing=()):
    key = GROUP_BY_CC.get(currency)
    if not key:
        return []
    entries = []
    for ref in card.get("references", ()):
        cost, gain = edition_pair(ref, key, card["id"])
        totals = [] if STOP.intersection(missing) else _totals(cost, amount, currency)
        entries.append(
            dict(row=ref["row"], alias=ref["alias"], cost=cost, gain=gain,
                 beforeRewards=totals, lowerBound=cost.startswith(">="))
        )
    return entries


def sheet_text(card, currency, zh, amount=None, missing=()):
    if not card["references"] or (currency and currency not in GROUP_BY_CC):
        return ""
    parts = []
    for ref in card["references"]:
        values = []
        for names, key in GROUPS:
            if currency and GROUP_BY_CC[currency] != key:
                continue
            cost, gain = edition_pair(ref, key, card["id"])
            if not zh:
                cost, gain = (_english(x) for x in (cost, gain))
            desc = f"{currency or names} 汇损 {cost}，净收益 {gain}" if zh else (
                f"{currency or names} cost {cost}, net gain {gain}"
            )
            values.append(desc)
        if amount is None:
            values.append(("入门返现 " if zh else "entry rewards ") + ref["entry"][int(zh)])
        alias = (ref["alias"] + " ") if len(card["references"]) > 1 else ""
        parts.append(alias + " · ".join(values))
    if amount is not None:
        sample = sheet_rates(card, currency, amount, missing)[0]
        if sample["beforeRewards"]:
            totals = "–".join(f"{D(v):,.2f}" for v in sample["beforeRewards"])
            sign = "≥" if sample["lowerBound"] else "≈"
            parts.append(("返现前合计 " if zh else "before rewards ") + sign + totals + " " + currency)
    return ("整理表估算 · " if zh else "Sheet estimate · ") + " / ".join(parts)


def _english(value):
    for source, target in (
        ("法币", "Fiat "), ("原生", "Native "), ("欧/英", "EEA/UK "),
        ("实测点差", "Observed spread "), ("币转", "conversion"), ("含", "incl. "),
        ("充值", " load"), ("交易费", " spend fee"), ("负收益", "negative"),
        ("/笔", " each"), ("存", "hold "), ("指定", "Eligible "), ("日常", "regular"),
        ("转换", " conversion"), ("余额", " balance"),
    ):
        value = value.replace(source, target)
    return value
