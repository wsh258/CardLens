"""Headless Chromium regression tests for our own app. No writes to live reports."""

from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from urllib.parse import urlparse
import os
import json
import re

url = os.getenv("BASE_URL", "http://127.0.0.1:18761").rstrip("/")
target = Path(os.getenv("SCREENSHOTS", ".local/shots"))
target.mkdir(exist_ok=True, parents=True)
with sync_playwright() as driver:
    exe = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    browser = driver.chromium.launch(
        headless=True, executable_path=str(exe) if exe.is_file() else None
    )
    for width, height in [(1440, 1020), (390, 844), (320, 760), (820, 1040)]:
        errors = []
        api_calls = []
        navigations = []
        page = browser.new_page(
            viewport={"width": width, "height": height}, locale="en-US"
        )
        page.set_default_timeout(16000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("framenavigated", lambda frame: navigations.append(frame.url))
        page.on("request", lambda r: api_calls.append(urlparse(r.url).path))
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_selector(".row")
        assert "/api/catalog" not in api_calls and "/api/compare" not in api_calls, (
            api_calls
        )
        expect(page.locator("#results .basis")).to_contain_text("ATM")
        expect(page.locator(".rewardSwitch")).to_have_text("Rewards off")
        expect(page.locator(".row[data-act=row-bybit] .excludedFees")).to_have_text(
            "Excludes ATM · top-up · opening"
        )
        expect(page.locator("[data-act=row-bybit] .fxBasis")).to_contain_text("0.5%")
        expect(page.locator(".row[data-act=row-infini] .fxBasis")).to_contain_text("3%")
        expect(page.locator(".row[data-act=row-infini-pro] .fxBasis")).to_contain_text(
            "1%"
        )
        expect(page.locator(".row[data-act=row-solid] .fxBasis")).to_contain_text(
            "1.5%"
        )
        page.evaluate(
            "Promise.all([...document.images].filter(i => i.loading !== 'lazy').map(i => i.decode()))"
        )
        page.screenshot(path=target / f"home-{width}.png")

        def fits():
            overflow = page.evaluate(
                "document.documentElement.scrollWidth - window.innerWidth"
            )
            assert overflow <= 1, (page.url, width, overflow)
            assert not errors, errors

        fits()
        expect(page.locator(".sheetEstimate")).to_have_count(33)
        payfun = page.locator("[data-act=row-payfun-glow]")
        expect(payfun).to_contain_text("~1.5%~2.0%")
        expect(payfun).to_contain_text("-1.8%")
        expect(payfun).to_contain_text("12,180")
        expect(payfun).to_contain_text("12,240")
        expect(page.locator("[data-act=row-jupiter] .sheetQuote")).to_contain_text("~1.3%")
        expect(page.locator("[data-act=row-jupiter-dcs] .sheetQuote")).to_contain_text("~2.1%")
        payfun.scroll_into_view_if_needed()
        payfun.screenshot(path=target / f"estimate-{width}.png")
        payfun.click()
        expect(page.locator("dialog .sheetTotal")).to_contain_text("12,240")
        expect(page.locator("dialog")).not_to_contain_text("Not verified")
        page.locator("[data-act=close]").click()
        fits()
        current = page.locator("#currentCard")
        difference = page.locator("#switchSaving")
        current.select_option("bybit")
        expect(difference).to_contain_text("Save")
        first_amount = difference.locator("strong").inner_text()
        assert first_amount != "Save $0.00"
        page.locator("#sort").select_option("fx")
        expect(current).to_have_value("bybit")
        expect(difference).to_contain_text(first_amount)
        page.locator(".savingsBox").screenshot(path=target / f"savings-{width}.png")
        current.select_option("kast")
        expect(difference).to_contain_text("cannot be ranked")
        current.select_option(
            page.locator(".row.topPick").first.get_attribute("data-act")[4:]
        )
        expect(difference).to_contain_text(
            "least" if page.locator(".row.topPick").count() == 1 else "ties"
        )
        current.select_option("")
        page.locator("#sort").select_option("net")
        fits()
        page.locator("[data-act=row-bybit]").click()
        expect(page.locator("dialog")).to_contain_text("Effective rate")
        expect(page.locator("dialog")).to_contain_text("Already funded")
        expect(page.locator("dialog")).to_contain_text("Card already held")
        page.screenshot(path=target / f"fees-{width}.png")
        page.locator("[data-act=close]").click()
        page.locator("[data-act=more]").click()
        page.locator("[name=new]").check()
        expect(page.locator(".uncertain[data-act=row-plasma]")).to_contain_text("$10")
        expect(page.locator(".row[data-act=row-bybit] .excludedFees")).to_have_text(
            "Excludes ATM · top-up"
        )
        page.locator("[name=plasma_activation]").select_option("balance")
        expect(page.locator(".row[data-act=row-plasma]")).to_have_count(1)
        page.locator("[data-act=reset]").click()
        page.locator("[data-act=scene-ai]").click()
        expect(page.locator("#amount")).to_have_value("20")
        page.wait_for_selector(".row")
        page.locator("[name=rewards]").check()
        expect(page.locator(".row").first).to_contain_text("Ethena")
        expect(page.locator(".rewardSwitch")).to_have_text("Rewards on")
        page.locator("[name=ai_direct]").check()
        expect(page.locator(".row").first).to_contain_text("Infini Lite")
        expect(page.locator(".uncertain[data-act=row-infini-pro]")).to_contain_text(
            "unsupported"
        )
        page.locator("[name=ai_used]").fill("10")
        page.locator("[name=ai_used]").blur()
        expect(page.locator(".row").first).to_contain_text("Ethena")
        page.locator("[name=ai_direct]").uncheck()
        page.locator("[data-act=pick]").click()
        page.locator("#picker [value=jupiter]").check()
        page.locator("#picker [value=bybit]").check()
        page.locator("[data-act=apply]").click()
        expect(page.locator(".uncertain")).to_have_count(0)
        expect(page.locator(".row")).to_have_count(2)
        page.locator("[name=rewards]").uncheck()
        expect(page.locator(".row")).to_have_count(2)
        page.locator("[data-act=share]").click()
        assert "jupiter" in page.locator("#share").input_value()
        page.locator("[data-act=close]").click()
        if os.getenv("EXPECT_TRIAL") == "1":
            page.goto(url + "/#home")
            page.locator(".hero a[href='#demo']").click()
            player = page.locator("#fetchVideo")
            expect(player).to_be_visible()
            expect(page.locator(".demoChapters button")).to_have_count(6)
            expect(player.locator("track")).to_have_count(2)
            expect(page.locator(".demoPage a[href^='https://asi1.ai/shared-chat/']")).to_have_count(1)
            expect(page.locator(".demoPage a[href='/assets/fetch-demo.mp4']")).to_be_visible()
            handle = os.environ["ASI_HANDLE"]
            demo = page.locator(".demoPage .trialBody")
            expect(demo.locator("#trialQuestion")).to_have_text(
                "Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One."
            )
            expect(demo.locator("a.primary")).to_have_attribute(
                "href", f"https://asi1.ai/ai/{handle}"
            )
            profile = demo.locator("a[href^='https://agentverse.ai/']")
            if re.fullmatch(r"agent1[a-z0-9]{59}", handle):
                expect(profile).to_have_attribute(
                    "href", f"https://agentverse.ai/agents/details/{handle}/profile"
                )
            else:
                expect(profile).to_have_count(0)
            expect(player).to_have_attribute("preload", "none")
            fits()
            page.screenshot(path=target / f"demo-{width}.png", full_page=True)
            page.locator("[data-act=lang]").click()
            expect(demo.locator("#trialQuestion")).to_contain_text("12000 日元")
            expect(demo.locator("[data-act=trialCopy]")).to_have_text("复制问题")
            fits()
            page.locator("[data-act=lang]").click()
            if os.getenv("EXPECT_VIDEO") == "1" and width in (1440, 390):
                page.locator('[data-jump="37"]').click()
                page.wait_for_function("""() => {
                    const v = document.querySelector('#fetchVideo')
                    return v.readyState >= 2 && !v.paused && v.currentTime >= 37
                }""", timeout=25000)
                assert player.evaluate("v => Math.abs(v.duration - 208) < 0.25")
                page.locator('[data-jump="141"]').click()
                page.wait_for_function("""() => {
                    const v = document.querySelector('#fetchVideo')
                    return v.readyState >= 2 && !v.seeking && v.currentTime >= 141
                }""", timeout=25000)
                player.evaluate("""v => {
                    v.pause()
                    for (const track of v.textTracks) track.mode = 'hidden'
                }""")
                page.wait_for_function("""() => Array.from(document.querySelector('#fetchVideo').textTracks)
                    .every(t => t.cues && t.cues.length >= 25)""")
            page.locator(".demoPage [href='#compare/454924']").click()
            expect(page.locator(".dirItem")).to_have_count(2)
            page.goto(url + "/#compare/442601")
            expect(page.locator(".productLink")).to_have_attribute("href", "#card/solid")
            page.goto(url + "/#compare/493724")
            expect(page.locator(".productLink")).to_have_attribute("href", "#card/infini-pro")
            page.locator("#clearSearch").click()
            page.goto(url + "/#home")
            page.wait_for_selector(".hero")
            page.locator(".hero a[href='#trial/bin']").click()
            expect(page.locator("#trialQuestion")).to_contain_text("BIN 454924")
            expect(page.locator(".trialActions a")).to_have_attribute(
                "href", "https://asi1.ai/ai/" + os.environ["ASI_HANDLE"]
            )
            page.goto(url + "/#trial")
            expect(page.locator("#trialQuestion")).to_contain_text("12000 JPY")
            expect(page.locator(".trialActions a")).to_have_attribute(
                "href", "https://asi1.ai/ai/" + os.environ["ASI_HANDLE"]
            )
            expect(page.locator(".trialActions a")).to_have_attribute(
                "target", "_blank"
            )
            page.locator("[href='#trial/plan']").click()
            expect(page.locator("#trialQuestion")).to_contain_text("KAST")
            page.locator("[href='#trial/ai']").click()
            expect(page.locator("#trialQuestion")).to_contain_text("with rewards")
            page.locator("[data-act=lang]").click()
            expect(page.locator("#trialQuestion")).to_contain_text("算上返现")
            page.screenshot(path=target / f"trial-{width}.png", full_page=True)
            fits()
            page.locator("[data-act=lang]").click()
            if urlparse(url).hostname == "127.0.0.1" and width == 390:
                page.locator("#trialFeedback textarea").fill(
                    "Synthetic local QA test only"
                )
                with page.expect_response("**/api/feedback") as response:
                    page.locator("#trialFeedback button").click()
                assert response.value.status == 202
                assert (
                    response.value.request.post_data_json["note"]
                    == "[ASI:One ai] Synthetic local QA test only"
                )
                expect(page.locator("#trialFeedback")).to_contain_text("received")
        for path, selector in [
            ("compare", "#directory"),
            ("card/kast", "dl"),
            ("calculator", ".builder"),
            ("rewards", ".reward"),
            ("reports", "#reports"),
            ("method", ".prose"),
            ("about", ".prose"),
            ("advisor", "#ask"),
        ]:
            page.goto(url + "/#" + path)
            page.wait_for_selector(selector)
            if path == "compare":
                images = page.locator("#directory .cardArt img")
                expect(images).to_have_count(34)
                assert images.evaluate_all(
                    """async imgs => {
                        await Promise.all(imgs.map(i => {i.loading='eager';return i.decode()}))
                        return imgs.every(i => i.naturalWidth > 100 && i.naturalHeight > 50)
                    }"""
                )
                page.screenshot(path=target / f"directory-{width}.png", full_page=True)
                page.screenshot(path=target / f"directory-top-{width}.png")
                expect(page.locator("#directory .sheetStrip")).to_have_count(35)
                expect(page.locator("#directory .sheetCell")).to_have_count(105)
                expect(page.locator("#directory")).not_to_contain_text("Not verified")
                expect(page.locator("#side .sideEstimate")).to_have_count(4)
                expect(page.locator(".binExamples [aria-pressed]")).to_have_count(3)
                page.locator("#scope").select_option("paused")
                page.locator("#filter").select_option("GBP")
                page.locator("[data-currency=cnyJpy]").click()
                for prefix, matches in (
                    ("442601", ["solid"]),
                    ("493724", ["infini-pro"]),
                    ("454924", ["kast", "etherfi"]),
                ):
                    btn = page.locator(f'[data-bin="{prefix}"]')
                    btn.click()
                    expect(btn).to_have_attribute("aria-pressed", "true")
                    expect(page.locator("#search")).to_have_value(prefix)
                    expect(page.locator("#scope")).to_have_value("")
                    expect(page.locator("#filter")).to_have_value("")
                    expect(page).to_have_url(re.compile(r"#compare/" + prefix + r"$"))
                    expect(page.locator(".dirItem")).to_have_count(len(matches))
                    expect(page.locator("#directory .sheetCell:not([data-group=cnyJpy])")).to_have_count(0)
                    for key in matches:
                        expect(page.locator(f'.productLink[href="#card/{key}"]')).to_have_count(1)
                    fits()
                expect(page.locator("#lensNote")).to_contain_text("KAST and ether.fi")
                page.screenshot(path=target / f"bin-{width}.png")
                page.locator("#search").fill("45492406")
                # replaceState is synchronous in the document. The driver's
                # cached page.url can lag the browser's navigation event.
                assert page.evaluate("location.hash") == "#compare"
                expect(page).to_have_url(re.compile(r"#compare$"))
                expect(page.locator("#directory .dirItem")).to_have_count(1)
                page.locator("#search").fill("492406")
                expect(page.locator("#directory .dirItem")).to_have_count(0)
                assert all("492406" not in link for link in navigations)
                page.locator("#clearSearch").click()
                expect(page.locator("#search")).to_be_focused()
                expect(page.locator("#clearSearch")).to_be_hidden()
                expect(page.locator("#directory .dirItem")).to_have_count(34)
                page.locator('[data-currency=""]').click()
                page.locator("#search").fill("454924")
                expect(page.locator(".dirItem")).to_have_count(2)
                if os.getenv("EXPECT_TRIAL") == "1":
                    page.locator("#lensNote a").click()
                    expect(page.locator("#trialQuestion")).to_contain_text("BIN 454924")
                    fits()
                    page.locator(".trial [href='#compare/454924']").click()
                    expect(page.locator("#search")).to_have_value("454924")
                    expect(page.locator(".dirItem")).to_have_count(2)
                    expect(page.locator(".productLink[href='#card/etherfi']")).to_have_count(1)
                    expect(page.locator(".productLink[href='#card/kast']")).to_have_count(1)
                page.locator("#search").fill("45492406")
                expect(page.locator(".dirItem")).to_have_count(1)
                expect(page.locator(".productLink")).to_have_attribute(
                    "href", "#card/kast"
                )
                page.locator("#search").fill("454905")
                expect(page.locator(".productLink")).to_have_attribute(
                    "href", "#card/jupiter"
                )
                page.locator("#search").fill("PayFun")
                expect(page.locator(".dirItem")).to_have_count(2)
                for value in ["~0.5%~1.0%", "~1.5%~2.0%", "-1.8%", "0%"]:
                    expect(page.locator(".dirItem").first).to_contain_text(value)
                fits()
                page.screenshot(path=target / f"allrates-{width}.png")
                page.locator("[data-currency=cnyJpy]").click()
                expect(page.locator(".dirItem").first).to_contain_text("1.5%~2.0%")
                expect(page.locator(".sheetGain").first).to_be_visible()
                page.screenshot(path=target / f"payfun-{width}.png")
                fits()
                page.locator("#search").fill("")
                page.locator("#scope").select_option("paused")
                expect(page.locator(".dirItem")).to_have_count(2)
                fits()
                page.locator("#scope").select_option("")
                page.locator("[data-currency='']").click()
                page.locator("#search").fill("Cashi")
                expect(page.locator(".dirItem")).to_have_count(1)
                page.locator("#search").fill("")
                page.locator("[data-card=kast]").check()
                expect(page.locator("#side thead th")).to_have_count(5)
            if path == "card/kast":
                if os.getenv("EXPECT_SCAN") == "1":
                    expect(page.locator(".sourceRows .external").first).to_be_visible()
                    expect(page.locator(".scanTime")).to_contain_text("UTC")
                    expect(page.locator(".scanTime")).to_contain_text("CardLens server")
                expect(page.locator(".cardProfile img")).to_have_attribute(
                    "alt", "KAST Standard"
                )
                expect(page.locator(".cardProfile a")).to_have_attribute(
                    "href", "https://www.kast.xyz/en/cards"
                )
                page.screenshot(path=target / f"card-{width}.png")
                expect(page.locator(".refDetails .refRates").first).to_be_visible()
                expect(page.locator(".refBlock")).to_contain_text("45492406")
                fits()
            if path == "calculator":
                expect(page.locator(".rewardSwitch")).to_have_text("Rewards off")
            if path == "rewards":
                expect(page.locator(".sheetOffer")).to_have_count(6)
                expect(page.locator("main")).to_contain_text("5 USDs")
            if path == "reports":
                page.locator("[data-act=report]").click()
                expect(page.locator("dialog")).to_contain_text("Local purchase time")
                page.locator("[data-act=close]").click()
            fits()
        if width in (1440, 390):
            page.locator("[data-question]").first.click()
            expect(page.locator(".response")).to_contain_text("Bybit", timeout=20000)
            page.screenshot(path=target / f"advisor-{width}.png", full_page=True)
            page.locator("[data-act=useAnswer]").click()
            page.wait_for_selector("[data-act=row-bybit]")
        page.locator("[data-act=lang]").click()
        page.locator("[data-act=theme]").click()
        page.goto(url + "/#home")
        expect(page.locator("h1")).to_contain_text("刷哪张")
        page.wait_for_selector(".row")
        fits()
        page.screenshot(path=target / f"zh-dark-{width}.png")
        page.goto(url + "/#card/gate-ai")
        expect(page.locator(".cardProfile")).to_contain_text("10 USDT")
        page.locator(".cardProfile img").evaluate("i => i.decode()")
        page.screenshot(path=target / f"gate-zh-{width}.png")
        page.goto(url + "/#card/redotpay")
        expect(page.locator(".refDetails .refRates").first).to_be_visible()
        expect(page.locator(".perk").first).to_contain_text("30 天")
        fits()
        page.screenshot(path=target / f"terms-zh-{width}.png", full_page=True)
        page.goto(url + "/#compare")
        expect(page.locator(".sheetStrip")).to_have_count(35)
        expect(page.locator(".sheetStrip .sheetCell b")).to_have_count(210)
        original = json.loads((Path(__file__).resolve().parents[1] / "data" / "references.json").read_text(encoding="utf8"))
        strips = page.locator("#directory .sheetStrip").evaluate_all(
            """items => items.map(node => ({
                id: node.closest('.dirItem').querySelector('a').hash.split('/').pop(),
                row: Number(node.dataset.ref),
                values: [...node.querySelectorAll('b')].map(cell => cell.innerText),
                shown: [...node.querySelectorAll('b')].every(cell => cell.getClientRects().length > 0)
            }))"""
        )
        assert {s["row"] for s in strips} == set(range(1,32))
        for strip in strips:
            source = original[strip["row"]-1]
            assert strip["shown"] and strip["id"] in source["editions"]
            expected = [source["entry"][1], *source["usd"], *source["cnyJpy"], *source["eurGbp"]]
            if strip["row"] == 29:
                index = int(strip["id"] == "jupiter-dcs")
                expected[3:] = [value.split(" / ")[index].split(" ",1)[1] for value in expected[3:]]
            assert strip["values"] == expected, (strip, expected)
        print("All source rates and rewards visible", width, flush=True)
        page.locator('[data-bin="454924"]').click()
        expect(page.locator("#lensNote")).to_contain_text("共用")
        expect(page.locator(".dirItem")).to_have_count(2)
        page.screenshot(path=target / f"bin-zh-{width}.png")
        fits()
        page.locator("#clearSearch").click()
        page.locator("#search").fill("流光")
        expect(page.locator(".dirItem")).to_contain_text("入门返现")
        expect(page.locator(".dirItem")).to_contain_text("~1.5%~2.0%")
        page.screenshot(path=target / f"fees-zh-{width}.png")
        page.locator("#search").fill("乐享")
        expect(page.locator(".dirItem")).to_have_count(1)
        page.locator(".productLink").click()
        expect(page.locator(".cardProfile")).to_contain_text("1.6%")
        fits()
        page.screenshot(path=target / f"enjoy-zh-{width}.png")
        print(urlparse(url).netloc, width, "OK", flush=True)
        page.close()
    browser.close()
