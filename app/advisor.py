"""Natural-language router with source-bound answers and deterministic amounts."""

import re
from decimal import Decimal as D
from .provider import classify
from .engine import Spend, compare_cards, fmt, get_card_rewards, KAST, offers_today
from .catalog import CARDS
from .sheet import sheet_text
from .rates import latest

LANGS = {
    "USD": r"usd(?![ct])|美元|美金|美刀|dollars?|\$",
    "CNY": r"cny|rmb|人民币|元人民币|yuan|中国|￥",
    "JPY": r"jpy|日元|日圆|日币|日本|japan|tokyo|yen|东京",
    "EUR": r"eur|欧元|欧洲|€",
    "GBP": r"gbp|英镑|英国|london|£",
    "HKD": r"hkd|港币|港元|hong kong|香港",
    "SGD": r"sgd|新币|新加坡|新元|singapore",
    "PHP": r"php|比索菲律宾|菲律宾|₱|peso[s]? filipinos",
    "MXN": r"mxn|墨西哥|mexic",
}
SCENES = {
    "ai": r"\bai\b|ai订阅|ai 服务|chatgpt|claude|subscription|订阅",
    "shop": "online|跨境电商|网购|amazon|shopping",
    "games": "game|游戏|steam",
    "travel": "travel|旅行|旅游|hotel|酒店|flight|欧洲",
    "japan": "japan|日本|日元|jpy",
    "uk": "london|英国|英镑|gbp",
    "daily": "人民币|cny|日常|daily",
}

# A currency by the purchase amount takes precedence over a place name.
UNITS = {
    "HKD": r"hkd|港币|港元",
    "SGD": r"sgd|新币|新加坡元|新元",
    "MXN": r"mxn",
    "PHP": r"php|菲律宾比索|pesos? filipinos",
    "JPY": r"jpy|日元|日圆|日币|yen",
    "CNY": r"cny|rmb|人民币|元人民币|yuan|￥",
    "GBP": r"gbp|英镑|£",
    "EUR": r"eur|欧元|€",
    "USD": r"usd(?![ct])|美元|美金|美刀|dollars?|\$",
}


def purchase_unit(text):
    number = r"\d+(?:\.\d+)?"
    for code, tokens in UNITS.items():
        word = rf"(?<![a-z])(?:{tokens})(?![a-z])"
        if re.search(rf"(?:{number}\s*{word}|{word}\s*{number})", text):
            return code
    return None


def bin_query(text):
    match = re.search(
        r"(?:\bbin\s*[:#：-]?\s*|卡段\s*|卡头\s*|^\s*)(\d{6}(?:\d{2})?)(?!\d)",
        text,
        re.I,
    )
    if match and (
        match[0].strip().isdigit()
        and re.search(r"[a-z$¥￥€£]|日元|美元|人民币|元", text, re.I)
    ):
        return None
    return match[1] if match else None


