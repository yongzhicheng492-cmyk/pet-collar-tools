from pathlib import Path
import os
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    for width in (320, 390, 1280):
        page = browser.new_page(viewport={"width":width,"height":850})
        errors = []
        page.on("pageerror", lambda err: errors.append(err))
        page.goto(Path("index.html").resolve().as_uri())
        guides = page.locator(".guide a, #engrave a[href*='/products/personalized-pet-tags']")
        assert guides.count() == 4
        for guide in guides.all():
            url = urlsplit(guide.get_attribute("href"))
            assert url.hostname == "darkpawpet.com"
            assert parse_qs(url.query)["utm_source"] == ["pet_collar_tools"]
        page.click("#sample")
        assert page.locator("#matches a").count()==4
        assert "S (26–42 cm) · M (31–50 cm)" in page.inner_text("#matches")
        page.select_option("#unit","cm")
        assert page.input_value("#measure")=="34.036"
        for n,count in [(18,1),(62,1),(63,0),(0,0),(30,4)]:
            page.fill("#measure",str(n))
            assert page.locator("#matches a").count()==count
        page.click("#sample")
        for tab in ("size","engrave","compare"):
            page.click('[data-id="'+tab+'"]')
            page.wait_for_selector("#"+tab)
            if tab=="engrave":
                page.fill("#pet","Long name <sample> test")
                page.fill("#phone","555 987 6543")
                for i in range(5):
                    page.select_option("#styleChoice",str(i))
                    assert "987" not in page.get_attribute("#order","href")
                    assert page.eval_on_selector("#topLine","e=>e.getComputedTextLength()")<230
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert page.locator("#styles a").count()==5 and not errors
        page.close()
    browser.close()
print("Passed")
