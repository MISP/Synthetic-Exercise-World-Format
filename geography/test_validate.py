"""Run from the repository root with python3 -B -m unittest geography.test_validate."""

import unittest

from geography import validate


class CountryCodeTests(unittest.TestCase):
    def setUp(self):
        atlas = validate.load(validate.HERE / "nacre.geojson")
        self.countries = {f["properties"]["name"]: f for f in atlas["features"]
                          if f["properties"]["kind"] == "country"}
        flags = validate.load(validate.ROOT / "extensions/country-flags/clusters/exercise-world-country-flags.json")
        self.flags = {f["uuid"]: f for f in flags["values"]}

    def test_pronunciation_clips(self):
        guide = (validate.HERE / "README.md").read_text(encoding="utf-8")
        for name in ["Nacre", *self.countries]:
            with self.subTest(name=name):
                clip = "pronunciation/" + name.lower().replace(" ", "-") + ".mp3"
                self.assertIn(f"[{name}]({clip})", guide)
                self.assertGreater((validate.HERE / clip).stat().st_size, 0)

    def test_codes_match_published_index(self):
        readme = (validate.ROOT / "README.md").read_text(encoding="utf-8")
        rows = validate.country_codes(self.countries, self.flags)
        self.assertEqual(len(rows), 10)
        for index, row in enumerate(rows, 1):
            self.assertEqual(row["numeric"], str(900 + index))
            self.assertIn(f"| {index} | {row['name']} |", readme)
            self.assertIn("| {name} | {alpha2} | {alpha3} | {numeric} |".format(**row), readme)

    def test_invalid_assignments(self):
        # Change both sources so a flag mismatch cannot mask an invalid code.
        country = self.countries["Asterin Union"]
        flag = next(f for f in self.flags.values() if validate.targets(f, "represents") == [country["id"]])
        for field, value in [("alpha2", "AU"), ("alpha3", "XVE"), ("numeric", "036"), ("numeric", "902")]:
            with self.subTest(field=field, value=value):
                original = country["properties"][field]
                country["properties"][field] = value
                flag["meta"]["country-" + field] = [value]
                with self.assertRaises(AssertionError):
                    validate.country_codes(self.countries, self.flags)
                country["properties"][field] = original
                flag["meta"]["country-" + field] = [original]

    def test_flags_must_match_country_uuid(self):
        first, second, *_ = self.flags.values()
        first["meta"]["country-alpha2"] = second["meta"]["country-alpha2"]
        with self.assertRaises(AssertionError):
            validate.country_codes(self.countries, self.flags)


class PoliticalMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.atlas = validate.load(validate.HERE / "nacre.geojson")
        cls.countries = {f["properties"]["country"]: f["geometry"] for f in cls.atlas["features"]
                         if f["properties"]["kind"] == "country"}

    def test_printed_grid(self):
        ref = self.atlas["coordinate_reference"]
        self.assertEqual(ref["id"], "nacre-atlas-v2")
        grid = ref["map_grid"]
        self.assertEqual(grid["image"], "planet_nacre_official_map.png")
        with (validate.ROOT / "images" / grid["image"]).open("rb") as image:
            image.seek(16)  # PNG IHDR width and height in pixels
            for key in ("width", "height"):
                self.assertEqual(int.from_bytes(image.read(4), "big"), grid[key])
        self.assertEqual(grid["interval_degrees"], 30)
        self.assertEqual(grid["longitude_x"], [65, 210, 353, 519, 665, 806, 945, 1082, 1222, 1356, 1493, 1630, 1741])
        self.assertEqual(grid["latitude_y"], [42, 184, 333, 481, 624, 765, 839])

    def test_land_and_channels(self):
        for point, expected in [
            ([-55, 45], "Asterin Union"), ([0, 75], "Soreth Dominion"),
            ([15, 41], "Caelum Protectorate"), ([-30, 8], "Velkar Republic"),
            ([45, 7], "Thyros Commonwealth"), ([-18, -22], "Ilyndor"),
            ([-48, -42], "Quenari League"), ([40, -26], "Neruva Federation"),
            ([30, -54], "Brinax Collective"), ([64, 46], "Orinthia"),
            ([69, 69], "Orinthia"), ([46, 44], "Orinthia"),
            ([52, 45], None), ([73, 53], None), ([10, 0], None),
        ]:
            with self.subTest(point=point):
                owners = [name for name, g in self.countries.items() if validate.contains(g, point)]
                self.assertEqual(owners, [expected] if expected else [])

    def test_coasts_and_transport(self):
        # Shared borders appear twice, with opposite winding. The remaining
        # edges form coasts, including the inland sea and island channels.
        edges = set()
        for country in self.countries.values():
            for polygon in validate.polygons(country):
                for ring in polygon:
                    corners = list(map(tuple, ring))
                    for edge in zip(corners, corners[1:]):
                        self.assertNotIn(edge, edges)
                        edges.add(edge)
        coast = [(a, b) for a, b in edges if (b, a) not in edges]
        for feature in self.atlas["features"]:
            p = feature["properties"]
            mode = p.get("transport_mode")
            if mode not in {"road", "rail", "sea"}:
                continue
            with self.subTest(route=p["name"]):
                points = feature["geometry"]["coordinates"]
                crossings = sum(validate.segments_intersect(a, b, c, d)
                                for a, b in zip(points, points[1:]) for c, d in coast)
                self.assertEqual(crossings, 2 if mode == "sea" else 0)


class RareMaterialsTests(unittest.TestCase):
    def setUp(self):
        atlas = validate.load(validate.HERE / "nacre.geojson")
        self.features = {f["id"]: f for f in atlas["features"]}
        self.countries = {f["properties"]["country"]: f for f in atlas["features"]
                          if f["properties"]["kind"] == "country"}
        cluster = validate.ROOT / "extensions/rare-materials/clusters/exercise-world-rare-materials.json"
        self.records = {r["uuid"]: r for r in validate.load(cluster)["values"]}

    def check(self):
        validate.check_rare_materials(self.features, self.countries, self.records)

    def test_shared_customer(self):
        self.check()
        campus = next(key for key, f in self.features.items()
                      if f["properties"]["name"] == "Delta Cloud Campus")
        suppliers = {r["meta"]["material"][0] for r in self.records.values()
                     if campus in validate.targets(r, "supplies")}
        self.assertEqual(suppliers, {"Lithium", "Germanium"})

    def test_product_and_site_must_agree_on_customers(self):
        packs = next(r for r in self.records.values() if r["value"] == "Reedbank backup battery packs")
        packs["related"].remove(next(edge for edge in packs["related"] if edge["type"] == "used-by"))
        with self.assertRaises(AssertionError):
            self.check()

    def test_wrong_freight_corridor(self):
        # Change both sources to a real freight route with the wrong terminals.
        site = next(r for r in self.records.values() if r["value"] == "Windpath Refinery")
        route = next(key for key, f in self.features.items() if f["properties"].get("route_id") == "D03")
        self.features[site["uuid"]]["properties"]["corridor_id"] = route
        next(e for e in site["related"] if e["type"] == "uses-transport-route")["dest-uuid"] = route
        with self.assertRaises(AssertionError):
            self.check()