def search_cards(text):
    t = text.lower()
    prefix = bin_query(t)
    if prefix:
        return [
            k
            for k, c in CARDS.items()
            if any(
                v.startswith(prefix)
                for v in re.findall(
                    r"(?<!\d)\d{6}(?:\d{2})?(?!\d)", c.get("channel", [""])[0]
                )
            )
        ]
    keys = []
    if re.search(r"jupiter|木星|jup\b", t):
        keys += (
            ["jupiter-dcs"]
            if "dcs" in t and "rain" not in t
            else ["jupiter"]
            if "rain" in t and "dcs" not in t
            else ["jupiter", "jupiter-dcs"]
        )
    if re.search("krak|海妖", t):
        keys += (
            ["krak-uk"]
            if re.search(r"\buk\b|英国", t)
            else ["krak"]
            if "eea" in t
            else ["krak", "krak-uk"]
        )
    if "infini" in t:
        lite = "lite" in t
        pro = bool(re.search(r"\bpro\b|infini\s*pro", t))
        if lite or not pro:
            keys.append("infini")
        if pro or not lite:
            keys.append("infini-pro")
    for k in [
        "ethena",
        "cashi",
        "kast",
        "plasma",
        "solid",
        "wirex",
        "startale",
    ]:
        if k in t:
            keys.append(k)
    if "pulsar" in t:
        keys += ["pulsar", "pulsar-eur"]
    if "bybit" in t:
        intl = re.search(
            r"bybit\s*(?:card\s*)?(?:international|intl|australia|国际|澳洲)|国际版?\s*bybit",
            t,
        )
        if not intl or re.search(r"bybit\s*(?:eu|欧)", t):
            keys.append("bybit")
        if intl:
            keys.append("bybit-intl")
    for key, pattern in {
        "etherfi": r"ether[. ]?fi",
        "elios": "elios",
        "lava": r"(?<![a-z])lava(?![a-z])",
        "kem": r"(?<![a-z])kem(?![a-z])",
        "musewallet": "muse ?wallet",
        "roogoo": "roogoo|乐享",
        "biyapay": "biya ?pay|速捷",
        "redotpay": "redot ?pay",
        "coca": r"(?<![a-z])coca(?![a-z])",
        "dtcpay": "dtc ?pay",
        "hyperbeat": "hyperbeat",
    }.items():
        if re.search(pattern, t):
            keys.append(key)
    for family, choices in [
        (
            r"bitget|蓝卡",
            {
                "bitget-wallet": r"wallet|钱包|蓝卡",
                "bitget-visa": r"bitget\s*(visa|exchange|交易所)|旧卡",
            },
        ),
        (
            r"gate(?![a-z])",
            {
                "gate-ai": r"gate\s*(ai|elite)|ai elite",
                "gate-visa": r"gate\s*(visa|eea|欧)",
            },
        ),
        (
            r"payfun|流光|黑曜",
            {"payfun-glow": r"glow|流光", "payfun-obsidian": r"obsidian|黑曜"},
        ),
    ]:
        if re.search(family, t):
            keys += [k for k, regex in choices.items() if re.search(regex, t)] or list(
                choices
            )
    return list(dict.fromkeys(keys))


def sensitive(s):
    return bool(
        re.search(
            r"(?:\d[ -]?){12,}|https?://|www\.|@|\b(?:cvv|cvc|password|pin|seed phrase|private key)\b|助记词|私钥|银行卡号|[A-Za-z0-9_]{28,}",
            s,
            re.I,
        )
    )


def wants_rewards(text):
    # An exclusion wins if a single request mentions both choices.
    if re.search(
        r"\b(?:without|before|exclude|excluding|ignore|ignoring|no|(?:do not|don't|never|not) (?:include|count|apply|including))\s+(?:(?:any|the|card|eligible)\s+)?(?:rewards?|cash\s*back)\b"
        r"|(?:不(?:要|用)?(?:含|计入?|算上?|包含|考虑|扣除?|加上)?|忽略|排除)(?:全部|任何)?(?:返现|返还|奖励)",
        text,
        re.I,
    ):
        return False
    return bool(
        re.search(
            r"\b(?:with|include|including|after|count|apply)\s+(?:(?:any|the|card|eligible)\s+)?(?:cash\s*back|rewards?)\b"
            r"|(?:含|算上|计入|考虑|加上|扣除)(?:返现|返还|奖励)|返现后",
            text,
            re.I,
        )
    )


