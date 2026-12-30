"""Browser regression tests for the static multilingual website."""
import functools
import os
from pathlib import Path
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
LOCALES = {
    "en": ("en", "Home", "Little Martians"),
    "es": ("es", "Inicio", "Marcianitos"),
    "fr": ("fr", "Accueil", "Petits Martiens"),
    "de": ("de", "Startseite", "Marsmännchen"),
    "it": ("it", "Home", "Marzianetti"),
    "pt": ("pt-BR", "Início", "Marcianinhos"),
    "id": ("id", "Beranda", "Marsian Kecil"),
    "hi": ("hi", "होम", "नन्हे मंगलवासी"),
    "zh": ("zh-Hans", "首页", "小火星人"),
}

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

class WebsiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(ROOT))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = os.environ.get("PW_BASE_URL", f"http://127.0.0.1:{cls.server.server_port}/").rstrip("/") + "/"
        cls.pw = sync_playwright().start()
        cls.addClassCleanup(cls.pw.stop)
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        opts = {"headless": True}
        if os.environ.get("PW_CHROMIUM_EXECUTABLE"):
            opts["executable_path"] = os.environ["PW_CHROMIUM_EXECUTABLE"]
        cls.browser = cls.pw.chromium.launch(**opts)
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context(
            viewport={"width": 1440, "height": 900}, reduced_motion="reduce"
        )
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.page.set_default_timeout(5000)

    def visit(self, locale):
        path = "index.html" if locale == "en" else locale + ".html"
        response = self.page.goto(self.base + path)
        self.assertEqual(response.status, 200)

    def check_centered(self, selector):
        delta = self.page.locator(selector).evaluate(
            "(e) => {const r=e.getBoundingClientRect();return Math.abs((r.left+r.right)/2-document.documentElement.clientWidth/2)}"
        )
        self.assertLessEqual(delta, 2, f"{selector} is off center by {delta}px")

    def test_all_locales_and_navigation(self):
        self.visit("en")
        for locale, (lang, nav, title) in LOCALES.items():
            with self.subTest(locale=locale):
                self.page.locator(".language-menu summary").click()
                self.page.locator(f'.language-menu a[hreflang="{lang}"]').click()
                expect(self.page.locator("html")).to_have_attribute("lang", lang)
                expect(self.page.locator("html")).to_have_attribute("translate", "no")
                expect(self.page.locator('meta[name="google"]')).to_have_attribute("content", "notranslate")
                expect(self.page.locator(".top .brand-logo")).to_have_attribute("src", f"assets/logo-{locale}.png")
                expect(self.page.locator(".top .nav > a").first).to_have_text(nav)
                expect(self.page.locator(".language-menu a[aria-current]")).to_have_attribute("hreflang", lang)
                expect(self.page.locator(".game-logo")).to_have_attribute("src", f"assets/logo-{locale}.png")
                self.assertIn(title, self.page.title())
                self.assertEqual(self.page.locator(".language-menu").count(), 1)
                self.assertEqual(self.page.locator("#follow .social-link svg").count(), 3)
                for image in self.page.locator("main img, header img").all():
                    image.scroll_into_view_if_needed()
                    expect(image).to_be_visible()
                    image.evaluate("(e) => e.decode()")
                self.check_centered("#follow")
                self.check_centered("footer .wrap")
                screenshot_dir = os.environ.get("PW_SCREENSHOT_DIR")
                if screenshot_dir:
                    dest = Path(screenshot_dir)
                    dest.mkdir(parents=True, exist_ok=True)
                    for width in (1440, 390):
                        self.page.set_viewport_size({"width":width,"height":900})
                        self.page.evaluate("window.scrollTo(0,0)")
                        self.page.screenshot(path=str(dest / f"{locale}-{width}.png"), full_page=True, animations="disabled")
                    self.page.set_viewport_size({"width":1440,"height":900})

    def test_responsive_layout(self):
        for width in (320, 390, 768, 1440):
            self.page.set_viewport_size({"width": width, "height": 900})
            for locale in LOCALES:
                with self.subTest(width=width, locale=locale):
                    self.visit(locale)
                    overflow = self.page.evaluate(
                        "document.documentElement.scrollWidth-document.documentElement.clientWidth"
                    )
                    self.assertLessEqual(overflow, 1, "Horizontal overflow")
                    self.check_centered("#follow")
                    self.check_centered("footer .wrap")
                    self.page.locator(".language-menu summary").click()
                    box = self.page.locator(".language-menu ul").bounding_box()
                    self.assertIsNotNone(box)
                    self.assertGreaterEqual(box["x"], -1)
                    self.assertLessEqual(box["x"]+box["width"], width+1)

    def test_privacy_support_keep_locale(self):
        for locale, (lang, nav, _) in LOCALES.items():
            with self.subTest(locale=locale):
                self.visit(locale)
                for doc in ("privacy", "support"):
                    self.page.locator(f'.top .nav > a[href^="{doc}.html"]').click()
                    expect(self.page.locator(".top .brand-logo")).to_have_attribute("src", f"assets/logo-{locale}.png")
                    expect(self.page.locator(".top .nav > a").first).to_have_text(nav)
                    expect(self.page.locator(".language-menu a[aria-current]")).to_have_attribute("hreflang", lang)
                self.page.locator(".top .brand").click()
                expect(self.page.locator("html")).to_have_attribute("lang", lang)

    def test_language_switch_inside_documents(self):
        self.visit("de")
        self.page.locator('.top .nav > a[href^="privacy.html"]').click()
        self.page.locator(".language-menu summary").click()
        self.page.locator('.language-menu a[hreflang="fr"]').click()
        self.assertIn("privacy.html?lang=fr", self.page.url)
        expect(self.page.locator(".top .brand-logo")).to_have_attribute("src", "assets/logo-fr.png")
        self.page.locator('.top .nav > a[href^="support.html"]').click()
        self.assertIn("support.html?lang=fr", self.page.url)
        self.page.locator(".top .brand").click()
        expect(self.page.locator("html")).to_have_attribute("lang", "fr")

    def test_gallery_and_distinct_german_combat(self):
        self.visit("de")
        first = self.page.locator(".screen.back img").get_attribute("src")
        second = self.page.locator(".screen.front img").get_attribute("src")
        self.assertIn((first, second), [("assets/gameplay.png", "assets/forest-boss.png"), ("assets/screenshots/de/gameplay.png", "assets/screenshots/de/boss.png")])
        expect(self.page.locator(".gallery figure")).to_have_count(4)
        self.page.locator(".gallery a.zoomable").first.click()
        expect(self.page.locator(".image-dialog")).to_be_visible()
        self.page.keyboard.press("Escape")
        expect(self.page.locator(".image-dialog")).not_to_be_visible()

if __name__ == "__main__":
    unittest.main(verbosity=2)
