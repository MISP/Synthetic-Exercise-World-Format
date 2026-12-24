"""Optional browser test. Run python3 -m unittest relationships.test_pivotick with Playwright and Chromium."""

from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
from threading import Thread
import unittest
from xml.etree import ElementTree

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@unittest.skipUnless(sync_playwright, "Install Playwright and Chromium for the browser test")
class PivotickTests(unittest.TestCase):
    def test_graph_downloads(self):
        here = Path(__file__).resolve().parent
        index = json.loads((here / "pivotick-index.json").read_text())
        nodes, edges = set(), Counter()
        for source in index["collections"].values():
            for record in json.loads((here / source["url"]).read_text())["values"]:
                nodes.add(record["uuid"])
                for link in record.get("related", []):
                    edges[record["uuid"], link["type"], link["dest-uuid"]] += 1

        handler = partial(Handler, directory=str(here.parent))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.addCleanup(server.server_close)
        Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)

        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            url = f"http://127.0.0.1:{server.server_port}/relationships/pivotick.html"
            page.goto(url)

            def download(fmt):
                page.click("#download")
                page.check(f'input[value="{fmt}"]')
                with page.expect_download() as result:
                    page.click("#formats .primary")
                return result.value.path().read_bytes()

            # A simplified picture still has every underlying UUID, direction and parallel role.
            page.wait_for_selector("#choose:enabled")
            self.assertTrue(page.is_checked("#fold"))
            data = json.loads(download("json"))
            self.assertEqual({n["id"] for n in data["nodes"]}, nodes)
            self.assertEqual(Counter((e["from"], e["data"]["label"], e["to"]) for e in data["edges"]), edges)
            page.check("#geo")
            mapped = json.loads(download("json"))
            atlas = json.loads((here.parent / "geography/nacre.geojson").read_text())
            self.assertEqual({n["id"] for n in mapped["nodes"] if "atlas" in n["data"]},
                             {f["id"] for f in atlas["features"]})
            self.assertTrue(any(e["data"]["layer"] == "Atlas" for e in mapped["edges"]))

            # The atlas-only collection is derived from GeoJSON and has no cluster URL.
            atlas_ids = {n["id"] for n in mapped["nodes"] if n["data"]["galaxy"] == "atlas"}
            atlas_links = {e["id"] for e in mapped["edges"] if e["from"] in atlas_ids or e["to"] in atlas_ids}
            self.assertTrue(atlas_links)
            page.uncheck("#geo")
            page.click("#choose")
            page.check('#choices input[value="atlas"]')
            page.click("#apply")
            self.assertFalse(errors)
            bookmark = page.url
            self.assertIn("extension=atlas", bookmark)
            for entry in ("chooser", "bookmark"):
                with self.subTest(entry=entry):
                    if entry == "bookmark":
                        page.goto(bookmark)
                        page.wait_for_selector("#choose:enabled")
                    self.assertTrue(page.is_checked("#geo"))
                    self.assertTrue(page.is_disabled("#geo"))
                    self.assertEqual(page.get_attribute("#explorer", "href"), "explorer.html")
                    atlas = json.loads(download("json"))
                    self.assertEqual({e["id"] for e in atlas["edges"]}, atlas_links)

            page.goto(url + "?extension=microelectronics")
            page.wait_for_selector("#choose:enabled")
            self.assertEqual(page.get_attribute("#explorer", "href"), "explorer.html?extension=microelectronics")
            page.select_option("#scope", "inside")
            selected = json.loads(download("json"))
            self.assertEqual(selected["collections"], ["exercise-world-microelectronics"])
            self.assertEqual(len(selected["edges"]), 203)
            page.check("#fold")
            xml = ElementTree.fromstring(download("graphml"))
            self.assertEqual(len(xml.findall("./{*}graph/{*}edge")), len(selected["edges"]))
            self.assertEqual(xml.find("{*}graph").get("edgedefault"), "directed")
            self.assertEqual(ElementTree.fromstring(download("svg")).tag, "{http://www.w3.org/2000/svg}svg")
            self.assertFalse(errors)
            browser.close()