def parse_intent(text, ai=None):
    t = text.lower().replace(",", "")
    names = search_cards(t)
    curr = purchase_unit(t) or next(
        (
            k
            for k in ["HKD", "SGD", "MXN", "PHP", "JPY", "CNY", "GBP", "EUR", "USD"]
            if re.search(LANGS[k], t)
        ),
        None,
    )
    if not curr and re.search(r"\d\s*元(?![a-z])", t):
        curr = "CNY"
    scene = next((k for k, pat in SCENES.items() if re.search(pat, t)), None)
    n = re.search(
        r"(?<![\w.])(?:\d+(?:\.\d+)?)|(?<=[\u4e00-\u9fff])\d+(?:\.\d+)?|(?<=(?:usd|cny|hkd|gbp|jpy|eur|sgd|php|mxn))\d+(?:\.\d+)?",
        t,
    )
    amount = n.group() if n else None
    if re.search(r"[-−]\s*\d|\d+\.\d+\.\d+|\d+\s*%", t):
        amount = None
    if re.search(r"会员|升级|worth|membership|break.even", t):
        task = "membership"
    elif re.search(r"充值|链|funding|usdc|usdt|deposit|top.up|blockchain", t):
        task = "funding"
    elif re.search("福利|开卡奖励|welcome|offers|promotion|新用户|新人|新户|邀请", t):
        task = "offers"
    elif n:
        task = "compare"
    elif names:
        task = "details"
    elif scene:
        task = "compare"
    else:
        task = (ai or {}).get("task", "compare")
    if (
        ai
        and not scene
        and task == "compare"
        and not re.search("cashback|reward|返现", t)
    ):
        scene = ai["scene"]
    if task != "compare":
        scene = "other"
    return dict(
        task=task,
        scene=scene or "other",
        amount=amount,
        currency=curr,
        cards=names,
        rewards=wants_rewards(t),
        zh=bool(re.search(r"[\u4e00-\u9fff]", t)),
    )


def label(k):
    c = CARDS[k]
    return c["name"] + " · " + c["edition"]


def fx_description(card, zh):
    if card["fx"] is not None:
        return card["fx"] + "%"
    if card.get("fxRange"):
        return "–".join(card["fxRange"]) + "%"
    if card.get("fxApprox"):
        return "≈" + card["fxApprox"] + "%"
    return "按账户报价" if zh else "account quote"


def get_verified_sources(keys):
    return list(dict.fromkeys(url for k in keys for url in CARDS[k]["sources"][:2]))[:6]


