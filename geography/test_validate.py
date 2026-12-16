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
