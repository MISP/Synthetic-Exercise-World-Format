"""Run from the repository root with python3 -B -m unittest relationships.test_generate."""

from collections import Counter, defaultdict
import json
import tempfile
import unittest
from pathlib import Path
from uuid import UUID
from xml.etree import ElementTree

from relationships import generate


def uid(n):
    return str(UUID(int=n))


class RelationshipTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.base = self.root / "base.json"
        self.base.write_text(json.dumps({"type": "exercise-world", "values": [
            {"uuid": uid(1), "value": "Country"}
        ]}))
        self.add_group("left", 10, [(11, "terminates"), (20, "owns"), (20, "uses"), (1, "located-in")])
        self.add_group("right", 20, [(10, "uses")])
        self.add_group("isolated", 30, [(1, "located-in")])

    def add_group(self, slug, n, links):
        kind = "exercise-world-" + slug
        folder = self.root / "extensions" / slug
        shared = {"name": slug, "description": "Test", "version": 1, "type": kind}
        values = [{"uuid": uid(n), "value": "Same <name>", "related": [
            {"dest-uuid": uid(target), "type": role} for target, role in links
        ]}]
        if n == 10:
            values.append({"uuid": uid(11), "value": "Route", "related": [
                {"dest-uuid": uid(10), "type": "terminated-by"}
            ]})
        for subdir, fields in [("galaxies", {"uuid": uid(n+2)}),
                               ("clusters", {"uuid": uid(n+3), "values": values})]:
            path = folder / subdir / (kind + ".json")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({**shared, **fields}))

    def test_scopes_and_direction(self):
        data, notes = generate.audit(self.root, self.base)
        groups, pairs = generate.cross_links(data)
        self.assertEqual(len(groups), 3)
        self.assertEqual(len(data["edges"]), 7)
        self.assertEqual(len(data["nodes"]), 5)
        self.assertFalse(notes)
        self.assertEqual(dict(pairs), {
            ("exercise-world-left", "exercise-world-right"): {"owns": 1, "uses": 1},
            ("exercise-world-right", "exercise-world-left"): {"uses": 1},
        })
        outputs = generate.render(data)
        svg = ElementTree.fromstring(outputs["overview.svg"])
        self.assertEqual(len(svg.findall(".//*[@data-source]")), 2)
        self.assertIn("Isolated", outputs["overview.svg"])
        self.assertNotIn("<name>", outputs["explorer.html"])

    def test_bad_links(self):
        for links, error in [
            ([(99, "uses")], "unresolved"),
            ([(20, "uses")], "self-link"),
            ([(10, "uses"), (10, "uses")], "duplicate relationship"),
            ([(10, "")], "invalid type"),
        ]:
            with self.subTest(error=error):
                self.add_group("right", 20, links)
                with self.assertRaisesRegex(ValueError, error):
                    generate.audit(self.root, self.base)

    def test_missing_reverse(self):
        self.add_group("left", 10, [])
        with self.assertRaisesRegex(ValueError, "missing reverse terminates"):
            generate.audit(self.root, self.base)

    def test_microelectronics_product_links(self):
        self.check_product_links("microelectronics")

    def test_chemical_industry_product_links(self):
        self.check_product_links("chemical-industry")

    def check_product_links(self, slug):
        self.add_group(slug, 40, [])
        path = next((self.root / "extensions" / slug / "clusters").glob("*.json"))
        cluster = json.loads(path.read_text())
        cluster["values"].append({"uuid": uid(41), "value": "Product"})
        facility, product = cluster["values"]
        for role, inverse in [("manufactures", "manufactured-by"), ("uses", "used-by")]:
            with self.subTest(role=role):
                facility["related"] = [{"dest-uuid": uid(41), "type": role}]
                product["related"] = []
                path.write_text(json.dumps(cluster))
                with self.assertRaisesRegex(ValueError, "missing reverse " + inverse):
                    generate.audit(self.root, self.base)
                product["related"] = [{"dest-uuid": uid(40), "type": inverse}]
                path.write_text(json.dumps(cluster))
                generate.audit(self.root, self.base)

    def test_duplicate_uuid(self):
        self.add_group("extra", 20, [])
        with self.assertRaisesRegex(ValueError, "duplicate UUID"):
            generate.audit(self.root, self.base)

    def test_metadata_mismatch(self):
        path = next(self.root.glob("extensions/left/galaxies/*.json"))
        obj = generate.read(path)
        obj["version"] += 1
        path.write_text(json.dumps(obj))
        with self.assertRaisesRegex(ValueError, "inconsistent version"):
            generate.audit(self.root, self.base)

    def test_focus_chart_counts_directions_and_scopes(self):
        data, _ = generate.audit(self.root, self.base)
        _, pairs = generate.cross_links(data)
        key = "exercise-world-left"
        svg = ElementTree.fromstring(generate.focus_chart(data, key, pairs))
        controls = {(g.get("data-scope"), g.get("data-source"), g.get("data-target")):
                    g.find("{*}title").text for g in svg.findall(".//*[@data-source]")}
        self.assertEqual(controls["cross", key, ""], "Outgoing · 2")
        self.assertEqual(controls["cross", "", key], "Incoming · 1")
        self.assertEqual(controls["within", key, key], "Internal · 2")
        self.assertEqual(controls["base", key, generate.BASE], "To base world · 1")
        self.assertIn("owns × 1, uses × 1", controls["cross", key, "exercise-world-right"])
        self.assertIn("Right → Left", controls["cross", "exercise-world-right", key])
        isolated = generate.focus_chart(data, "exercise-world-isolated", pairs)
        self.assertEqual(isolated.count("No references in this direction"), 2)

    def test_inventory_and_chart_links(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        groups, _ = generate.cross_links(data)
        rows = {key: [data["groups"][key]["records"], 0, 0, 0, 0] for key in groups}
        for source, _, target in data["edges"]:
            a, b = data["nodes"][source]["group"], data["nodes"][target]["group"]
            if a not in groups:
                continue
            if a == b:
                rows[a][1] += 1
            elif b == generate.BASE:
                rows[a][2] += 1
            elif b in groups:
                rows[a][3] += 1
                rows[b][4] += 1

        guide = (generate.HERE / "README.md").read_text(encoding="utf-8")
        files = generate.render(data)
        for key, counts in rows.items():
            slug = key.removeprefix(generate.PREFIX)
            self.assertIn(f'(explorer.html?extension={slug}) | ' + ' | '.join(map(str, counts)) + ' |', guide)
            self.assertIn(f'<template data-group="{key}">', files["explorer.html"])
        self.assertIn(files["microelectronics.svg"], files["explorer.html"])

    def test_actor_assignments(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        profiles = {uid: set() for uid, item in nodes.items() if item["group"] == generate.ACTORS}
        for src, role, dst in data["edges"]:
            if src in profiles and role == "uses":
                self.assertEqual(nodes[dst]["group"], generate.ATTACK)
                profiles[src].add(nodes[dst]["external_id"])
        self.assertEqual(len(profiles), 20)
        self.assertEqual(len(set.union(*profiles.values())), 35)
        for uid, ids in profiles.items():
            others = set().union(*(v for k, v in profiles.items() if k != uid))
            self.assertEqual(len(ids - others), 1)
            self.assertEqual(len(ids & others), 6)
        _, pairs = generate.cross_links(data)
        self.assertFalse(any(generate.ATTACK in pair for pair in pairs))

    def test_actor_target_matrix(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        profiles = {uid: set() for uid, item in nodes.items() if item["group"] == generate.ACTORS}
        for src, role, dst in data["edges"]:
            if src in profiles and role == "targets":
                profiles[src].add(dst)
        counts = Counter(dst for ids in profiles.values() for dst in ids)
        self.assertEqual(len(counts), 57)
        self.assertEqual(sum(n == 1 for n in counts.values()), 35)
        self.assertEqual(len({nodes[dst]["group"] for dst in counts}), 15)
        for ids in profiles.values():
            self.assertEqual(len(ids), 4)
            self.assertTrue(any(counts[dst] == 1 for dst in ids))
            self.assertTrue(any(counts[dst] > 1 for dst in ids))

        files = generate.render(data)
        matrix = ElementTree.fromstring(files["actor-targets.svg"])
        self.assertIn(files["actor-targets.svg"], files["compare.html"])
        expected = Counter((nodes[src]["value"].split(" · ")[0], nodes[dst]["group"],
                            "U" if counts[dst] == 1 else "S")
                           for src, ids in profiles.items() for dst in ids)
        actual = Counter((cell.get("data-actor"), cell.get("data-group"), mark.text)
                         for cell in matrix.findall(".//*[@data-actor]") for mark in cell.findall("{*}text"))
        self.assertEqual(actual, expected)

    def test_actor_targets_must_reference_other_extensions(self):
        self.base.write_text(json.dumps({"type": generate.BASE, "values": [
            {"uuid": uid(1), "value": "TA-700 Example"}]}))
        attack = generate.read(generate.HERE / "attack.json")["values"][0]
        self.add_group("threat-actors", 40, [(1, "models-role-of")])
        path = next((self.root / "extensions/threat-actors/clusters").glob("*.json"))
        cluster = generate.read(path)
        profile = cluster["values"][0]
        profile["value"] = "TA-700 Example · exercise profile"
        profile["meta"] = {"actor-id": ["TA-700"], "technique-id": [attack["meta"]["external_id"]],
                           "mapping-status": ["synthetic"]}
        profile["related"].append({"type": "uses", "dest-uuid": attack["uuid"]})
        path.write_text(json.dumps(cluster))
        with self.assertRaisesRegex(ValueError, "missing extension targets"):
            generate.audit(self.root, self.base)
        profile["related"].append({"type": "targets", "dest-uuid": uid(1)})
        path.write_text(json.dumps(cluster))
        with self.assertRaisesRegex(ValueError, "target in another extension"):
            generate.audit(self.root, self.base)
        profile["related"][-1]["dest-uuid"] = uid(20)
        path.write_text(json.dumps(cluster))
        generate.audit(self.root, self.base)

    def test_actor_validation(self):
        actors = {uid(1): {"value": "TA-700 Example"}}
        patterns = {uid(2): {"external_id": "T1005"}}
        profile = {"value": "TA-700 Example · exercise profile",
                   "meta": {"actor-id": ["TA-700"], "technique-id": ["T1005"], "mapping-status": ["synthetic"]},
                   "related": [{"type": "models-role-of", "dest-uuid": uid(1)},
                               {"type": "uses", "dest-uuid": uid(2)}]}
        generate.check_profiles([profile], actors, patterns)
        with self.assertRaisesRegex(ValueError, "Missing threat actor"):
            generate.check_profiles([], actors, patterns)
        with self.assertRaisesRegex(ValueError, "distinct base actor"):
            generate.check_profiles([profile, profile], actors, patterns)
        with self.assertRaisesRegex(ValueError, "technique UUIDs"):
            generate.check_profiles([profile], actors, {})
        profile["meta"]["technique-id"] = ["T1039"]
        with self.assertRaisesRegex(ValueError, "ID and UUID mismatch"):
            generate.check_profiles([profile], actors, patterns)

    def test_campaign_coverage_and_timeline(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        links = defaultdict(lambda: defaultdict(set))
        for src, role, dst in data["edges"]:
            links[src][role].add(dst)
        roster = defaultdict(list)
        codes = set()
        for uid, node in data["nodes"].items():
            if node["group"] != generate.CAMPAIGNS:
                continue
            codes.add(node["code"])
            actor, = links[uid]["attributed-to"]
            roster[actor].append(uid)
            self.assertEqual(len(links[uid]["targets"]), 2)
            self.assertEqual(len(links[uid]["uses"]), 4)
        self.assertEqual(len(roster), 20)
        for actor, pair in roster.items():
            first, second = sorted(pair, key=lambda uid: data["nodes"][uid]["start"])
            self.assertLess(data["nodes"][first]["end"], data["nodes"][second]["start"])
            for role in ("targets", "uses"):
                self.assertEqual(links[first][role] | links[second][role], links[actor][role])
            self.assertEqual(len(links[first]["uses"] & links[second]["uses"]), 1)
        files = generate.render(data)
        timeline = ElementTree.fromstring(files["campaigns.svg"])
        bars = [el.get("data-code") for el in timeline.findall(".//*[@data-code]")]
        self.assertCountEqual(bars, codes)
        self.assertIn(files["campaigns.svg"], files["campaigns.html"])

    def test_campaign_validation(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        path = generate.ROOT / "extensions/campaigns/clusters/exercise-world-campaigns.json"
        campaigns = generate.read(path)["values"]
        campaign = campaigns[0]
        for role, message in [("attributed-to", "one actor profile"), ("targets", "out-of-profile targets"),
                              ("uses", "out-of-profile uses")]:
            with self.subTest(role=role):
                edges = [(src, relation, dst if src != campaign["uuid"] or relation != role else uid(99))
                         for src, relation, dst in data["edges"]]
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_campaigns(campaigns, data["nodes"], edges)
        for field, value, message in [("first-seen", "2026-01-01", "reversed date"),
                                      ("technique-id", "T0000", "technique ID and UUID mismatch"),
                                      ("actor-id", "TA-710", "actor ID and UUID mismatch")]:
            with self.subTest(field=field):
                changed = dict(campaign, meta={**campaign["meta"], field: [value]})
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_campaigns([changed], data["nodes"], data["edges"])

    def test_software_matrix(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        software = {uid: node for uid, node in nodes.items() if node["group"] == generate.SOFTWARE}
        self.assertEqual(Counter(node.get("context") for node in software.values()),
                         {"State-sponsored": 7, "Surveillance vendor": 4, "Cybercriminal": 3,
                          "Dual-use tool": 9, None: 2})
        reports = defaultdict(list)
        for src, role, dst in data["edges"]:
            if src in software and nodes[dst]["group"] == generate.CAMPAIGNS:
                self.assertEqual(role, "used-by")
                reports[src].append(nodes[dst]["code"])
        self.assertEqual(sum(map(len, reports.values())), 80)
        files = generate.render(data)
        matrix = ElementTree.fromstring(files["software.svg"])
        rows = matrix.findall(".//*[@data-software]")
        self.assertCountEqual([row.get("data-software") for row in rows], reports.keys())
        for row in rows:
            codes = [t.text.rsplit(" · ", 1)[1] for t in row.findall(".//{*}title")]
            self.assertCountEqual(codes, reports[row.get("data-software")])
        self.assertIn(files["software.svg"], files["campaigns.html"])

    def test_software_validation(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        entries = generate.read(generate.ROOT / "extensions/malware-tools/clusters/exercise-world-malware-tools.json")["values"]
        nodes = data["nodes"]
        for role, group, message in [("used-by", generate.ACTORS, "inconsistent campaign"),
                                     ("creates", generate.SOFTWARE, "inconsistent vendor"),
                                     ("uses", generate.ATTACK, "technique ID and UUID mismatch")]:
            with self.subTest(role=role):
                edges = data["edges"].copy()
                edges.remove(next(e for e in edges if nodes[e[0]]["group"] == generate.SOFTWARE
                                  and e[1] == role and nodes[e[2]]["group"] == group))
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_software(entries, nodes, edges)
        without_tools = [v for v in entries if v["meta"]["entity-type"] != ["exercise-tool"]]
        with self.assertRaisesRegex(ValueError, "one family and one tool"):
            generate.check_software(without_tools, nodes, data["edges"])
        family = entries[0]
        pattern = next(k for k, v in nodes.items() if v.get("external_id") == "T1123")
        family["meta"]["technique-id"].append("T1123")
        with self.assertRaisesRegex(ValueError, "technique missing from related campaigns"):
            generate.check_software(entries, nodes, data["edges"] + [(family["uuid"], "uses", pattern)])

    def test_incident_coverage_and_timeline(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        cases = {u: n for u, n in nodes.items() if n["group"] == generate.INCIDENTS}
        self.assertEqual(len(cases), 120)
        self.assertEqual(Counter(n["severity"] for n in cases.values()),
                         {"low": 25, "moderate": 66, "high": 29})
        refs = defaultdict(list)
        for src, role, dst in data["edges"]:
            if src in cases:
                refs[role].append((src, dst))
        self.assertEqual(Counter(dst for _, dst in refs["attributed-to"]),
                         {u: 6 for u, n in nodes.items() if n["group"] == generate.ACTORS})
        self.assertEqual(len({dst for _, dst in refs["affects"]}), 57)
        self.assertEqual(len(refs["associated-with"]), 160)
        self.assertEqual(sum(cases[src]["reported"] > nodes[dst]["end"] for src, dst in refs["part-of"]), 20)
        files = generate.render(data)
        timeline = ElementTree.fromstring(files["incidents.svg"])
        marks = timeline.findall(".//*[@data-incident]")
        self.assertCountEqual([el.get("data-incident") for el in marks], [n["code"] for n in cases.values()])
        for el in marks:
            self.assertLessEqual(int(el.get("data-occurred")), int(el.get("data-reported")))
        self.assertIn(files["incidents.svg"], files["incidents.html"])

    def test_incident_validation(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        path = generate.ROOT / "extensions/cyber-incidents/clusters/exercise-world-cyber-incidents.json"
        entries = generate.read(path)["values"]
        first = entries[0]
        for field, value, message in [("incident-date", "2024-12-01", "outside campaign window"),
                                      ("reported-date", "2024-12-01", "report precedes incident"),
                                      ("recovery-hours", "0", "inconsistent severity"),
                                      ("attribution-confidence", "unknown", "invalid assessment")]:
            with self.subTest(field=field):
                changed = dict(first, meta={**first["meta"], field: [value]})
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_incidents([changed], data["nodes"], data["edges"])
        for role, message in [("part-of", "campaign ID"), ("attributed-to", "inconsistent attribution"),
                              ("affects", "affected record outside"), ("associated-with", "software outside")]:
            with self.subTest(role=role):
                edges = [(src, rel, first["uuid"] if src == first["uuid"] and rel == role else dst)
                         for src, rel, dst in data["edges"]]
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_incidents(entries, data["nodes"], edges)
        with self.assertRaisesRegex(ValueError, "three incidents"):
            generate.check_incidents(entries[1:], data["nodes"], data["edges"])

    def test_cti_publications_and_matrix(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        reports = {u: n for u, n in nodes.items() if n["group"] == generate.REPORTS and "form" in n}
        self.assertEqual(Counter(n["form"] for n in reports.values()),
                         {"Campaign review": 40, "Case note": 20, "Marketing brief": 20})
        publishers = {s: t for s, r, t in data["edges"] if s in reports and r == "published-by"}
        self.assertEqual(sorted(Counter(publishers.values()).values()), [10] * 8)
        coverage = defaultdict(list)
        for src, role, dst in data["edges"]:
            if src in reports and role == "documents":
                coverage[dst].append(src)
        self.assertEqual(len(coverage), 120)
        for sources in coverage.values():
            self.assertEqual(len(sources), len({publishers[u] for u in sources}))
            self.assertEqual(sum(reports[u]["form"] == "Campaign review" for u in sources), 1)
        mismatches = [n for n in reports.values() if n["claims"] != n["reference"]]
        self.assertEqual(len(mismatches), 12)
        self.assertEqual({n["form"] for n in mismatches}, {"Marketing brief"})
        self.assertEqual(Counter(k for n in mismatches for k in n["claims"] if n["claims"][k] != n["reference"][k]),
                         {"actor": 8, "campaign": 8, "hours": 6})
        files = generate.render(data)
        matrix = ElementTree.fromstring(files["reports.svg"])
        marks = matrix.findall(".//*[@data-report]")
        self.assertCountEqual([el.get("data-report") for el in marks], [n["code"] for n in reports.values()])
        example = matrix.find(".//*[@data-report='IR-003']/{*}title")
        self.assertIn("TA-710", example.text)
        self.assertIn(files["reports.svg"], files["reports.html"])

    def test_cti_validation(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        path = generate.ROOT / "extensions/cti-reports/clusters/exercise-world-cti-reports.json"
        entries = generate.read(path)["values"]
        expected = generate.read(generate.HERE / "report-discrepancies.json")
        nodes, edges = data["nodes"], data["edges"]
        with self.assertRaisesRegex(ValueError, "facilitator key"):
            generate.check_reports(entries, nodes, edges, {})
        for code, field, value, message in [
            ("IR-001", "claimed-recovery-hours", "90", "outside a marketing brief"),
            ("IR-003", "claimed-recovery-hours", "21", "facilitator key"),
            ("IR-003", "claimed-actor-id", "TA-700", "mention mismatch"),
            ("IR-003", "publication-date", "2024-12-01", "published before"),
            ("IR-007", "incident-id", "INC-2025-0008", "incident ID and UUID mismatch"),
            ("IR-007", "provider-id", "CP-99", "publisher mismatch"),
        ]:
            with self.subTest(code=code, field=field):
                changed = [{**v, "meta": {**v["meta"], field: [value]}} if v["meta"].get("report-id") == [code]
                           else v for v in entries]
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_reports(changed, nodes, edges, expected)
        missing = next(e for e in edges if e[1] == "publishes" and nodes[e[0]]["group"] == generate.REPORTS)
        with self.assertRaisesRegex(ValueError, "inconsistent publication"):
            generate.check_reports(entries, nodes, [e for e in edges if e != missing], expected)

    def test_assessment_histories(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        assessments = {u: n for u, n in nodes.items() if n["group"] == generate.ASSESSMENTS}
        self.assertEqual(Counter(n["status"] for n in assessments.values()),
                         {"provisional": 120, "aligned": 28, "contested": 12,
                          "retained": 4, "revised": 6, "unresolved": 2})
        dest = defaultdict(set)
        for src, role, dst in data["edges"]:
            if src in assessments:
                dest[role].add(dst)
        self.assertEqual(len(dest["documents"]), 120)
        self.assertEqual(len(dest["based-on"]), 80)
        self.assertEqual(len(dest["references"]), 8)
        self.assertEqual(Counter(nodes[u]["group"] for u in dest["mentions"]),
                         {generate.ACTORS: 20, generate.CAMPAIGNS: 40})
        self.assertEqual(len(dest["supersedes"]), 52)
        decisions = {n["code"]: n["decision"] for n in assessments.values()}
        self.assertEqual(decisions["AA-0008-1"], {"actor": "TA-710", "campaign": "NC-01"})
        self.assertEqual(decisions["AA-0008-2"], {"campaign": "NC-01"})
        self.assertEqual(decisions["AA-0008-3"], {"actor": "TA-700", "campaign": "NC-01"})
        self.assertEqual(decisions["AA-0098-3"], {})
        self.assertEqual(decisions["AA-0109-3"], {"actor": "TA-705"})
        files = generate.render(data)
        chart = ElementTree.fromstring(files["attribution.svg"])
        contested = [nodes[t]["code"] for s, r, t in data["edges"]
                     if s in assessments and assessments[s]["status"] == "contested" and r == "documents"]
        self.assertCountEqual([row.get("data-case") for row in chart.findall(".//*[@data-case]")], contested)
        self.assertNotIn("<!-- DATA -->", files["attribution.html"])

    def test_assessment_validation(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        path = generate.ROOT / "extensions/attribution-assessments/clusters/exercise-world-attribution-assessments.json"
        entries = generate.read(path)["values"]
        nodes, edges = data["nodes"], data["edges"]
        by_code = {n["code"]: u for u, n in nodes.items() if "code" in n}
        for code, field, value, message in [
            ("AA-0008-1", "assessment-date", "2025-02-06", "assessment date"),
            ("AA-0008-2", "assessed-actor-id", "TA-700", "unsupported actor"),
            ("AA-0008-2", "conflict-fields", "campaign", "inconsistent assessment"),
            ("AA-0008-3", "assessment-status", "retained", "inconsistent assessment"),
            ("AA-0109-3", "assessed-campaign-id", "NC-26", "unsupported campaign"),
        ]:
            with self.subTest(code=code, field=field):
                changed = [{**v, "meta": {**v["meta"], field: [value]}} if v["uuid"] == by_code[code]
                           else v for v in entries]
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_assessments(changed, nodes, edges)
        for role in ("supersedes", "references", "mentions", "based-on"):
            with self.subTest(role=role):
                changed = [e for e in edges if e[:2] != (by_code["AA-0008-3"], role)]
                with self.assertRaisesRegex(ValueError, "evidence or revision chain"):
                    generate.check_assessments(entries, nodes, changed)
        with self.assertRaisesRegex(ValueError, "evidence or revision chain"):
            generate.check_assessments(entries, nodes, edges + [(by_code["AA-0008-1"], "based-on", by_code["IR-007"])])
        with self.assertRaisesRegex(ValueError, "incomplete or extra"):
            generate.check_assessments([e for e in entries if e["uuid"] != by_code["AA-0008-2"]], nodes, edges)

    def test_response_coverage_and_matrix(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        desks = {u: n for u, n in nodes.items() if n["group"] == generate.RESPONSE}
        self.assertEqual(Counter(n["kind"] for n in desks.values()),
                         {"national-cert": 10, "cross-border-cert": 1, "sector-csirt": 6, "sharing-community": 6})
        refs = defaultdict(lambda: defaultdict(set))
        for src, role, dst in data["edges"]:
            refs[src][role].add(dst)
        certs = {u for u in desks if desks[u]["kind"].endswith("-cert")}
        teams = {u for u in desks if desks[u]["kind"] == "sector-csirt"}
        for cohort in (certs, teams):
            assigned = Counter(c for desk in cohort for c in refs[desk]["assigned"])
            self.assertEqual(assigned, {u: 1 for u, n in nodes.items() if n["group"] == generate.INCIDENTS})
        self.assertEqual(len(set.union(*(refs[u]["uses"] for u in certs))), 172)
        self.assertEqual(len(set.union(*(refs[u]["uses"] for u in teams))), 80)
        self.assertEqual(len(set.union(*(refs[u]["references"] for u in teams))), 8)

        files = generate.render(data)
        matrix = ElementTree.fromstring(files["sharing.svg"])
        cells = matrix.findall(".//*[@data-cert]")
        self.assertEqual(len(cells), 37)
        for cell in cells:
            cert, team = cell.get("data-cert"), cell.get("data-team")
            cases = refs[cert]["assigned"] & refs[team]["assigned"]
            forum, = refs[team]["operator-of"]
            released = {case for assessment in refs[forum]["shares"] for case in refs[assessment]["documents"]}
            self.assertEqual([int(t.text) for t in cell.findall(".//{*}tspan")],
                             [len(cases), len(cases & released)])
        self.assertIn(files["sharing.svg"], files["sharing.html"])
        self.assertEqual(Counter(nodes[t]["status"] for u in desks for t in refs[u]["shares"]),
                         {"aligned": 28, "retained": 4, "revised": 6})

    def test_response_assignment_and_circulation_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes, edges = data["nodes"], data["edges"]
        metadata = {}
        for group, _, _, cluster in generate.collections(generate.ROOT):
            if group == generate.RESPONSE:
                entries = cluster["values"]
            metadata.update({v["uuid"]: v.get("meta", {}) for v in cluster["values"]})
        by_code = {n["code"]: u for u, n in nodes.items() if "code" in n}
        for role in ("member-of", "assigned", "coordinates-with", "references", "uses", "shares", "operator-of"):
            with self.subTest(role=role):
                missing = next(e for e in edges if e[1] == role and nodes[e[0]]["group"] == generate.RESPONSE)
                with self.assertRaisesRegex(ValueError, "inconsistent "+role):
                    generate.check_response_teams(entries, nodes, [e for e in edges if e != missing], metadata)
        for code in ("AA-0008-1", "AA-0008-2", "AA-0098-3"):
            with self.subTest(code=code):
                extra = (by_code["IX-01"], "shares", by_code[code])
                with self.assertRaisesRegex(ValueError, "inconsistent shares"):
                    generate.check_response_teams(entries, nodes, edges + [extra], metadata)

    def test_vulnerability_register(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        advisories = {u: n for u, n in nodes.items() if n["group"] == generate.VULNERABILITIES}
        self.assertEqual(Counter(n["kind"] for n in advisories.values()), {"software": 6, "hardware": 6})
        refs = defaultdict(set)
        for src, role, dst in data["edges"]:
            if src in advisories:
                refs[role].add(dst)
        self.assertEqual(refs["mentions"], {u for u, n in nodes.items() if n["group"] == generate.ACTORS})
        self.assertEqual(len(refs["references"]), 24)
        self.assertEqual(len(refs["affects"]), 6)
        files = generate.vulnerability_views(data)
        chart = ElementTree.fromstring(files["vulnerabilities.svg"])
        self.assertCountEqual([row.get("data-gcve") for row in chart.findall(".//*[@data-gcve]")],
                              [n["code"] for n in advisories.values()])
        self.assertIn(files["vulnerabilities.svg"], files["vulnerabilities.html"])

    def test_vulnerability_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes, edges = data["nodes"], data["edges"]
        metadata = {}
        for group, _, _, cluster in generate.collections(generate.ROOT):
            if group == generate.VULNERABILITIES:
                entries = cluster["values"]
            metadata.update({v["uuid"]: v["meta"] for v in cluster["values"] if "meta" in v})
        first = entries[0]
        for field, value, error in [
            ("gcve-id", "GCVE-0-2025-00001", "GCVE ID"),
            ("gcve-id", "GCVE-65534-2024-00001", "GCVE ID"),
            ("published-date", "2025-01-01", "precedes incident"),
            ("fixed-version", first["meta"]["affected-version"][0], "invalid versions"),
        ]:
            with self.subTest(field=field, value=value):
                changed = dict(first, meta={**first["meta"], field: [value]})
                if field == "gcve-id":
                    changed["value"] = value + " · " + first["meta"]["product"][0]
                with self.assertRaisesRegex(ValueError, error):
                    generate.check_vulnerabilities([changed], nodes, edges, metadata)
        with self.assertRaisesRegex(ValueError, "duplicate GCVE"):
            generate.check_vulnerabilities([first, first], nodes, edges, metadata)
        for role, error in [("references", "incident references"), ("mentions", "advisory relationships"),
                            ("associated-with", "advisory relationships"), ("affects", "microelectronics product")]:
            with self.subTest(role=role):
                changed = [e for e in edges if nodes[e[0]]["group"] != generate.VULNERABILITIES or e[1] != role]
                with self.assertRaisesRegex(ValueError, error):
                    generate.check_vulnerabilities(entries, nodes, changed, metadata)

    def test_media_review_register(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        media = {k: v for k, v in nodes.items() if v["group"] == generate.MEDIA}
        self.assertEqual(Counter(v["kind"] for v in media.values()), {
            "media-company": 12, "media-outlet": 12, "media-review": 16, "disinformation-campaign": 3,
        })
        files = generate.media_views(data)
        chart = ElementTree.fromstring(files["media.svg"])
        ids = [row.get("data-review") for row in chart.findall(".//*[@data-review]")]
        self.assertCountEqual(ids, [v["code"] for v in media.values() if v["kind"] == "media-review"])
        rows = json.loads(files["media.html"].split('id="data">')[1].split('</script>')[0])
        self.assertCountEqual(ids, [r["code"] for r in rows])
        self.assertEqual(len({r["country"]["uuid"] for r in rows}), 10)
        self.assertEqual(len({r["incident"]["uuid"] for r in rows}), len(rows))
        self.assertEqual({r["finding"] for r in rows if r["partner"]["value"] == "Estuary Memory"},
                         {"error", "editorial pressure", "disinformation"})
        for row in rows:
            self.assertEqual(bool(row["campaign"]), row["finding"] == "disinformation")
        notices = [r for r in rows if "H17" in r["summary"]]
        self.assertEqual({r["code"] for r in notices}, {"MR-04", "MR-07"})
        self.assertEqual({r["report"]["code"] for r in notices}, {"IR-009"})
        self.assertEqual({r["campaign"]["code"] for r in notices}, {"MD-01"})

    def test_media_review_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes, edges = data["nodes"], data["edges"]
        metadata = {}
        for group, _, _, cluster in generate.collections(generate.ROOT):
            if group == generate.MEDIA:
                entries = cluster["values"]
            metadata.update({v["uuid"]: v.get("meta", {}) for v in cluster["values"]})
        ids = {v["code"]: k for k, v in nodes.items() if "code" in v}
        for source, role, target, reason in [
            ("MR-04", "references", "IR-001", "does not cite"),
            ("MR-15", "part-of", "MD-03", "unexpected media"),
            ("MD-01", "targets", "MO-01", "campaign targets"),
            ("MO-01", "mentions", "MC-01", "invalid mentions"),
            ("MC-01", "business-relations", "MO-01", "commercial partner"),
        ]:
            with self.subTest(source=source, role=role):
                changed = [e for e in edges if e[:2] != (ids[source], role)]
                changed.append((ids[source], role, ids[target]))
                with self.assertRaisesRegex(ValueError, reason):
                    generate.check_media(entries, nodes, changed, metadata)
        uid = ids["MR-04"]
        metadata[uid] = dict(metadata[uid], **{"review-date": ["2025-03-03"]})
        with self.assertRaisesRegex(ValueError, "chronology"):
            generate.check_media(entries, nodes, edges, metadata)

    def test_social_account_comparisons(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        files = generate.social_views(data)
        chart = ElementTree.fromstring(files["social.svg"])
        payload = json.loads(files["social.html"].split('id="data">')[1].split('</script>')[0])
        directory = {item["uuid"]: item for item in payload["directory"]}
        rows = {item["code"]: item for item in payload["rows"]}
        self.assertEqual(len(directory), 24)
        self.assertEqual(len({r["platform"]["uuid"] for r in directory.values()}), 4)
        self.assertEqual(len({r["company"]["uuid"] for r in directory.values()}), 12)
        self.assertEqual(sum("community" in r for r in directory.values()), 12)
        self.assertCountEqual([row.get("data-case") for row in chart.findall(".//*[@data-case]")], rows.keys())
        self.assertEqual(Counter(r["authenticity"] for r in rows.values()),
                         {"fake": 10, "verified": 3, "unresolved": 3})
        self.assertEqual(len({r["review"]["uuid"] for r in rows.values()}), 16)
        self.assertEqual({("actor" in r, "campaign" in r) for r in rows.values()},
                         {(False, False), (True, False), (False, True), (True, True)})
        for r in rows.values():
            self.assertEqual(r["value"].split(" · ")[1], directory[r["original"]]["identity"]["name"])
        self.assertEqual(rows["SR-04"]["campaign"], rows["SR-07"]["campaign"])
        self.assertEqual(rows["SR-04"]["attribution-date"], "2025-03-11")
        self.assertNotIn("actor", rows["SR-07"])
        self.assertNotIn("campaign", rows["SR-15"])
        self.assertNotEqual(rows["SR-09"]["actor"]["uuid"], rows["SR-11"]["actor"]["uuid"])

    def test_social_evidence_constraints(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes, edges = data["nodes"], data["edges"]
        metadata = {}
        for group, _, _, cluster in generate.collections(generate.ROOT):
            if group == generate.SOCIAL:
                entries = cluster["values"]
            metadata.update({v["uuid"]: v.get("meta", {}) for v in cluster["values"]})
        ids = {v["code"]: k for k, v in nodes.items() if "code" in v}
        for source, role, target, reason in [
            ("SR-04", "part-of", "MD-02", "campaign mismatch"),
            ("SR-04", "impersonates", "MO-07", "wrong impersonated"),
            ("SR-04", "references", "MR-07", "inconsistent newsroom"),
            ("SR-04", "attributed-to", "MC-01", "invalid attributed-to"),
            ("SR-15", "operated-by", "SI-02", "unexpected social"),
            ("SR-02", "operated-by", "MC-03", "wrong newsroom"),
            ("SI-01", "mentions", "SP-01", "invalid mentions"),
            ("SC-01", "hosted-by", "SI-01", "invalid hosted-by"),
        ]:
            with self.subTest(source=source, role=role):
                changed = [e for e in edges if e[:2] != (ids[source], role)]
                changed.append((ids[source], role, ids[target]))
                with self.assertRaisesRegex(ValueError, reason):
                    generate.check_social(entries, nodes, changed, metadata)
        uid = ids["SR-04"]
        for field, value, reason in [
            ("first-seen", "2025-02-01", "identity dates"),
            ("attribution-date", "2025-02-08", "unsupported attribution"),
            ("campaign-date", "2025-03-05", "unsupported campaign"),
            ("attribution-evidence", "", "empty attribution-evidence"),
        ]:
            with self.subTest(field=field):
                changed = {**metadata, uid: {**metadata[uid], field: [value]}}
                with self.assertRaisesRegex(ValueError, reason):
                    generate.check_social(entries, nodes, edges, changed)

    def test_post_trails(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        files = generate.post_views(data)
        stories = json.loads(files["posts.html"].split('id="data">')[1].split('</script>')[0])
        posts = {p["code"]: p for story in stories for p in story["posts"]}
        self.assertEqual(len({s["review"]["uuid"] for s in stories}), 16)
        self.assertEqual(Counter(s["campaign"]["code"] for s in stories if s["campaign"]),
                         {"MD-01": 2, "MD-02": 2, "MD-03": 2})
        self.assertEqual(Counter(p["form"] for p in posts.values()),
                         {"claim": 16, "share": 48, "question": 17, "context": 14, "correction": 8})
        self.assertEqual(len({p["account"]["uuid"] for p in posts.values()}), 40)
        self.assertEqual(len({p["operator"]["uuid"] for p in posts.values() if p["operator"]}), 24)
        self.assertIsNone(posts["PS-04-1"]["operator"])
        self.assertEqual(posts["PS-04-5"]["operator"]["name"], "Estuary Bulletin Co")
        self.assertEqual(posts["PS-04-6"]["sources"], ["PS-04-5"])
        crossings = 0
        for story in stories:
            chart = ElementTree.fromstring(story["chart"])
            rows = story["posts"]
            self.assertEqual([g.get("data-post") for g in chart.findall(".//*[@data-post]")],
                             [p["code"] for p in rows])
            paths = [(src, p["code"]) for p in rows for src in p["sources"]]
            self.assertCountEqual([(e.get("data-from"), e.get("data-to")) for e in chart.findall(".//*[@data-to]")],
                                  paths)
            crossings += sum(posts[a]["platform"] != posts[b]["platform"] for a, b in paths)
            if story["code"] == "PN-04":
                self.assertEqual(story["chart"], files["posts.svg"])
        self.assertEqual(crossings, 90)

    def test_post_provenance(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes, edges = data["nodes"], data["edges"]
        entries = next(cluster["values"] for group, _, _, cluster in generate.collections(generate.ROOT)
                       if group == generate.POSTS)
        ids = {v["code"]: k for k, v in nodes.items() if "code" in v}
        for source, role, target, reason in [
            ("PN-04", "part-of", "MD-02", "campaign does not match"),
            ("PS-04-1", "authored-by", "MC-10", "unexpected post"),
            ("PS-04-1", "hosted-by", "SP-01", "platform does not host"),
            ("PS-04-2", "shared-by", "SI-01", "operator mismatch"),
            ("PS-04-2", "shares", "PS-04-4", "earlier post"),
            ("PS-04-3", "references", "PS-01-1", "same narrative"),
            ("PS-04-6", "shares", "PS-04-1", "share changed source text"),
        ]:
            with self.subTest(source=source, role=role):
                changed = [e for e in edges if e[:2] != (ids[source], role)]
                changed.append((ids[source], role, ids[target]))
                with self.assertRaisesRegex(ValueError, reason):
                    generate.check_posts(entries, nodes, changed)

    def test_criminal_group_evidence(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        groups = {uid for uid, item in nodes.items() if item.get("kind") == "criminal-group"}
        partners = {dst for src, role, dst in data["edges"] if src in groups and role == "cooperates-with"}
        self.assertEqual(len(groups), 6)
        self.assertEqual(len(partners), 6)
        self.assertEqual(len({nodes[p]["value"].split(" ", 1)[1] for p in partners}), 3)
        chart = ElementTree.fromstring(generate.criminal_group_chart(data))
        text = list(chart.itertext())
        for partner in partners:
            self.assertIn(nodes[partner]["value"].split()[0], text)
        for group in groups:
            self.assertIn(nodes[group]["value"].split(" · ")[1], text)
        self.assertEqual(sum("Impersonation" in line for line in text), 2)
        self.assertEqual(sum("Shared operator" in line for line in text), 2)

    def test_criminal_group_review_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        metadata = {}
        for collection, _, _, cluster in generate.collections(generate.ROOT):
            metadata.update({obj["uuid"]: obj.get("meta", {}) for obj in cluster["values"]})
            if collection == generate.CRIME:
                entries = cluster["values"]
        nodes, edges = data["nodes"], set(data["edges"])
        ids = {n["value"].split(" · ")[0]: uid for uid, n in nodes.items()}
        group = ids["CG-01"]
        # Sharing an alias and a malware family does not make the actors interchangeable.
        actor, = [dst for src, role, dst in edges if src == group and role == "cooperates-with"]
        swapped = edges - {(group, "cooperates-with", actor)}
        swapped.add((group, "cooperates-with", ids["TA-711 Silver Mantis"]))
        with self.assertRaisesRegex(ValueError, "inconsistent intelligence"):
            generate.check_criminal_groups(entries, nodes, swapped, metadata)
        # A licence holder named by an impersonator is only a reference in the review.
        unsafe = edges | {(ids["CG-02"], "associated-with", ids["Fairbank Growers"])}
        with self.assertRaisesRegex(ValueError, "unexpected direct"):
            generate.check_criminal_groups(entries, nodes, unsafe, metadata)
        metadata[ids["GR-02"]]["finding"] = ["Shared operator"]
        with self.assertRaisesRegex(ValueError, "inconsistent registry"):
            generate.check_criminal_groups(entries, nodes, edges, metadata)

    def test_finance_directory(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        views = generate.finance_views(data)
        directory = json.loads(views["finance.html"].split('id="data">')[1].split('</script>')[0])
        chart = list(ElementTree.fromstring(views["finance.svg"]).itertext())
        self.assertEqual(len(directory["banks"]), 10)
        self.assertEqual(len(directory["partners"]), 12)
        for bank in directory["banks"]:
            for key in ("name", "supervisor", "cert"):
                self.assertIn(bank[key], chart)
        self.assertEqual([n["state"] for n in directory["notices"]],
                         ["member bulletin", "member bulletin", "team only"])
        self.assertEqual(Counter(r["finding"] for r in directory["reviews"]),
                         {"confirmed": 2, "under review": 2, "excluded": 2})
        for operator in [*directory["banks"], *directory["notices"], directory["settlement"]]:
            self.assertTrue(any(tag.startswith("financial:services=") for tag in operator["tags"]))

    def test_finance_reporting_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        metadata = {}
        for collection, _, _, cluster in generate.collections(generate.ROOT):
            metadata.update({obj["uuid"]: obj.get("meta", {}) for obj in cluster["values"]})
            if collection == generate.FINANCE:
                entries = cluster["values"]
        nodes, edges = data["nodes"], set(data["edges"])
        ids = {n["code"]: uid for uid, n in nodes.items() if n["group"] == generate.FINANCE}
        for src, role, dst, error in (
                ("IX-07", "shares", "FN-03", "ISAC"),
                ("IX-07", "shares", "AM-01", "ISAC"),
                ("AM-04", "releasable-to", "IX-07", "restricted review"),
                ("AM-01", "reports-to", "FR-01", "restricted review"),
                ("BK-04", "regulated-by", "FR-03", "supervisor"),
                ("BK-04", "uses-payment-processor", "PP-01", "uses-payment-processor"),
                ("FN-03", "releasable-to", "IX-07", "circulation")):
            with self.subTest(src=src, role=role, dst=dst), self.assertRaisesRegex(ValueError, error):
                generate.check_finance(entries, nodes, edges | {(ids[src], role, ids[dst])}, metadata)
        changed = edges - {(ids["FN-02"], "references", ids["PP-02"])}
        changed.add((ids["FN-02"], "references", ids["PP-03"]))
        with self.assertRaisesRegex(ValueError, "incident evidence"):
            generate.check_finance(entries, nodes, changed, metadata)
        group, = (dst for src, role, dst in edges if src == ids["AM-04"] and role == "mentions")
        with self.assertRaisesRegex(ValueError, "explicit finding"):
            generate.check_finance(entries, nodes, edges | {(ids["BK-03"], "identifies", group)}, metadata)
        metadata[ids["AM-04"]]["finding"] = ["confirmed"]
        with self.assertRaisesRegex(ValueError, "identifies"):
            generate.check_finance(entries, nodes, edges, metadata)

    def test_crypto_comparisons(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        views = generate.crypto_views(data)
        rows = json.loads(views["crypto.html"].split('id="data">')[1].split('</script>')[0])
        chart = list(ElementTree.fromstring(views["crypto.svg"]).itertext())
        self.assertEqual(len(rows), 6)
        self.assertEqual({r["destination"]["code"] for r in rows if r["same"]}, {"CW-01", "CW-03", "CW-05"})
        self.assertEqual(Counter(r["state"] for r in rows), {"paid": 3, "unpaid": 2, "disputed": 1})
        self.assertEqual({r["destination"]["symbol"]: r["receipt"]["amount"] for r in rows if r["receipt"]},
                         {"NSHG": "84", "NKLF": "120", "NRLS": "72"})
        for row in rows:
            self.assertIn(row["demand"], chart)
            self.assertIn(row["actor"], chart)
            self.assertIn(row["group"], chart)
            self.assertEqual(bool(row["receipt"]), row["state"] == "paid")
        studio = next(r for r in rows if r["demand"].startswith("RD-06"))
        self.assertEqual((studio["state"], studio["attribution"], studio["same"]), ("paid", "excluded", False))

    def test_crypto_evidence_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        metadata = {}
        for collection, _, _, cluster in generate.collections(generate.ROOT):
            metadata.update({obj["uuid"]: obj.get("meta", {}) for obj in cluster["values"]})
            if collection == generate.CRYPTO:
                entries = cluster["values"]
        nodes, edges = data["nodes"], set(data["edges"])
        ids = {n["code"]: uid for uid, n in nodes.items() if n["group"] in
               {generate.CRYPTO, generate.CRIME, generate.FINANCE}}
        for src, role, old, new, error in (
                ("EX-01", "regulated-by", "FR-10", "FR-05", "jurisdiction"),
                ("CW-01", "uses", "CC-01", "CC-03", "currency unavailable"),
                ("CW-10", "uses", "CC-01", "CC-02", "payer currency"),
                ("RP-01", "sends-to", "CW-01", "CW-02", "settlement evidence"),
                ("WR-01", "identifies", "CG-01", "CG-03", "bank review"),
                ("WR-01", "based-on", "AM-01", "AM-03", "bank review")):
            with self.subTest(src=src, role=role):
                changed = edges.copy()
                changed.remove((ids[src], role, ids[old]))
                changed.add((ids[src], role, ids[new]))
                with self.assertRaisesRegex(ValueError, error):
                    generate.check_crypto(entries, nodes, changed, metadata)
        for code, field, value, error in (
                ("RD-04", "payment-status", "paid", "payment status"),
                ("RD-06", "attribution", "confirmed", "relationships"),
                ("RP-01", "settlement-date", "2025-10-01", "settlement evidence"),
                ("RP-03", "settled-units", "121", "settlement evidence"),
                ("WR-06", "review-date", "2025-11-01", "bank review")):
            uid = ids[code]
            changed = {**metadata, uid: {**metadata[uid], field: [value]}}
            with self.subTest(code=code, field=field), self.assertRaisesRegex(ValueError, error):
                generate.check_crypto(entries, nodes, edges, changed)

    def test_enforcement_directory_and_briefs(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        views = generate.enforcement_views(data)
        directory = json.loads(views["enforcement.html"].split('id="data">')[1].split('</script>')[0])
        offices, cases = directory["offices"], directory["cases"]
        self.assertEqual(len({o["country"] for o in offices}), 10)
        self.assertEqual(len({o["cert"] for o in offices}), 10)
        self.assertEqual(sum(bool(o["exchanges"]) for o in offices), 6)
        self.assertEqual(Counter(c["decision"] for c in cases), {"disseminate": 2, "retain": 2, "close": 2})
        self.assertEqual({c["brief"]["code"] for c in cases if c["brief"]}, {"FB-01", "FB-03"})
        chart = list(ElementTree.fromstring(views["enforcement.svg"]).itertext())
        for case in cases:
            self.assertIn(case["subject"], chart)
            self.assertIn(case["actor"], chart)
            self.assertEqual(bool(case["brief"]), case["decision"] == "disseminate")
        self.assertEqual(chart.count("No brief"), 4)

    def test_enforcement_reporting_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        metadata = {}
        for collection, _, _, cluster in generate.collections(generate.ROOT):
            metadata.update({obj["uuid"]: obj.get("meta", {}) for obj in cluster["values"]})
            if collection == generate.ENFORCEMENT:
                entries = cluster["values"]
        nodes, edges = data["nodes"], set(data["edges"])
        ids = {n["value"].split()[0]: uid for uid, n in nodes.items() if n["group"] in
               {generate.ENFORCEMENT, generate.ACTORS, generate.CRIME, generate.CRYPTO}}
        for src, role, old, new in (
                ("BD-01", "reports-to", "FIU-10", "FIU-04"),
                ("XD-02", "references", "CW-02", "CW-07"),
                ("FAI-02", "based-on", "XD-02", "XD-01"),
                ("FAI-04", "mentions", "CG-04", "CG-03"),
                ("FIU-10", "shares", "FB-01", "BD-01"),
                ("FB-01", "reports-to", "LE-10", "LE-04"),
                ("PI-01", "identifies", "TA-701", "TA-711")):
            with self.subTest(src=src, role=role):
                changed = edges.copy()
                changed.remove((ids[src], role, ids[old]))
                changed.add((ids[src], role, ids[new]))
                with self.assertRaisesRegex(ValueError, "incorrect law enforcement relationships"):
                    generate.check_enforcement(entries, nodes, changed, metadata)
        for code, field, value, error in (
                ("FAI-01", "record-date", "2025-12-06", "FIU finding"),
                ("FAI-05", "disposition", "disseminate", "FIU finding"),
                ("PI-06", "attribution", "confirmed", "inquiry date or attribution"),
                ("FB-03", "record-date", "2025-12-14", "Brief precedes"),
                ("XD-03", "audience", "police", "incorrect audience")):
            uid = ids[code]
            changed = {**metadata, uid: {**metadata[uid], field: [value]}}
            with self.subTest(code=code, field=field), self.assertRaisesRegex(ValueError, error):
                generate.check_enforcement(entries, nodes, edges, changed)

    def test_judicial_register(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        views = generate.judicial_views(data)
        register = json.loads(views["judicial.html"].split('id="data">')[1].split('</script>')[0])
        self.assertEqual(len({o["prosecutor"] for o in register["offices"]}), 10)
        self.assertEqual(len({o["court"] for o in register["offices"]}), 10)
        cases = register["cases"]
        self.assertEqual(len(cases), 6)
        self.assertEqual({c["filing"]["code"] for c in cases if c["group"]}, {"JP-01", "JP-03"})
        applications = [a for case in cases for a in case["applications"].values()]
        self.assertEqual(Counter(a["ruling"]["kind"] for a in applications),
                         {"arrest-warrant": 2, "judicial-refusal": 2, "seizure-order": 3})
        self.assertEqual({a["action"]["code"] for a in applications if a["action"]}, {"AR-01", "SZ-01", "SZ-03"})
        chart = list(ElementTree.fromstring(views["judicial.svg"]).itertext())
        for case in cases:
            self.assertIn(case["filing"]["value"], chart)
        self.assertEqual(chart.count("No execution recorded"), 2)

    def test_judicial_evidence_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        metadata = {}
        for collection, _, _, cluster in generate.collections(generate.ROOT):
            metadata.update({obj["uuid"]: obj.get("meta", {}) for obj in cluster["values"]})
            if collection == generate.JUDICIAL:
                entries = cluster["values"]
        nodes, edges = data["nodes"], set(data["edges"])
        ids = {n["value"].split()[0]: uid for uid, n in nodes.items() if n["group"] in
               {generate.JUDICIAL, generate.ENFORCEMENT, generate.ACTORS, generate.CRIME, generate.CRYPTO}}
        for src, role, old, new, error in (
                ("JP-01", "references", "FB-01", "FB-03", "relationships"),
                ("JP-01", "mentions", "TA-701", "TA-711", "relationships"),
                ("JP-03", "mentions", "CG-03", "CG-04", "relationships"),
                ("WA-01", "identifies", "JS-01", "TA-701", "warrant-subject"),
                ("JA-03", "references", "CW-03", "CW-04", "relationships"),
                ("JH-01", "authored-by", "CT-10", "CT-04", "relationships"),
                ("AR-01", "executes", "AW-01", "WRF-02", "Invalid execution"),
                ("SZ-03", "executed-by", "LE-04", "LE-10", "relationships"),
                ("SZ-01", "references", "JA-01", "JA-03", "relationships")):
            with self.subTest(src=src, role=role):
                changed = edges.copy()
                changed.remove((ids[src], role, ids[old]))
                changed.add((ids[src], role, ids[new]))
                with self.assertRaisesRegex(ValueError, error):
                    generate.check_judicial(entries, nodes, changed, metadata)
        for code, field, value, error in (
                ("JP-03", "record-date", "2025-12-20", "chronology"),
                ("AR-01", "record-date", "2026-01-18", "chronology"),
                ("SO-03", "record-date", "2026-01-12", "chronology"),
                ("JA-06", "units", "200", "amount"),
                ("JP-06", "police-attribution", "confirmed", "attribution")):
            uid = ids[code]
            changed = {**metadata, uid: {**metadata[uid], field: [value]}}
            with self.subTest(code=code, field=field), self.assertRaisesRegex(ValueError, error):
                generate.check_judicial(entries, nodes, edges, changed)

    def test_pivotick_index(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        index = generate.pivotick_index(data)
        self.assertEqual(index, generate.read(generate.HERE / "pivotick-index.json"))
        self.assertEqual(set(index["collections"]), set(data["groups"]) | {generate.BASE, generate.ATTACK})
        records, edges = {}, set()
        for key, source in index["collections"].items():
            cluster = generate.read(generate.HERE / source["url"])
            self.assertEqual(cluster["type"], key)
            for record in cluster["values"]:
                uid = record["uuid"]
                self.assertNotIn(uid, records)
                records[uid] = key
                for link in record.get("related", []):
                    edges.add((uid, link["type"], link["dest-uuid"]))
        self.assertEqual(len(records), index["records"])
        self.assertEqual(len(edges), index["relationships"])
        self.assertTrue(all(dst in records for _, _, dst in edges))
        self.assertEqual({edge for edge in edges if records[edge[0]] != generate.BASE}, set(data["edges"]))
        self.assertEqual(Counter(records.values())[generate.BASE], 60)
        self.assertEqual(len(edges) - len(data["edges"]), 80)

    def test_all_published_outputs(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        for filename, body in generate.render(data).items():
            self.assertEqual((generate.HERE / filename).read_bytes(), body.encode(), filename)