def advise(text, lang=None, fx=None):
    if sensitive(text):
        raise ValueError("Remove personal or secret information")
    lookup = bin_query(text)
    model = None if lookup else classify(text)
    args = parse_intent(text, model)
    zh = lang == "zh" if lang else args["zh"]

    def tr(en, cn):
        return cn if zh else en

    keys = args["cards"]
    tools = ["search_cards"]

    def answer(msg, ids, estimate=None, extra=None):
        links = get_verified_sources(ids)
        if extra:
            links = list(dict.fromkeys(extra + links))
        if estimate:
            links.append(estimate["fx"]["source"])
        return dict(
            message=msg,
            plan=args,
            model=model,
            sources=links,
            tools=tools + ["get_verified_sources"],
            estimate=estimate,
        )

    amt = args["amount"]
    cc = args["currency"]
    if lookup or re.search(r"\bbin\b|卡段|卡头|发卡通道", text, re.I):
        args.update(task="details", amount=None)
        rows = [
            label(k) + " · " + CARDS[k]["channel"][int(zh)]
            for k in keys
            if CARDS[k].get("channel")
        ]
        return answer(
            (
                "\n".join(rows)
                or tr("No matching public prefix.", "没有匹配的公开卡段。")
            )
            + "\n"
            + tr(
                "Comparison sheet only. A prefix can be shared. Never send a full card number.",
                "卡段来自参考表，可能由多个项目共用。请勿发送完整卡号。",
            ),
            keys,
        )
    if re.search("pengu|企鹅", text, re.I):
        return answer(
            tr(
                "PENGU terms are unverified. Standard KAST fees cannot establish PENGU pricing.",
                "未核实 PENGU 独立条款，不能套用 KAST 标准版。",
            ),
            ["kast"],
        )
    if args["task"] == "funding":
        tools.append("get_card_details")
        ids = keys or ["jupiter", "kast"]
        lines = []
        if any(k.startswith("jupiter") for k in ids):
            lines.append(
                tr(
                    "Jupiter accepts Solana USDC/USDT from $3 with no processing fee. DCS converts USDT at a variable rate. Other networks add at least $0.30 plus gas.",
                    "Jupiter 的 Solana 直充最低 3 美元，USDC 和 USDT 免处理费。DCS 版的 USDT 另按浮动汇率折算。其他网络至少 0.30 美元另加链费。",
                )
            )
        if "kast" in ids:
            lines.append(
                tr(
                    "KAST lists USDC on Solana, Base, Ethereum, Arbitrum and Polygon. Issuer deposit fee is 0%.",
                    "KAST 支持 Solana、Base、Ethereum、Arbitrum 和 Polygon 的 USDC，平台充值费 0%。",
                )
            )
        for k in ids:
            if not k.startswith("jupiter") and k != "kast" and CARDS[k]["deposit"]:
                lines.append(label(k) + " · " + CARDS[k]["deposit"])
        lines.append(
            tr(
                "Confirm the asset and network in your app. I need the sender’s actual network fees to rank routes.",
                "请先在应用核验币种和网络。缺少转出端实际链费，无法判断哪条链总成本最低。",
            )
        )
        return answer(" ".join(lines), ids)
    if args["task"] == "membership":
        tools.extend(["get_card_details", "get_card_rewards"])
        if not amt or cc != "USD" or D(amt) <= 0 or (keys and keys != ["kast"]):
            return answer(
                tr(
                    "For the verified KAST plan comparison, give monthly eligible spend in USD. Other plans need a confirmed fee and cap.",
                    "可比较 KAST 会员，请给出每月合格美元消费。其他计划尚需核实会员费与上限。",
                ),
                keys or ["kast"],
            )
        value = D(amt)
        delta = (
            get_card_rewards("kast", "other", value, D(0), "premium")
            - get_card_rewards("kast", "other", value, D(0), "standard")
            - D(KAST["premium"][2]) / 12
        )
        n = fmt(abs(delta), 2)
        return answer(
            tr(
                f"KAST Premium vs Standard at ${amt}/mo leaves ${n} "
                + ("more" if delta >= 0 else "less")
                + " per month after the $1,000 annual fee. Assumes eligible USD spending only. Break-even is about $5,666.67/month before other benefits.",
                f"以 KAST 为例，每月合资格消费 {amt} 美元，扣除 1,000 美元年费分摊，Premium 比 Standard 每月"
                + ("多得" if delta >= 0 else "少得")
                + f"{n} 美元。只算消费返现，盈亏平衡点约每月 5,666.67 美元。",
            ),
            ["kast"],
        )
    if args["task"] == "offers":
        tools.append("get_card_rewards")
        matched = [
            r
            for r in offers_today()
            if (
                not keys
                or r["card"] in keys
                or (r["card"] == "jupiter" and "jupiter-dcs" in keys)
            )
            and r["status"] != "expired"
        ]
        return answer(
            "\n".join(
                CARDS[r["card"]]["name"] + " · " + r["value"] + " · " + r["terms"][int(zh)]
                for r in matched
            )
            or tr("No verified offer.", "无已核实活动。"),
            keys,
            None,
            [r["source"] for r in matched],
        )
    if not amt or not cc or D(amt) <= 0 or D(amt) > 100000000:
        tools.append("get_card_details")
        ids = keys or (["krak", "bybit", "jupiter"] if cc else [])
        desc = []
        for k in ids:
            c = CARDS[k]
            desc.append(
                label(k) + " · FX " + fx_description(c, zh) + " · " + c["note"][int(zh)]
                + ("\n" + ref if (ref := sheet_text(c, cc, zh)) else "")
            )
        return answer(
            "\n".join(
                desc
                + [
                    tr(
                        "For a ranking, enter a positive amount and currency, e.g. 12000 JPY. ¥ alone is ambiguous.",
                        "比较排名需要正数金额和明确币种，例如 12000 日元。单独的 ¥ 无法区分人民币和日元。",
                    )
                ]
            ),
            ids,
        )
    fx = fx or latest()
    query = Spend(
        amount=amt,
        currency=cc,
        cards=keys,
        scene=args["scene"],
        rewards=args["rewards"],
        ai_direct=bool(
            args["scene"] == "ai"
            and re.search(r"chatgpt|claude", text, re.I)
            and re.search(r"官网|直付|direct", text, re.I)
            and re.search(r"月付|月订阅|月费|monthly", text, re.I)
            and not re.search(
                r"app store|第三方|非官网|年付|annual|indirect", text, re.I
            )
        ),
    )
    tools.extend(
        [
            "get_exchange_rate",
            "calculate_spending_cost",
            "compare_cards",
            "recommend_cards",
        ]
    )
    result = compare_cards(query, fx)
    rows = result["rows"]
    usable = [r for r in rows if r["rank"]]
    unavailable = [r for r in rows if not r["rank"]]
    lines = [
        tr(
            f"{amt} {cc} · pre-funded balances · USD equivalent · {fx['date']} ({fx['mode']})",
            f"{amt} {cc} · 按已备好的结算余额，折算美元 · {fx['date']} ({fx['mode']})",
        )
    ]
    for row in usable[:5]:
        net = fmt(D(row["net"]), 4)
        lines.append(f"#{row['rank']} {label(row['id'])} · USD {net} ({row['pct']}%)")
    if usable:
        lines.append(
            tr(
                "Ranked by net cost. First place includes ties.",
                "按净成本升序，最低价可并列。",
            )
        )
    if unavailable:

        def reason(row):
            c = CARDS[row["id"]]
            if "unsupportedAI" in row["missing"]:
                return tr("ChatGPT and Claude unsupported", "不支持 ChatGPT 和 Claude")
            if "billing" in row["missing"]:
                return tr("subscription billing method needed", "需明确订阅扣款方式")
            if "ceilings" in row["missing"]:
                return tr(
                    "FX and cross-border fees each up to 1.5%",
                    "换汇费和跨境费各最高 1.5%",
                )
            if "account" in row["missing"] or "fx" in row["missing"]:
                return "FX " + fx_description(c, zh)
            if "conversion" in row["missing"]:
                return tr("conversion quote needed", "需查扣币报价")
            if "merchant" in row["missing"]:
                return tr("merchant-specific pricing", "按商户计费")
            if "program" in row["missing"] or "membership" in row["missing"]:
                return tr("check plan pricing", "需核对卡计划")
            if "limit" in row["missing"]:
                return tr("over spend limit", "超出限额")
            if "stale" in row["missing"] or "age" in row["missing"]:
                return tr("stale data", "数据已过期")
            return tr("reward eligibility needed", "需确认返现资格")

        if keys:
            for r in unavailable:
                if ref := sheet_text(CARDS[r["id"]], cc, zh, D(amt), r["missing"]):
                    lines.append(label(r["id"]) + " · " + ref)
        lines.append(
            tr("Outside the ranking", "未参与排名")
            + " · "
            + ", ".join(f"{label(r['id'])} ({reason(r)})" for r in unavailable)
        )
    if not query.rewards:
        lines.append(
            tr(
                "Rewards excluded. Network settlement may differ.",
                "未扣返现。卡组织结算汇率可能不同。",
            )
        )
    else:
        lines.append(
            tr(
                "Assumes eligible purchases and unused caps. Credits and tokens are valued at award.",
                "假设消费合格且返现额度尚未使用。抵扣金与代币按入账价值计。",
            )
        )
    return answer("\n".join(lines), keys or [r["id"] for r in usable[:5]], result)
