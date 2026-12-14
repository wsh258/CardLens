"""Synthetic conversations. Never connect to a mailbox or ping the event."""

from uuid import uuid4
import asyncio
from datetime import datetime, timezone
import time
import pytest
from uagents_core.contrib.protocols.chat import (
    ChatMessage,
    ChatAcknowledgement,
    TextContent,
)
from app.advisor import advise, parse_intent
from app.fetch_agent import event_payload, receive
from app.rates import latest


def test_advisor_reports_edition_specific_terms():
    text = advise("Infini Lite 和 Infini Pro 的换汇费？")["message"]
    assert "FX 3%" in text and "FX 1%" in text and "冲突" not in text
    assert "0.5–1.75%" in advise("KAST 外汇费")["message"]
    assert "≈1%" in advise("Ethena 外汇费")["message"]


def test_ai_direct_eligibility():
    result = advise("Infini 和 Cashi 的 ChatGPT 官网月费 20 美元，含返现")["estimate"]
    assert result["query"]["ai_direct"]
    rows = {r["id"]: r for r in result["rows"]}
    assert rows["infini"]["net"] == "14" and rows["cashi"]["net"] == "19.4"
    assert rows["infini-pro"]["missing"] == ["unsupportedAI"]


@pytest.mark.parametrize(
    "text,currency,amount,scene",
    [
        ("Compare 12,000 JPY with Jupiter and Bybit", "JPY", "12000", "japan"),
        ("我每个月消费 100 美元订阅 AI 服务，哪张卡成本最低？", "USD", "100", "ai"),
        ("100人民币日常消费", "CNY", "100", "daily"),
        ("300 日元", "JPY", "300", "japan"),
        ("英国消费 20 英镑", "GBP", "20", "uk"),
        ("欧洲旅行花费 300 欧元", "EUR", "300", "travel"),
        ("150 港币网购", "HKD", "150", "shop"),
        ("新加坡 20 新币", "SGD", "20", "other"),
        ("菲律宾 500 PHP", "PHP", "500", "other"),
        ("150 MXN games", "MXN", "150", "games"),
        ("Pay £40 for a flight", "GBP", "40", "travel"),
        ("Steam 99.95 USD", "USD", "99.95", "games"),
        ("Subscription $20", "USD", "20", "ai"),
        ("€77 hotel", "EUR", "77", "travel"),
        ("花 20 元", "CNY", "20", "other"),
        ("amazon SGD 210", "SGD", "210", "shop"),
        ("pulsar 500 CNY", "CNY", "500", "daily"),
        ("JPY1200 Japan", "JPY", "1200", "japan"),
        ("12000 yen for a hotel", "JPY", "12000", "travel"),
        ("KAST 25 美元 含返现", "USD", "25", "other"),
        ("Travel to London for 234.56 GBP", "GBP", "234.56", "travel"),
        ("Cashi 网购 100 美元 算上返现", "USD", "100", "shop"),
    ],
)
def test_examples(text, currency, amount, scene):
    fx = {**latest(), "stale": False}
    r = advise(text, fx=fx)
    assert (r["plan"]["currency"], r["plan"]["amount"], r["plan"]["scene"]) == (
        currency,
        amount,
        scene,
    )
    assert "calculate_spending_cost" in r["tools"] and r["estimate"]["rows"]
    assert r["sources"] and r["sources"][-1] == fx["source"]
    assert r["model"] is None


@pytest.mark.parametrize(
    "text,intent",
    [
        ("我持有 USDC，应该通过哪条链充值？", "funding"),
        ("每个月消费 500 美元，购买会员是否值得？", "membership"),
        ("Jupiter 和 Infini Lite 消费人民币哪个更划算？", "details"),
        ("哪些卡适合在日本旅行时使用？", "compare"),
        ("Cashi 新用户福利", "offers"),
        ("KAST membership worth it?", "membership"),
        ("Jupiter vs Cashi", "details"),
        ("Which network for USDT?", "funding"),
    ],
)
def test_more(text, intent):
    r = advise(text)
    assert r["plan"]["task"] == intent
    assert r["message"] and r["sources"]


