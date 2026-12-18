"""Optional Chromium tests. Run python3 -m unittest scripts.test_navigation with Playwright installed."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import shutil
from threading import Thread
import unittest

from scripts.build_pdf import PAGES, RELATIONSHIP_PAGES, REPOSITORY, ROOT

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@unittest.skipUnless(sync_playwright, "Install Playwright and Chromium for the browser tests")
class NavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT)))
        cls.addClassCleanup(server.server_close)
        Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.shutdown)
        cls.root = f"http://127.0.0.1:{server.server_port}/"
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(5000)

    def test_browser_links(self):
        for path in ("geography/atlas.html", *RELATIONSHIP_PAGES):
            with self.subTest(path=path):
                self.page.goto(self.root + path)
                footer = self.page.locator(".nacre-footer")
                footer.scroll_into_view_if_needed()
                self.assertTrue(footer.locator(f'a[href="{REPOSITORY}"]').is_visible())
                guide = footer.locator("[data-book]")
                self.assertEqual(guide.get_attribute("href"), PAGES + guide.get_attribute("data-book"))
                links = footer.locator("nav a").evaluate_all("links => links.map(a => a.href)")
                for tool in ("geography/atlas.html", "relationships/explorer.html", "relationships/pivotick.html"):
                    self.assertIn(self.root + tool, links)

    def test_atlas_overlay(self):
        page = self.page
        images = []
        page.on("request", lambda r: images.append(r.url) if r.resource_type == "image" else None)
        page.goto(self.root + "geography/atlas.html")
        image = page.locator("#official-map")
        atlas = page.locator("#map")
        original = atlas.get_attribute("viewBox")
        url = self.root + "images/planet_nacre_official_map.png"
        self.assertNotIn(url, images)
        self.assertTrue(page.is_hidden("#opacity"))
        with page.expect_response(url) as response:
            page.check("#overlay")
        self.assertTrue(response.value.ok)
        bounds = image.bounding_box()
        self.assertAlmostEqual(bounds["width"], 2 * bounds["height"], delta=1)
        self.assertAlmostEqual(bounds["width"], atlas.bounding_box()["width"], delta=1)
        self.assertTrue(page.is_hidden("#labels"))
        page.fill("#opacity", "35")
        self.assertEqual(image.get_attribute("opacity"), "0.35")
        self.assertTrue(page.is_visible("#labels"))

        page.fill("#opacity", "100")
        page.click("#clear")
        page.locator(".point").first.click()
        self.assertTrue(page.is_visible("#details strong"))
        page.fill("#search", "Asterin Prime")
        page.locator("#results button").first.click()
        self.assertEqual(page.inner_text("#details strong"), "Asterin Prime")
        focused = atlas.get_attribute("viewBox")
        page.uncheck("#overlay")
        self.assertEqual(atlas.get_attribute("viewBox"), focused)
        self.assertEqual(image.get_attribute("opacity"), "0")
        page.click("#reset")
        self.assertEqual(atlas.get_attribute("viewBox"), original)

    def test_missing_image(self):
        self.page.route("**/planet_nacre_official_map.png", lambda route: route.abort())
        self.page.goto(self.root + "geography/atlas.html")
        self.page.click("#overlay")
        self.page.wait_for_selector("#overlay-status")
        self.assertFalse(self.page.is_checked("#overlay"))
        self.assertTrue(self.page.is_visible("#labels"))
        self.assertTrue(self.page.is_visible(".country"))
