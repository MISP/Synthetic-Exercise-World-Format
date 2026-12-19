"""Optional Chromium tests. Run python3 -m unittest scripts.test_navigation with Playwright installed."""

import csv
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

    def test_campaign_targets(self):
        page = self.page
        page.goto(self.root + "relationships/campaigns.html?extension=government")
        self.assertEqual(page.locator("#choice option").count(), 20)
        page.select_option("#target", label="GM-01 · Asterin Ministry of Union Services · Government")
        self.assertEqual(page.locator("#choice option").count(), 2)
        page.select_option("#choice", "NC-01")
        self.assertIn("Government · Reported only", page.inner_text("#details"))
        self.assertIn("Electricity · 1 incident", page.inner_text("#details"))
        page.select_option("#coverage", "affected")
        self.assertTrue(page.is_disabled("#export"))
        page.select_option("#coverage", "reported")
        page.select_option("#extension", "financial-institutions")
        self.assertEqual(page.input_value("#target"), "")
        self.assertEqual(page.locator("#choice option").count(), 20)
        page.select_option("#target", label="BK-01 · North Gate Bank · Finance")
        self.assertEqual(page.input_value("#choice"), "NC-11")
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            row, = csv.DictReader(stream)
        index = row["target_uuids"].split(" | ").index(page.input_value("#target"))
        self.assertEqual(row["target_extensions"].split(" | ")[index], "financial-institutions")
        self.assertEqual(row["target_incident_counts"].split(" | ")[index], "0")
        page.click('button[type="reset"]')
        page.wait_for_function("document.querySelector('#choice').length === 40")
        self.assertEqual(page.locator("#target option").count(), 157)

    def test_sharing_refusals_and_member_export(self):
        page = self.page
        page.goto(self.root + "relationships/sharing.html?audience=GovCERT")
        self.assertEqual(page.locator("#choice option").count(), 4)
        page.select_option("#audience", "Ministry")
        self.assertEqual(page.locator("#choice option").count(), 2)
        self.assertIn("GM-08", page.inner_text(".refused"))
        page.select_option("#audience", "")
        page.select_option("#extension", "government")
        self.assertEqual(page.locator("#choice option").count(), 16)
        page.select_option("#role", "primary")
        self.assertTrue(page.is_disabled("#export"))
        page.select_option("#role", "secondary")
        page.select_option("#extension", "financial-institutions")
        self.assertEqual(page.locator("#choice option").count(), 15)
        page.select_option("#record", label="BK-01 · North Gate Bank")
        page.fill("#cutoff", "2025-09-29")
        self.assertIn("Team pair only", page.inner_text(".status"))
        self.assertNotIn("consent", page.inner_text("#details"))
        page.fill("#cutoff", "2025-09-30")
        self.assertIn("GovCERT", page.inner_text(".refused"))
        self.assertIn("consent", page.inner_text(".refused"))
        page.select_option("#community", label="IX-02 · Signal Exchange")
        self.assertTrue(page.is_disabled("#members"))
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            row, = csv.DictReader(stream)
        self.assertIn("bank.asterin.test.", row["dns_record"])
        self.assertEqual(row["dns_status"], "normal")
        self.assertTrue(row["dns_observation"])
        self.assertEqual(row["withheld_assessment"], "AA-0077-2")
        self.assertEqual(row["decision_date"], "2025-09-30")
        self.assertEqual(row["member_bulletin"], "")
        page.click('button[type="reset"]')
        page.wait_for_function("document.querySelector('#choice').length === 120")
        self.assertTrue(page.is_disabled("#members"))
        page.select_option("#community", label="IX-02 · Signal Exchange")
        with page.expect_download() as download:
            page.click("#members")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            members = list(csv.DictReader(stream))
        self.assertEqual(len(members), 4)
        self.assertEqual({r["community"] for r in members}, {"IX-02 · Signal Exchange"})
        self.assertTrue({"INC-2025-0077", "INC-2025-0036"}.isdisjoint(r["incident"] for r in members))
        self.assertNotIn("refusal_reason", members[0])
        self.assertNotIn("reports", members[0])
        self.assertFalse({"dns_observation", "dns_assessment", "dns_uuid"} & members[0].keys())
        approved = next(r for r in members if r["incident"] == "INC-2025-0005")
        self.assertIn("NS-03-B", approved["dns_record"])
        self.assertEqual(approved["dns_status"], "degraded")

    def test_dns_assessments_and_community_training(self):
        page = self.page
        page.goto(self.root + "relationships/attribution.html?extension=dns")
        self.assertEqual(page.locator("#record option").count(), 35)
        page.select_option("#dnsStatus", "normal")
        self.assertIn("45 incidents · 58 assessments", page.inner_text("#counts"))
        page.fill("#query", "0008")
        page.fill("#cutoff", "2025-02-07")
        self.assertIn("DNS evidence · normal · IR-003", page.inner_text(".subject.match"))
        self.assertNotIn("IR-007", page.inner_text("#detail"))
        page.fill("#cutoff", "2025-03-10")
        self.assertIn("IR-003, IR-007", page.inner_text(".subject.match"))
        self.assertIn("generation record", page.inner_text(".subject.match"))
        page.goto(self.root + "relationships/sharing.html?extension=dns")
        page.select_option("#dnsStatus", "degraded")
        self.assertIn("38 incidents · 13 member bulletins · 3 refusals", page.inner_text("#counts"))
        page.select_option("#dnsStatus", "")
        page.select_option("#community", label="IX-06 · Civic Exchange")
        self.assertEqual(page.locator("#choice option").count(), 9)
        self.assertTrue(page.is_disabled("#members"))
        page.get_by_text("Community DNS exercise").click()
        page.get_by_text("DX-04 · One island, two answers").click()
        self.assertEqual(page.input_value("#choice"), "DX-04")
        self.assertTrue(page.is_hidden("#answer"))

    def test_attribution_coverage_by_date(self):
        page = self.page
        page.goto(self.root + "relationships/attribution.html?extension=financial-institutions")
        self.assertIn("68 incidents · 76 assessments", page.inner_text("#counts"))
        page.fill("#query", "0005")
        page.fill("#cutoff", "2025-01-26")
        self.assertEqual(page.locator(".step").count(), 1)
        self.assertIn("RidgePay", page.inner_text(".subject.match"))
        self.assertNotIn("IR-008", page.inner_text("#detail"))
        page.select_option("#extension", "government")
        self.assertTrue(page.is_disabled("#export"))
        self.assertNotIn("Caelum Ministry", page.inner_text("#record"))
        page.fill("#cutoff", "2025-03-03")
        page.select_option("#role", "context")
        page.select_option("#record", label="GM-03 · Caelum Ministry of Plateau Administration")
        self.assertIn("Campaign only · Government · IR-008", page.inner_text(".subject.match"))
        self.assertEqual(page.locator(".step").count(), 2)
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            early, later = csv.DictReader(stream)
        self.assertEqual(early["matches_evidence_filters"], "no")
        self.assertEqual(early["coverage_roles"], "primary | secondary | dns")
        self.assertEqual(early["dns_status"], "degraded")
        self.assertIn("earlier version", early["dns_assessment"])
        self.assertNotEqual(early["dns_assessment"], later["dns_assessment"])
        self.assertEqual(early["dns_observation"], later["dns_observation"])
        self.assertNotIn("IR-008", early["coverage_reports"])
        self.assertEqual(later["matches_evidence_filters"], "yes")
        pos = later["covered_uuids"].split(" | ").index(page.input_value("#record"))
        self.assertEqual(later["coverage_reports"].split(" | ")[pos], "IR-008")
        page.click('[data-assessment="AA-0005-1"]')
        self.assertNotIn("Caelum Ministry", page.inner_text("#detail"))
        page.select_option("#report", label="IR-002 · Coverage maps recalled")
        self.assertTrue(page.is_disabled("#export"))
        page.click('button[type="reset"]')
        page.wait_for_function("document.querySelectorAll('.step').length === 172")
        self.assertEqual(page.locator("#record option").count(), 219)

    def test_report_coverage(self):
        page = self.page
        page.goto(self.root + "relationships/reports.html?extension=financial-institutions")
        self.assertEqual(page.locator("#choice option").count(), 33)
        page.select_option("#record", label="BK-01 · North Gate Bank")
        self.assertEqual(page.locator("#choice option").count(), 3)
        page.select_option("#role", "context")
        self.assertEqual(page.input_value("#choice"), "IR-017")
        self.assertIn("Campaign only", page.inner_text(".record.match"))
        page.select_option("#role", "secondary")
        self.assertEqual(page.locator("#choice option").count(), 2)
        page.select_option("#choice", "IR-050")
        self.assertIn("Secondary impact", page.inner_text(".record.match"))
        page.select_option("#extension", "government")
        self.assertEqual(page.input_value("#record"), "")
        self.assertEqual(page.locator("#choice option").count(), 19)
        page.select_option("#choice", "IR-025")
        self.assertEqual(page.locator(".record.match").count(), 2)
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            row = next(r for r in csv.DictReader(stream) if r["report"].startswith("IR-025"))
        self.assertNotIn("register_actor", row)
        sources = [source for record, source in zip(row["covered_records"].split(" | "),
                                                    row["coverage_sources"].split(" | "))
                   if record.endswith("Polar Counter")]
        self.assertEqual(sources, ["INC-2025-0017", "INC-2025-0030"])
        page.select_option("#incident", page.locator('#incident option:has-text("INC-2025-0038")').get_attribute("value"))
        self.assertTrue(page.is_disabled("#export"))
        page.click('button[type="reset"]')
        page.wait_for_function("document.querySelector('#choice').length === 80")
        self.assertEqual(page.locator("#record option").count(), 219)
        page.click("#check")
        page.check("#only")
        self.assertEqual(page.locator("#choice option").count(), 12)

    def test_incident_impacts(self):
        page = self.page
        page.goto(self.root + "relationships/incidents.html")
        self.assertEqual(page.locator("#choice option").count(), 120)
        self.assertEqual(page.locator("#extension option").count(), 30)
        page.select_option("#role", "downstream")
        page.select_option("#extension", "Finance")
        self.assertEqual(page.locator("#choice option").count(), 15)
        page.select_option("#target", label="PP-02 · RidgePay")
        self.assertEqual(page.input_value("#choice"), "INC-2025-0005")
        self.assertIn("BlueBridge Networks", page.inner_text("#details"))
        self.assertIn("coverage review", page.inner_text(".consequence"))
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            row, = csv.DictReader(stream)
        self.assertEqual(row["affected_record"], "BlueBridge Networks")
        self.assertEqual(row["secondary_record"], "PP-02 · RidgePay")
        self.assertEqual(row["secondary_uuid"], page.input_value("#target"))
        self.assertIn("coverage review", row["secondary_impact"])

        page.select_option("#extension", "Government")
        self.assertEqual(page.input_value("#target"), "")
        self.assertEqual(page.locator("#choice option").count(), 16)
        page.select_option("#extension", "Transport")
        page.select_option("#target", label="Coast Terminal")
        self.assertEqual(page.input_value("#choice"), "INC-2025-0112")
        page.select_option("#role", "")
        self.assertEqual(page.locator("#choice option").count(), 5)
        page.select_option("#role", "target")
        self.assertEqual(page.locator("#choice option").count(), 4)
        self.assertNotIn("INC-2025-0112", page.inner_text("#choice"))
        page.click('button[type="reset"]')
        page.wait_for_function("document.querySelector('#choice').length === 120")
        page.fill("#query", "RidgePay")
        self.assertEqual(page.input_value("#choice"), "INC-2025-0005")

    def test_dns_vulnerability_evidence(self):
        page = self.page
        page.goto(self.root + "relationships/vulnerabilities.html?gcve=GCVE-65534-2025-00013")
        self.assertEqual(page.inner_text("#counts"), "1 of 13 advisories")
        page.fill("#until", "2025-05-15")
        self.assertTrue(page.is_disabled("#export"))
        page.fill("#until", "2025-05-16")
        page.select_option("#dns", label="RC-03 · Caelum validating resolver")
        page.select_option("#campaign", label="NC-15 · April Dispatch")
        self.assertTrue(page.is_disabled("#export"))
        page.select_option("#campaign", label="NC-04 · Pale Relay")
        page.select_option("#dns_status", "degraded")
        self.assertIn("Affected release confirmed · 4.7.1", page.inner_text("#details"))
        self.assertIn("Comparison release · 4.7.0", page.inner_text("#details"))
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([(r["incident"], r["installed_version"], r["matches_case_filters"]) for r in rows],
                         [("INC-2025-0036", "4.7.0", "false"), ("INC-2025-0050", "4.7.1", "true")])
        self.assertEqual(rows[0]["observed_at_uuid"], "")
        self.assertEqual(rows[1]["observed_at_uuid"], rows[1]["dns_uuid"])
        page.click("button[type=reset]")
        page.wait_for_function("document.querySelector('#choice').options.length === 13")
        page.select_option("#choice", "GCVE-65534-2025-00013")
        page.click('a[href="campaigns.html?campaign=NC-04"]')
        self.assertEqual(page.input_value("#query"), "NC-04")
        self.assertEqual(page.locator("#choice option").count(), 1)

    def test_dns_software_evidence(self):
        page = self.page

        def evidence():
            with page.expect_download() as download:
                page.click("#exportEvidence")
            with download.value.path().open(encoding="utf-8", newline="") as stream:
                return list(csv.DictReader(stream))

        page.goto(self.root + "relationships/campaigns.html?view=software&evidence=supply")
        self.assertEqual(page.inner_text("#count"), "2 of 40 campaigns")
        self.assertIn("Affected release confirmed", page.inner_text("#cases"))
        page.click("#cases summary")
        self.assertIn("software supply-chain compromise", page.inner_text("#cases"))
        self.assertCountEqual([(r["campaign"], r["software"][:4], r["release_role"],
                                r["installed_version"]) for r in evidence()],
                              [("NC-04", "MF03", "affected", "4.7.1"), ("NC-15", "MF04", "comparison", "4.7.0")])
        page.select_option("#choice", "NC-15")
        self.assertIn("Comparison release", page.inner_text("#cases"))
        page.locator('#cases a[href*="incident="]').click()
        page.get_by_text("MF04 · Ochre Bell", exact=True).last.click()
        self.assertEqual(page.input_value("#choice"), "NC-15")
        self.assertEqual(page.locator("#cases article").count(), 2)
        page.select_option("#dnsStatus", "supply")
        page.locator('#cases a[href*="gcve="]').click()
        self.assertEqual(page.input_value("#choice"), "GCVE-65534-2025-00013")
        page.goto(self.root + "relationships/campaigns.html?view=software&software=TL01&evidence=supply")
        self.assertTrue(page.is_disabled("#exportEvidence"))
        page.select_option("#dnsStatus", "normal")
        rows = evidence()
        self.assertTrue(rows)
        self.assertTrue(all(r["software"].startswith("TL01") and r["dns_status"] == "normal" for r in rows))
        page.click("button[type=reset]")
        page.wait_for_function("document.querySelector('#choice').options.length === 40")
        rows = evidence()
        self.assertEqual(len(rows), 160)
        self.assertEqual(len({r["incident_uuid"] for r in rows}), 120)
        self.assertEqual(sum(bool(r["advisory_uuid"]) for r in rows), 2)

    def test_dns_campaign_evidence(self):
        page = self.page
        page.goto(self.root + "relationships/campaigns.html?extension=dns")
        self.assertEqual(page.locator("#choice option").count(), 40)
        page.select_option("#coverage", "reported")
        self.assertTrue(page.is_disabled("#export"))
        page.select_option("#coverage", "dns")
        page.select_option("#choice", "NC-17")
        page.get_by_text("Read incident observations").click()
        self.assertEqual(page.locator("#choice option").count(), 3)
        page.select_option("#dns_status", "degraded")
        self.assertEqual(page.input_value("#choice"), "INC-2025-0001")
        self.assertIn("portal.ilyndor.test.", page.inner_text("#details"))
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            case, = csv.DictReader(stream)
        self.assertEqual(case["dns_status"], "degraded")
        page.goto(self.root + "relationships/reports.html?extension=dns")
        self.assertEqual(page.locator("#choice option").count(), 80)
        page.select_option("#choice", "IR-004")
        self.assertEqual(page.locator(".record.match").count(), 3)
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            report = next(r for r in csv.DictReader(stream) if r["report"].startswith("IR-004"))
        self.assertIn(case["dns_uuid"], report["covered_uuids"].split(" | "))
        self.assertEqual(report["dns_statuses"], "degraded | normal | inconclusive")
        self.assertEqual(report["dns_observations"].split(" | ")[0], case["dns_observation"])
        page.goto(self.root + "relationships/incidents.html?extension=dns")
        self.assertEqual(page.locator("#target option").count(), 35)
        page.select_option("#dns_status", "inconclusive")
        self.assertEqual(page.locator("#choice option").count(), 37)

    def test_dns_tabletop(self):
        page = self.page
        page.goto(self.root + "relationships/dns.html?case=DX-03#exercise")
        self.assertEqual(page.locator("#choice option").count(), 10)
        self.assertIn("portal.caelum.test.", page.inner_text("#path"))
        self.assertTrue(page.is_hidden("#answer"))
        page.click("#reveal")
        self.assertIn("GovCERT withholds", page.inner_text("#answer"))
        with page.expect_download() as download:
            page.click("#export")
        with download.value.path().open(encoding="utf-8", newline="") as stream:
            brief, = csv.DictReader(stream)
        self.assertEqual(brief["code"], "DX-03")
        self.assertFalse({"finding", "response", "sharing"}.intersection(brief))
        page.select_option("#choice", "DX-02")
        self.assertTrue(page.is_hidden("#answer"))
        self.assertIn("LM-02", page.inner_text("#path"))
        self.assertIn("Finance CSIRT", page.inner_text("#path"))
        page.select_option("#choice", "DX-08")
        self.assertEqual(page.input_value("#instance"), "RI-02")
        self.assertIn("DeltaReach", page.inner_text("#siteInfo"))
        page.set_viewport_size({"width": 390, "height": 850})
        page.locator('[data-site="RI-08"]').last.click()
        self.assertIn("Tidegrid Fiber", page.inner_text("#siteInfo"))
        self.assertIn("delta-entry", page.inner_text("#siteInfo"))
        self.assertTrue(page.evaluate("document.body.scrollWidth <= innerWidth"))

    def test_public_services(self):
        page = self.page
        page.goto(self.root + "relationships/government.html?review=GA-08-09")
        self.assertEqual(page.locator("#matrix button").count(), 90)
        self.assertEqual(page.inner_text("#code"), "GA-08-09")
        self.assertEqual(page.locator("#decisions span").all_text_contents(), ["Agreement", "No agreement"])
        self.assertIn("CE-05 · Neruva CERT", page.inner_text("#services"))
        self.assertIn("DeltaReach", page.inner_text("#services"))
        page.select_option("#service", "certificate-checks")
        self.assertEqual(page.locator('#matrix button[aria-pressed=true]').all_text_contents(), ["N", "N"])
        page.click('button[title="Brinax Collective / Ilyndor · suspended"]')
        self.assertEqual(page.inner_text("#code"), "GA-07-09")
        self.assertIn("Suspended", page.inner_text("#decisions"))
        page.set_viewport_size({"width": 390, "height": 850})
        page.select_option("#country", "Neruva Federation")
        page.select_option("#partner", "Quenari League")
        self.assertEqual(page.locator("#decisions span").all_text_contents(), ["No agreement", "No agreement"])
        self.assertEqual(page.evaluate("document.documentElement.scrollWidth"), 390)
        page.click('button[type="reset"]')
        self.assertEqual(page.inner_text("#code"), "GA-01-02")
        self.assertEqual(page.input_value("#service"), "outage-notices")

    def test_intelligence_matrix(self):
        page = self.page
        page.goto(self.root + "relationships/intelligence.html")
        self.assertEqual(page.locator("#matrix button").count(), 90)
        self.assertIn("Eligible for direct release", page.inner_text("#result"))
        page.select_option("#product", "impact summary")
        self.assertIn("Withhold direct release", page.inner_text("#result"))
        page.select_option("#branch", "military")
        self.assertIn("Military · suspended", page.inner_text("#detail"))
        self.assertIn("Asterin Orbital Service", page.inner_text("#services"))
        page.click('button[title="Asterin Union → Orinthia · unassessed"]')
        self.assertIn("No recorded authority", page.inner_text("#result"))
        for index, community in ((6, "IX-04"), (8, "IX-01")):
            page.select_option("#example", index=index)
            self.assertIn("Withhold direct release", page.inner_text("#result"))
            self.assertIn("Shared communities · " + community, page.inner_text("#detail"))
        page.click('button[type="reset"]')
        page.wait_for_selector("#result.eligible")
        self.assertIn("CI-01 → CI-02", page.inner_text("#result"))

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

    def test_atlas_mouse_navigation(self):
        page = self.page
        page.goto(self.root + "geography/atlas.html")
        page.click("#clear")
        atlas = page.locator("#map")
        original = atlas.get_attribute("viewBox")
        marker = page.locator(".feature").filter(has_text="Asterin Prime").locator(".point")

        def center():
            box = marker.bounding_box()
            return (box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)

        def check_position(x, y):
            actual_x, actual_y = center()
            self.assertAlmostEqual(actual_x, x, delta=1)
            self.assertAlmostEqual(actual_y, y, delta=1)

        x, y = map(round, center())
        page.mouse.move(x, y)
        page.mouse.wheel(0, -120)
        page.wait_for_function("document.querySelector('#map').viewBox.baseVal.width < 360")
        check_position(x, y)
        self.assertEqual(page.evaluate("window.scrollY"), 0)

        # Keep the marker under the mouse even when zooming partway through a drag.
        page.mouse.down()
        page.mouse.move(x + 40, y + 30, steps=4)
        check_position(x + 40, y + 30)
        width = atlas.evaluate("map => map.viewBox.baseVal.width")
        page.mouse.wheel(0, 120)
        page.wait_for_function("w => document.querySelector('#map').viewBox.baseVal.width > w", arg=width)
        page.mouse.move(x + 70, y + 50, steps=3)
        page.mouse.up()
        check_position(x + 70, y + 50)
        self.assertTrue(page.is_hidden("#details strong"))
        page.mouse.click(x + 70, y + 50)
        self.assertEqual(page.inner_text("#details strong"), "Asterin Prime")
        page.click("#reset")
        self.assertEqual(atlas.get_attribute("viewBox"), original)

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
