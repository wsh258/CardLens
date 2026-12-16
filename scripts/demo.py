"""Record the real website in a fresh test browser with on-screen English captions.

Run on the QA server with Playwright Chromium and av installed. This is a web
walkthrough. It does not contact ASI:One, send event telemetry, or submit reports.
"""

from fractions import Fraction
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = "https://cardlens.wshdym.ccwu.cc/"
OUT = Path(".local/demo")


def capture():
    OUT.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        size = dict(width=1280, height=800)
        context = browser.new_context(
            viewport=size, record_video_dir=OUT, record_video_size=size, locale="en-US"
        )
        page = context.new_page()
        page.set_default_timeout(25000)
        page.goto(BASE)
        page.wait_for_selector(".row")
        video = page.video

        def caption(text):
            page.evaluate(
                """text=>{
                let c=document.getElementById('demo-caption')
                if(!c){
                    c=document.createElement('div')
                    c.id='demo-caption'
                    document.body.append(c)
                    c.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:18px;z-index:9999;white-space:nowrap;pointer-events:none;font:500 21px/1.5 Arial,sans-serif;color:white;background:#10352fee;padding:12px 24px;border-radius:12px;box-shadow:0 3px 15px #0002'
                }
                c.textContent=text
            }""",
                text,
            )

        def show(selector):
            page.locator(selector).first.evaluate(
                """el=>el.scrollIntoView({block:'center',behavior:'smooth'})"""
            )

        def hold(seconds):
            page.wait_for_timeout(int(1000 * seconds))

        caption("A purchase in Japan costs 12,000 yen. Which card would you use?")
        hold(3)
        page.locator("a.advisorLink").click()
        page.locator("#ask textarea").press_sequentially(
            "Compare 12000 JPY on Jupiter Rain, Bybit EU and Plasma One.", delay=46
        )
        caption("The web advisor reads the request. Code calculates every fee.")
        hold(1.2)
        page.locator("#ask button.primary").click()
        expect(page.locator(".response")).to_contain_text("Bybit", timeout=22000)
        show(".response")
        caption(
            "The result includes a dated rate, each net cost and links to the sources."
        )
        hold(4)
        page.locator("[data-act=useAnswer]").click()
        page.wait_for_selector("[data-act=row-bybit]")
        show("#results")
        caption("Rewards are off. Each row names the fees excluded from this purchase.")
        hold(3)
        page.locator("#currentCard").select_option("plasma")
        expect(page.locator("#switchSaving")).to_contain_text("Save")
        show(".savingsBox")
        caption("Pick the card in your wallet to see how much switching could save.")
        hold(4)
        page.locator("[data-act=row-bybit]").click()
        expect(page.locator("dialog")).to_contain_text("Already funded")
        hold(4)
        show("dialog .links")
        hold(3)
        page.locator("[data-act=close]").click()
        page.locator("[data-act=reset]").click()
        page.locator("[data-act=scene-ai]").click()
        expect(page.locator("#amount")).to_have_value("20")
        page.wait_for_selector(".row")
        show("#results")
        caption(
            "Now switch to a $20 AI subscription. The ranking changes with the currency."
        )
        hold(3.8)
        page.locator("[name=ai_direct]").check()
        page.locator("[name=rewards]").check()
        expect(page.locator(".row").first).to_contain_text("Infini Lite")
        show("[data-act=row-infini]")
        caption(
            "A qualifying direct charge earns $6 with Infini Lite if the $10 cap is unused."
        )
        hold(4)
        page.locator("[name=rewards]").uncheck()
        page.goto(BASE + "#compare")
        page.locator("#search").fill("PayFun")
        expect(page.locator(".sheetCell")).to_have_count(6)
        show("#directory")
        caption("Check all three currency groups together. PayFun lists a range for yen.")
        hold(4.8)
        page.locator("#search").fill("454924")
        expect(page.locator(".productLink")).to_have_count(2)
        show("#lensNote")
        caption("Search 34 editions by name or public prefix. Two programs share these digits.")
        hold(4)
        page.locator("[data-currency=cnyJpy]").click()
        caption("The sheet shows estimated losses. Only published fees enter the ranking.")
        hold(4)
        page.locator("#lensNote a").click()
        expect(page.locator("main")).to_contain_text("Which card programs match BIN 454924?")
        caption("Take the same example to ASI:One and compare the two answers.")
        hold(3.5)
        page.goto(BASE + "#card/redotpay")
        expect(page.locator(".perk").first).to_contain_text("30 days")
        show(".perk")
        caption("The 5 USDs credit expires in 30 days and cannot cover card issuance.")
        hold(4)
        page.goto(BASE + "#home")
        page.wait_for_selector(".row")
        page.locator("[data-act=theme]").click()
        page.locator("[data-act=lang]").click()
        page.wait_for_selector(".row")
        page.evaluate("window.scrollTo({top:0,behavior:'smooth'})")
        caption("English and Chinese. No login required. Try cardlens.wshdym.ccwu.cc")
        hold(3.5)
        context.close()
        browser.close()
        return video.path()


def encode(source):
    import av

    with (
        av.open(str(source)) as original,
        av.open(
            str(OUT / "cardlens-web.mp4"), "w", options={"movflags": "+faststart"}
        ) as output,
    ):
        track = output.add_stream("libx264", rate=25)
        track.cctx.width, track.cctx.height = 1280, 800
        track.cctx.pix_fmt = "yuv420p"
        track.cctx.options = {"crf": "20", "preset": "veryfast", "threads": "2"}
        for index, frame in enumerate(original.decode(video=0)):
            frame.pts = index
            frame.time_base = Fraction(1, 25)
            for packet in track.encode(frame):
                output.mux(packet)
        for packet in track.encode():
            output.mux(packet)
    print(index + 1, "frames")


if __name__ == "__main__":
    encode(capture())
