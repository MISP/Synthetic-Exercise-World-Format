"""Check the staged H17 exercise and its worked-event export checker."""

import json
from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "misp-exercise" / "examples"
check = runpy.run_path(str(EXAMPLES / "check_nacre_04.py"))["check"]


def event(name):
    return json.loads((EXAMPLES / f"nacre-04-{name}.json").read_text(encoding="utf-8"))["Event"]


class MediaReviewTests(unittest.TestCase):
    def test_rounds(self):
        starter, worked = event("starter"), event("worked")
        self.assertNotIn("Opinion", starter)
        self.assertNotIn("Relationship", starter)
        values = [a["value"] for a in starter["Attribute"]]
        for number in range(1, 4):
            card = EXAMPLES / f"nacre-04-update-{number}.txt"
            values.extend(line for line in card.read_text(encoding="utf-8").splitlines() if " | " in line)
        self.assertEqual(values, [a["value"] for a in worked["Attribute"]])

        posts = ROOT / "extensions/social-posts/clusters/exercise-world-social-posts.json"
        by_id = {p["meta"]["record-id"][0]: p for p in json.loads(posts.read_text(encoding="utf-8"))["values"]}
        for value in values:
            if value.startswith("PS-"):
                key, when, _, text = value.split(" | ")
                self.assertEqual(text, by_id[key]["description"])
                self.assertEqual(when, by_id[key]["meta"]["published-at"][0][:16].replace("T", " ") + " UTC")

    def test_review_rows_and_endpoints(self):
        seen = set()
        for data, count in [(event("starter"), 6), (event("worked"), 16)]:
            self.assertFalse(data["published"])
            self.assertEqual(data["distribution"], "0")
            self.assertEqual(1 + len(data["Attribute"]) + len(data["Note"]), count)
            records = {data["uuid"]: "Event"}
            for kind in ("Attribute", "Note", "Opinion", "Relationship"):
                for item in data.get(kind, []):
                    self.assertNotIn(item["uuid"], records)
                    records[item["uuid"]] = kind
                    self.assertEqual(item["distribution"], "0")
                    if kind == "Attribute":
                        self.assertFalse(item["to_ids"])
                        self.assertTrue(item["disable_correlation"])
                    else:
                        self.assertEqual(records[item["object_uuid"]], item["object_type"])
                        self.assertEqual(item["object_type"], "Event" if kind == "Note" else "Note")
                    if kind == "Relationship":
                        self.assertEqual(records[item["related_object_uuid"]], item["related_object_type"])
            self.assertTrue(seen.isdisjoint(records))
            seen.update(records)

    def test_export_preserves_note_as_source(self):
        data = event("worked")
        self.assertEqual(len(data["Relationship"]), 14)
        export = {"response": [{"Event": data}]}
        self.assertEqual(list(check(export)), [])
        link = data["Relationship"][0]
        link.update(object_type="Event", object_uuid=data["uuid"])
        errors = list(check(export))
        self.assertTrue(any("object_uuid" in message for message in errors))
        data.pop("Opinion")
        self.assertTrue(any("Missing Opinion" in message for message in check(export)))
