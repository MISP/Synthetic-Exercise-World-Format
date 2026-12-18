"""Check the projection and the geographic bindings of the extension maps."""

import json
import unittest
import xml.etree.ElementTree as ET

from geography.render_maps import Atlas, PANELS, ROOT, SVG, along, render


class ExtensionMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = Atlas(json.loads((ROOT / "geography/nacre.geojson").read_text(encoding="utf-8")))
        cls.maps = {path.parent.name: ET.parse(path).getroot()
                    for path in (ROOT / "extensions").glob("*/*-map.svg")}

    def test_registered_grid(self):
        for panel, (x, y, scale) in PANELS.items():
            for point, pixel in [((0, 0), (945, 481)), ((75, 45), (1289, 258.5)),
                                 ((-180, 90), (65, 42)), ((180, -75), (1741, 802))]:
                with self.subTest(panel=panel, point=point):
                    self.assertEqual(self.atlas.project(panel, point),
                                     (x + pixel[0] * scale, y + pixel[1] * scale))

    def test_segment_crossing_short_southern_band(self):
        line = list(self.atlas.line("compact", [(0, -45), (30, -75)]))
        self.assertEqual(len(line), 3)
        self.assertEqual(line[1], self.atlas.project("compact", (15, -60)))
        self.assertEqual(along([(0, 0), (3, 0), (3, 5)], .5), (3, 1))

    def test_country_outlines_in_every_panel(self):
        countries = {key for key, f in self.atlas.features.items() if f["properties"]["kind"] == "country"}
        guides = (ROOT / "extensions").glob("*/README.md")
        self.assertEqual(set(self.maps), {p.parent.name for p in guides
                         if f"({p.parent.name}-map.svg)" in p.read_text(encoding="utf-8")})
        for name, root in self.maps.items():
            with self.subTest(name=name):
                self.assertEqual(root.get("data-coordinate-reference"), "nacre-atlas-v2")
                panels = [node for node in root.iter() if "data-panel" in node.attrib]
                expected = {"satellite-communications": 4, "satellite-navigation": 2}.get(name, 1)
                self.assertEqual(len(panels), expected)
                for panel in panels:
                    paths = [p for p in panel.iter(f"{{{SVG}}}path") if p.get("data-feature") in countries]
                    self.assertCountEqual([p.get("data-feature") for p in paths], countries)
                    for path in paths:
                        feature = self.atlas.features[path.get("data-feature")]
                        if feature["properties"]["name"] == "Orinthia":
                            self.assertEqual(path.get("d").count(" Z"), 10)
                # A second translation or scale would move a correctly projected feature.
                for parent in root.findall(".//*[@transform]"):
                    self.assertIsNone(parent.find(".//*[@data-feature]"))

    def test_sites_and_routes(self):
        # The civil and data center maps share the water and telecom backbones.
        # Their own aid, power and access contracts are recorded in the guides.
        for name, root in self.maps.items():
            with self.subTest(name=name):
                paths = {p.get("data-feature") for p in root.iter(f"{{{SVG}}}path")}
                markers = {p.get("data-feature") for p in root.iter() if p.tag != f"{{{SVG}}}path"}
                routes = {"civil-humanitarian": "water-supply", "datacenters": "telecom"}.get(name, name)
                for key, feature in self.atlas.features.items():
                    props = feature["properties"]
                    if props["layer"] == routes and props["kind"] == "route":
                        self.assertIn(key, paths, props["name"])
                    if props["layer"] != name:
                        continue
                    if props["kind"] in ("coverage-footprint", "fault-trace"):
                        self.assertIn(key, paths, props["name"])
                    # Towers share airports. Water sources and plants appear in the directory.
                    if feature["geometry"]["type"] == "Point" and props["kind"] not in (
                        "air-traffic-control-unit", "water-source", "water-treatment-plant"
                    ):
                        self.assertIn(key, markers, props["name"])

    def test_regeneration_repairs_moved_features(self):
        root = ET.fromstring(ET.tostring(self.maps["transport"]))
        original = render(self.atlas, root)
        root.find(".//{*}path[@data-feature]").set("d", "M 0,0")
        root.find(".//{*}g[@data-feature]").set("transform", "translate(0 0)")
        self.assertEqual(render(self.atlas, root), original)