def test_model_guard():
    plan = parse_intent(
        "每月消费500美元会员值得吗", {"task": "compare", "scene": "games"}
    )
    assert plan["task"] == "membership" and plan["scene"] == "other"
    assert "80.83" in advise("每月消费500美元会员值得吗")["message"]
    assert advise("¥500")["estimate"] is None
    assert advise("KAST Pengu 20 USD")["estimate"] is None
    with pytest.raises(ValueError):
        advise("cvv 555")


def test_hash():
    p = event_payload("test", "fake", "synthetic sender")
    assert len(p["hashed_person_id"]) == 26 and "synthetic" not in str(p)
    assert p != event_payload("test2", "fake", "synthetic sender")


class Fake:
    def __init__(self):
        self.sent = []

    async def send(self, who, msg):
        self.sent.append(msg)


def test_acp():
    ctx = Fake()
    message = ChatMessage(
        timestamp=datetime.now(timezone.utc),
        msg_id=uuid4(),
        content=[TextContent(type="text", text="Compare 10 USD on Jupiter")],
    )
    asyncio.run(receive(ctx, "synthetic", message))
    assert isinstance(ctx.sent[0], ChatAcknowledgement)
    assert ctx.sent[0].acknowledged_msg_id == message.msg_id
    assert "CardLens" in ctx.sent[1].content[0].text
    asyncio.run(
        receive(
            ctx, "synthetic", message, worker=lambda _: time.sleep(0.04), deadline=0.01
        )
    )
    assert "timed out" in ctx.sent[-1].content[0].text
    message.content = []
    asyncio.run(receive(ctx, "synthetic", message))
    assert len(ctx.sent) == 5


@pytest.mark.parametrize(
    "alias", ["@cardlens", "@CardLens", "@" + "agent1q" + "a" * 58]
)
def test_asi_routing_and_privacy(monkeypatch, alias):
    monkeypatch.setenv("AGENT_ADDRESS", "agent1q" + "a" * 58)
    ctx = Fake()
    prompt = "Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One."
    calls = []

    def run(text):
        message = ChatMessage(
            timestamp=datetime.now(timezone.utc),
            msg_id=uuid4(),
            content=[TextContent(type="text", text=text)],
        )
        asyncio.run(
            receive(ctx, "test", message, worker=lambda q: calls.append(q) or "ok")
        )
        return ctx.sent[-1].content[0].text

    assert run(alias + "  " + prompt) == "ok"
    assert calls == [prompt]
    for unsafe in (
        alias + " fake@example.invalid",
        alias + ".other " + prompt,
        alias + " CVV 123",
        alias + " @another-agent " + prompt,
        prompt + " " + alias,
        alias + " " + "x " * 181,
        alias,
    ):
        assert "No private data" in run(unsafe)
    assert calls == [prompt]


@pytest.mark.parametrize(
    "tail",
    [
        "with rewards",
        "including cashback",
        "AFTER CASH BACK",
        "include rewards",
        "算上返现",
        "含返现",
        "计入奖励",
    ],
)
def test_explicit_reward_intent(tail):
    assert parse_intent("20 USD " + tail)["rewards"]


@pytest.mark.parametrize(
    "tail",
    [
        "without rewards",
        "exclude cashback",
        "don't include rewards",
        "do not include rewards",
        "with rewards or without rewards",
        "不含返现",
        "不算上返现",
        "不计入奖励",
        "Rewards",
        "",
    ],
)
def test_default_and_excluded_rewards(tail):
    assert not parse_intent("20 USD " + tail)["rewards"]


def test_live_direct_monthly_prompt():
    result = advise(
        "Compare 20 USD for a direct monthly ChatGPT subscription with rewards on Infini and Bybit EU."
    )
    assert result["plan"]["rewards"] is True
    ranks = {row["id"]: row for row in result["estimate"]["rows"]}
    assert ranks["infini"]["net"] == "14"
    assert ranks["infini"]["cashback"] == "6"
    assert ranks["infini-pro"]["rank"] is None
    assert "Rewards excluded" not in result["message"]
