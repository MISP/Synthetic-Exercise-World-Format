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

    def test_judicial_register(self):
        page = self.page
        page.goto(self.root + "relationships/judicial.html")
        rows = page.locator("#cases button")
        self.assertEqual(rows.count(), 6)
        page.select_option("#measure", "arrest")
        self.assertEqual(rows.count(), 3)
        page.select_option("#measure", "seizure")
        self.assertEqual(rows.count(), 4)
        page.select_option("#country", "Orinthia")
        page.fill("#day", "2026-01-08")
        self.assertTrue(page.is_hidden("#record"))
        page.fill("#day", "2026-01-20")
        self.assertIn("CW-03", page.inner_text("#record"))
        self.assertIn("Application pending", page.inner_text("#record"))
        self.assertNotIn("AW-03", page.inner_text("#record"))
        page.fill("#day", "2026-01-21")
        self.assertIn("AW-03", page.inner_text("#record"))
        self.assertIn("SO-03", page.inner_text("#record"))
        self.assertNotIn("SZ-03", page.inner_text("#record"))
        page.fill("#day", "2026-01-29")
        self.assertIn("SZ-03", page.inner_text("#record"))
        self.assertIn("Issued · no execution recorded", page.inner_text("#record"))
        page.select_option("#country", "Caelum Protectorate")
        self.assertIn("Application refused", page.inner_text("#record"))
        self.assertNotIn("CG-", page.inner_text("#record"))
        page.select_option("#view", "directory")
        page.select_option("#country", "")
        self.assertEqual(rows.count(), 10)
        self.assertTrue(page.is_disabled("#day"))
        page.click('button[type="reset"]')
        page.wait_for_selector("#cases button:has-text('JP-01')")
        self.assertEqual(rows.count(), 6)

    def test_enforcement_desks(self):
        page = self.page
        page.goto(self.root + "relationships/enforcement.html")
        rows = page.locator("#cases button")
        self.assertEqual(rows.count(), 6)
        page.select_option("#country", "Quenari League")
        page.fill("#day", "2025-12-01")
        self.assertIn("BD-01", page.inner_text("#record"))
        self.assertNotIn("XD-01", page.inner_text("#record"))
        page.fill("#day", "2025-12-07")
        self.assertIn("XD-01", page.inner_text("#record"))
        self.assertNotIn("CG-01", page.inner_text("#record"))
        page.fill("#day", "2025-12-13")
        self.assertIn("disseminate", page.inner_text("#record"))
        self.assertNotIn("FB-01", page.inner_text("#record"))
        page.select_option("#view", "police")
        page.fill("#day", "2025-12-18")
        self.assertIn("TA-701", page.inner_text("#record"))
        self.assertNotIn("CG-01", page.inner_text("#record"))
        page.fill("#day", "2025-12-19")
        self.assertIn("FB-01", page.inner_text("#record"))
        for private in ("BD-01", "XD-01", "FAI-01", "CW-01"):
            self.assertNotIn(private, page.inner_text("#record"))
        page.select_option("#country", "Neruva Federation")
        self.assertIn("No brief received", page.inner_text("#record"))
        self.assertNotIn("Mirror Wharf", page.inner_text("#record"))
        page.select_option("#country", "Asterin Union")
        self.assertTrue(page.is_hidden("#record"))
        page.select_option("#view", "directory")
        self.assertIn("CE-01", page.inner_text("#record"))
        page.select_option("#country", "")
        self.assertEqual(rows.count(), 10)
        page.click('button[type="reset"]')
        page.wait_for_selector("#cases button:has-text('FAI-01')")
        self.assertEqual(rows.count(), 6)

    def test_crypto_casebook(self):
        page = self.page
        page.goto(self.root + "relationships/crypto.html")
        cases = page.locator("#cases button")
        self.assertEqual(cases.count(), 6)
        page.select_option("#payment", "paid")
        self.assertEqual(cases.count(), 3)
        page.select_option("#wallet", "different")
        self.assertEqual(cases.count(), 1)
        self.assertIn("CW-06 and CW-09", page.inner_text("#match"))
        self.assertIn("RP-06", page.inner_text("#record"))
        self.assertIn("TA-719 Copper Drift · excluded", page.inner_text("#record"))
        page.select_option("#finding", "confirmed")
        self.assertEqual(cases.count(), 0)
        self.assertTrue(page.is_hidden("#record"))
        page.click('button[type="reset"]')
        page.wait_for_selector("#cases button:has-text('RD-01')")
        page.select_option("#currency", "NKLF")
        self.assertEqual(cases.count(), 2)
        cases.last.click()
        self.assertIn("No confirmed payment", page.inner_text("#record"))
        self.assertIn("TA-716 Onyx Mantis · unresolved", page.inner_text("#record"))
        self.assertIn("CG-04 · Basalt Choir · excluded", page.inner_text("#record"))

    def test_finance_desk(self):
        page = self.page
        page.goto(self.root + "relationships/finance.html")
        rows = page.locator("#list tbody tr")
        self.assertEqual(rows.count(), 10)
        page.select_option("#processor", index=1)
        self.assertEqual(rows.count(), 4)
        page.locator("#record summary").first.click()
        self.assertIn("financial:services=", page.inner_text("#record"))
        page.select_option("#processor", "")
        page.select_option("#view", "team")
        self.assertEqual(rows.count(), 3)
        page.click("#list button:has-text('FN-03')")
        self.assertIn("AA-0078-1", page.inner_text("#record"))
        page.select_option("#view", "members")
        self.assertEqual(rows.count(), 2)
        self.assertNotIn("FN-03", page.inner_text("#list"))
        self.assertNotIn("AA-", page.inner_text("#record"))
        page.fill("#day", "2025-03-02")
        self.assertTrue(page.is_visible("#empty"))
        self.assertTrue(page.is_hidden("#record"))
        page.fill("#day", "2025-03-03")
        self.assertEqual(rows.count(), 1)
        self.assertIn("FN-02", page.inner_text("#record"))
        page.fill("#day", "2025-11-16")
        page.select_option("#view", "aml")
        self.assertEqual(rows.count(), 6)
        self.assertIn("CG-01", page.inner_text("#record"))
        self.assertIn("FR-10", page.inner_text("#record"))
        page.select_option("#view", "members")
        self.assertNotIn("CG-01", page.inner_text("#record"))
        page.click('button[type="reset"]')
        page.wait_for_selector("#list button:has-text('BK-10')")
        self.assertEqual(rows.count(), 10)

    def test_atlas_pronunciation(self):
        page = self.page
        requests = []
        page.on("request", lambda r: requests.append(r.url) if r.url.endswith(".mp3") else None)
        page.goto(self.root + "geography/atlas.html")
        page.fill("#search", "XAS")
        page.locator("#results button").first.click()
        self.assertEqual(requests, [])

        def play(name):
            page.get_by_role("button", name=f"Play pronunciation of {name}").press("Enter")
            page.get_by_role("button", name=f"Stop pronunciation of {name}").wait_for()

        play("Nacre")
        play("Asterin Union")
        page.get_by_role("button", name="Play pronunciation of Nacre").wait_for()
        page.get_by_role("button", name="Play pronunciation of Asterin Union").wait_for()
        for filename in ("nacre.mp3", "asterin-union.mp3"):
            self.assertIn(self.root + "geography/pronunciation/" + filename, requests)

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

    def test_map_registration(self):
        page = self.page
        page.goto(self.root + "geography/atlas.html")
        page.click("#clear")
        page.check("#overlay")
        page.fill("#opacity", "100")
        # Work in the original PNG's pixel space, independent of browser size.
        for point, expected in [
            ([-180, 90], [65, 42]), ([0, 0], [945, 481]),
            ([75, 45], [1289, 258.5]), ([180, -90], [1741, 839]),
        ]:
            actual = page.evaluate("p => project(p).map(v => v * 1774 / 360)", point)
            for value, target in zip(actual, expected):
                self.assertAlmostEqual(value, target)

        # Sample the original painting at the northern borders and islands.
        for width in (1280, 390):
            page.set_viewport_size({"width": width, "height": 850})
            bounds = page.locator("#official-map").bounding_box()
            for x, y, country in [(929, 144, "Soreth Dominion"), (1020, 244, "Caelum Protectorate"),
                                  (1257, 149, "Orinthia"), (1218, 262, "Orinthia"), (1186, 254, None)]:
                hit = page.evaluate("""([x, y]) => document.elementFromPoint(x, y)
                                    ?.closest(".feature")?.querySelector("title").textContent""",
                                    [bounds["x"] + x * bounds["width"] / 1774,
                                     bounds["y"] + y * bounds["height"] / 887])
                self.assertEqual(hit, country, (width, x, y))

    def test_missing_image(self):
        self.page.route("**/planet_nacre_official_map.png", lambda route: route.abort())
        self.page.goto(self.root + "geography/atlas.html")
        self.page.click("#overlay")
        self.page.wait_for_selector("#overlay-status")
        self.assertFalse(self.page.is_checked("#overlay"))
        self.assertTrue(self.page.is_visible("#labels"))
        self.assertTrue(self.page.is_visible(".country"))
