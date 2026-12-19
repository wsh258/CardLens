"""Exercise CardLens framing policy with two offline parent documents.

No contest page loads, review assignments, agent messages or feedback writes.
"""

import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

base = os.environ.get("BASE_URL", "http://127.0.0.1:18780").rstrip("/")
out = Path(os.environ.get("SCREENSHOTS", ".local/shots"))
out.mkdir(exist_ok=True, parents=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    for host in ("app.merryshipmas.com", "unrelated.invalid"):
        parent = f"https://{host}/__offline_cardlens_test__"
        page = browser.new_page(viewport={"width": 1152, "height": 872})
        page.set_default_timeout(10000)
        child = base
        if base.startswith("http://127.0.0.1:"):
            # In isolated QA, serve loopback responses on a reserved fixture origin.
            # Production tests leave every child request untouched.
            child = "https://cardlens.test"
            def preview(route):
                path = route.request.url.removeprefix(child)
                route.fulfill(response=route.fetch(url=base + path))
            page.route(child + "/**", preview)
        page.route(parent, lambda route: route.fulfill(
            content_type="text/html",
            body=f'<body style="margin:0"><iframe title="tester" width="100%" height="100%" style="border:0" src="{child}/"></iframe></body>',
        ))
        page.add_init_script("""
            Object.defineProperty(window, 'localStorage', {
                get() { throw new DOMException('Storage blocked', 'SecurityError') }
            })
        """)
        blocked = []
        page.on("console", lambda msg: blocked.append(msg.text)
                if "frame-ancestors" in msg.text else None)
        page.goto(parent, wait_until="load")
        app = page.frame_locator("iframe")
        if host == "app.merryshipmas.com":
            row = app.locator(".row[data-act=row-bybit]")
            rewards = app.locator("[name=rewards]")
            expect(row).to_contain_text("Excludes ATM · top-up · opening")
            expect(rewards).not_to_be_checked()
            expect(app.locator(".caption")).to_contain_text("Rewards off")
            before = row.locator(".net").inner_text()
            rewards.check()
            expect(app.locator(".caption")).to_contain_text("Rewards on")
            after = row.locator(".net").inner_text()
            assert after != before
            app.locator("nav a[href='#calculator']").click()
            expect(app.locator("#advanced")).to_be_visible()
            expect(rewards).to_be_checked()
            expect(row.locator(".net")).to_have_text(after)
            app.locator("[data-act=reset]").click()
            expect(rewards).not_to_be_checked()
            expect(row.locator(".net")).to_have_text(before)
            row.scroll_into_view_if_needed()
            assert app.locator(".row .cardArt img").evaluate_all(
                """async imgs => {
                    await Promise.all(imgs.map(i => {i.loading='eager'; return i.decode()}))
                    return imgs.length > 0 && imgs.every(i => i.naturalWidth > 100)
                }"""
            )
            page.screenshot(path=out / "frame-preview.png")
            app.locator("nav a[href='#compare']").click()
            app.locator('[data-bin="454924"]').click()
            expect(app.locator(".dirItem")).to_have_count(2)
            expect(app.locator("#lensNote")).to_contain_text("KAST and ether.fi")
            app.locator('[data-bin="493724"]').click()
            expect(app.locator(".productLink")).to_have_attribute("href", "#card/infini-pro")
            app.locator("#clearSearch").click()
            expect(app.locator(".dirItem")).to_have_count(34)
            assert not blocked
            print("Allowed parent, storage blocked, reward toggle and reset OK", before, after)
        else:
            assert blocked and not app.locator("#calc").count(), blocked
            print("Unrelated parent blocked by CSP")
        page.close()
    browser.close()
