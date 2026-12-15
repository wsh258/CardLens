"""Headless Chromium regression tests for our own app. No writes to live reports."""

from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from urllib.parse import urlparse
import os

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
        page = browser.new_page(
            viewport={"width": width, "height": height}, locale="en-US"
        )
        page.set_default_timeout(16000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: api_calls.append(urlparse(r.url).path))
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_selector(".row")
        assert "/api/catalog" not in api_calls and "/api/compare" not in api_calls, (
            api_calls
        )
        expect(page.locator("#results .basis")).to_contain_text("ATM")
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
        page.locator("[name=plasma_activation]").select_option("balance")
        expect(page.locator(".row[data-act=row-plasma]")).to_have_count(1)
        page.locator("[data-act=reset]").click()
        page.locator("[data-act=scene-ai]").click()
        expect(page.locator("#amount")).to_have_value("20")
        page.wait_for_selector(".row")
        page.locator("[name=rewards]").check()
        expect(page.locator(".row").first).to_contain_text("Ethena")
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
                expect(images).to_have_count(16)
                assert images.evaluate_all(
                    """async imgs => {
                        await Promise.all(imgs.map(i => {i.loading='eager';return i.decode()}))
                        return imgs.every(i => i.naturalWidth > 100 && i.naturalHeight > 50)
                    }"""
                )
                page.screenshot(path=target / f"directory-{width}.png", full_page=True)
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
        print(urlparse(url).netloc, width, "OK", flush=True)
        page.close()
    browser.close()
