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

    def test_rare_material_product_links(self):
        self.check_product_links("rare-materials")

    def test_material_contracts_require_both_directions(self):
        for role, inverse in generate.MATERIAL_INVERSES.items():
            with self.subTest(role=role):
                self.add_group("rare-materials", 40, [(1, "located-in"), (50, role)])
                self.add_group("industry", 50, [])
                with self.assertRaisesRegex(ValueError, "missing reverse " + inverse):
                    generate.audit(self.root, self.base)
                self.add_group("industry", 50, [(40, inverse)])
                generate.audit(self.root, self.base)
                self.add_group("rare-materials", 40, [])
                with self.assertRaisesRegex(ValueError, "missing reverse " + role):
                    generate.audit(self.root, self.base)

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

    def test_dns_topology(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        dns = [node for node in data["nodes"].values() if node["group"] == generate.DNS]
        self.assertEqual(len(dns), 104)
        sites = [node["site"] for node in dns if "site" in node]
        self.assertEqual(len(sites), 8)
        self.assertEqual(len({s["facility-id"] for s in sites}), 7)
        delta = [s for s in sites if s["facility-id"] == "DC05"]
        self.assertEqual({s["circuit-id"] for s in delta}, {"C09", "C10"})
        self.assertEqual({(s["facility-entry"], s["feed-id"]) for s in delta}, {("delta-entry", "E07")})
        files = generate.nacre_dns.views(data, generate.HERE)
        ElementTree.fromstring(files["dns.svg"])
        self.assertIn(files["dns.svg"], files["dns.html"])

    def test_dns_validation(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        meta = {}
        for group, _, _, cluster in generate.collections(generate.ROOT):
            meta.update({v["uuid"]: v.get("meta", {}) for v in cluster["values"]})
            if group == generate.DNS:
                entries = cluster["values"]
        ids = {e["meta"]["dns-id"][0]: e["uuid"] for e in entries}
        nodes, edges = data["nodes"], data["edges"]
        for code, field, value in [("RS-01", "ipv4", "10.0.0.1"), ("DX-03", "evidence", ""),
                                   ("DN-02-B", "hostname", "bank.invalid.")]:
            uid = ids[code]
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, field):
                generate.nacre_dns.check(entries, nodes, edges, {**meta, uid: {**meta[uid], field: [value]}})
        for code, role, other in [("RI-01", "connected-via", "RI-03"), ("DN-02-G", "used-by", "DN-01-G"),
                                  ("RC-06", "uses-root", "RC-01"), ("DZ-02", "served-by", "DZ-03")]:
            changed = [(s, r, d) for s, r, d in edges if (s, r) != (ids[code], role)]
            changed.extend((ids[code], r, d) for s, r, d in edges if (s, r) == (ids[other], role))
            with self.subTest(code=code), self.assertRaises(ValueError):
                generate.nacre_dns.check(entries, nodes, changed, meta)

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
        self.assertEqual(len(counts), 156)
        self.assertEqual(sum(n == 1 for n in counts.values()), 114)
        self.assertEqual(len({nodes[dst]["group"] for dst in counts}), 30)
        for ids in profiles.values():
            self.assertEqual(len(ids), 10)
            self.assertEqual(sum(nodes[k]["group"] == generate.DNS for k in ids), 2)
            self.assertTrue({generate.GOVERNMENT, generate.FINANCE} <= {nodes[dst]["group"] for dst in ids})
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
            self.assertEqual(len(links[uid]["targets"]), 5)
            self.assertEqual({k for k in links[uid]["targets"] if data["nodes"][k]["group"] == generate.DNS},
                             {node["dns_target"]})
            self.assertEqual(len(links[uid]["uses"]), 4)
        self.assertEqual(len(roster), 20)
        for actor, pair in roster.items():
            first, second = sorted(pair, key=lambda uid: data["nodes"][uid]["start"])
            self.assertLess(data["nodes"][first]["end"], data["nodes"][second]["start"])
            self.assertTrue(links[first]["targets"].isdisjoint(links[second]["targets"]))
            for role in ("targets", "uses"):
                self.assertEqual(links[first][role] | links[second][role], links[actor][role])
            self.assertEqual(len(links[first]["uses"] & links[second]["uses"]), 1)
        files = generate.render(data)
        timeline = ElementTree.fromstring(files["campaigns.svg"])
        bars = [el.get("data-code") for el in timeline.findall(".//*[@data-code]")]
        self.assertCountEqual(bars, codes)
        self.assertIn(files["campaigns.svg"], files["campaigns.html"])

        rows = json.loads(files["campaigns.html"].split('id="data">')[1].split('</script>')[0])
        cases = Counter((dst, data["nodes"][src]["primary"]) for src, role, dst in data["edges"]
                        if role == "part-of" and data["nodes"][src]["group"] == generate.INCIDENTS)
        for row in rows:
            self.assertEqual(sorted(t["incidents"] for t in row["targets"]), [0, 0, 0, 1, 2])
            for target in row["targets"]:
                self.assertEqual(target["incidents"], cases[row["uuid"], target["uuid"]])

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
        actor = next(dst for src, role, dst in data["edges"]
                     if src == campaign["uuid"] and role == "attributed-to")
        edge = next(e for e in data["edges"] if e[:2] == (campaign["uuid"], "targets"))
        with self.assertRaisesRegex(ValueError, "five targets"):
            generate.check_campaigns(campaigns, data["nodes"], set(data["edges"]) - {edge})
        dns = data["nodes"][campaign["uuid"]]["dns_target"]
        scenario = next(k for k, node in data["nodes"].items() if node.get("kind") == "dns-exercise")
        changed = [(src, role, scenario if dst == dns and src in {actor, campaign["uuid"]} else dst)
                   for src, role, dst in data["edges"]]
        with self.assertRaisesRegex(ValueError, "DNS infrastructure target"):
            generate.check_campaigns(campaigns, data["nodes"], changed)
        with self.assertRaisesRegex(ValueError, "profile targets missing"):
            generate.check_campaigns(campaigns, data["nodes"], set(data["edges"]) | {(actor, "targets", uid(99))})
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

    def test_software_dns_evidence(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        expected = {(dst, src) for src, role, dst in data["edges"]
                    if role == "associated-with" and nodes[src]["group"] == generate.INCIDENTS}
        self.assertEqual(len(expected), 160)
        self.assertEqual(len({case for _, case in expected}), 120)
        subjects = {(software, nodes[case]["dns_target"]) for software, case in expected}
        self.assertEqual(len(subjects), 74)
        self.assertEqual(len({subject for _, subject in subjects}), 34)
        for role, pairs in [("references", expected), ("examines", subjects)]:
            actual = {(s, t) for s, r, t in data["edges"] if nodes[s]["group"] == generate.SOFTWARE and r == role}
            self.assertEqual(actual, pairs)
        page = generate.campaign_views(data)["campaigns.html"]
        reports = json.loads(page.split('id="data">')[1].split('</script>')[0])
        shown, reviews = set(), {}
        for report in reports:
            self.assertEqual(len(report["cases"]), 3)
            for case in report["cases"]:
                incident = nodes[case["uuid"]]
                self.assertEqual(incident["dns_target"], report["dns_target"])
                self.assertEqual(incident["observation"], case["observation"])
                self.assertIn((case["uuid"], "part-of", report["uuid"]), data["edges"])
                for uid in case["software"]:
                    shown.add((uid, case["uuid"]))
                    if case["release"]:
                        release = case["release"]
                        self.assertIn((uid, "mentions", release["uuid"]), data["edges"])
                        reviews[case["code"]] = (report["code"], nodes[uid]["code"],
                                                 release["version"], release["deployed"])
        self.assertEqual(shown, expected)
        self.assertEqual(reviews, {"INC-2025-0050": ("NC-04", "MF03", "4.7.1", True),
                                   "INC-2025-0036": ("NC-15", "MF04", "4.7.0", False)})

    def test_software_validation(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        entries = generate.read(generate.ROOT / "extensions/malware-tools/clusters/exercise-world-malware-tools.json")["values"]
        nodes = data["nodes"]
        for role, group, message in [("used-by", generate.ACTORS, "inconsistent campaign"),
                                     ("references", generate.INCIDENTS, "incident citations"),
                                     ("examines", generate.DNS, "DNS subjects"),
                                     ("mentions", generate.VULNERABILITIES, "resolver advisory"),
                                     ("creates", generate.SOFTWARE, "inconsistent vendor"),
                                     ("uses", generate.ATTACK, "technique ID and UUID mismatch")]:
            with self.subTest(role=role):
                edges = data["edges"].copy()
                edges.remove(next(e for e in edges if nodes[e[0]]["group"] == generate.SOFTWARE
                                  and e[1] == role and nodes[e[2]]["group"] == group))
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_software(entries, nodes, edges)
        # NC-04 names Larch Index, but the Shoal incident itself names only Lilac Folio.
        ids = {n.get("code"): uid for uid, n in nodes.items()}
        for role, target, message in [("references", "INC-2025-0050", "incident citations"),
                                      ("mentions", "GCVE-65534-2025-00013", "resolver advisory")]:
            with self.subTest(role=role), self.assertRaisesRegex(ValueError, message):
                generate.check_software(entries, nodes, data["edges"] + [(ids["TL01"], role, ids[target])])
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
        self.assertEqual(Counter(src for src, _ in refs["affects"]), {uid: 2 for uid in cases})
        primary = {n["primary"] for n in cases.values()}
        secondary = {n["secondary"] for n in cases.values()}
        self.assertEqual((len(primary), len(secondary), len(primary | secondary)), (57, 92, 147))
        self.assertEqual(len({nodes[u]["group"] for u in primary}), 15)
        self.assertEqual(len({nodes[u]["group"] for u in primary | secondary}), 28)
        self.assertEqual(len({n["consequence"] for n in cases.values()}), 120)
        for uid, node in cases.items():
            self.assertEqual({dst for src, dst in refs["affects"] if src == uid},
                             {node["primary"], node["secondary"]})
            self.assertNotEqual(nodes[node["primary"]]["group"], nodes[node["secondary"]]["group"])
        self.assertEqual(len(refs["associated-with"]), 160)
        self.assertEqual(len({n["observation"] for n in cases.values()}), 120)
        self.assertEqual(Counter(n["dns_status"] for n in cases.values()),
                         {"normal": 45, "degraded": 38, "inconclusive": 37})
        examined = {case: nodes[campaign]["dns_target"] for case, campaign in refs["part-of"]}
        self.assertCountEqual(refs["examines"], examined.items())
        self.assertEqual(len({k for k in examined.values() if nodes[k]["kind"] == "dns-root-instance"}), 8)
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
                                      ("attribution-confidence", "unknown", "invalid assessment"),
                                      ("secondary-impact", " ", "missing secondary impact"),
                                      ("dns-status", "compromised", "invalid DNS observation"),
                                      ("dns-observation", " ", "invalid DNS observation"),
                                      ("secondary-record-uuid", first["uuid"], "inconsistent secondary")]:
            with self.subTest(field=field):
                changed = dict(first, meta={**first["meta"], field: [value]})
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_incidents([changed], data["nodes"], data["edges"])
        for role, message in [("part-of", "campaign ID"), ("attributed-to", "inconsistent attribution"),
                              ("examines", "inconsistent DNS subject"),
                              ("affects", "affected record outside"), ("associated-with", "software outside")]:
            with self.subTest(role=role):
                edges = [(src, rel, first["uuid"] if src == first["uuid"] and rel == role else dst)
                         for src, rel, dst in data["edges"]]
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_incidents(entries, data["nodes"], edges)
        nodes = data["nodes"]
        uid = first["uuid"]
        case = nodes[uid]
        edges = set(data["edges"]) - {(uid, "affects", case["secondary"])}
        with self.assertRaisesRegex(ValueError, "inconsistent secondary"):
            generate.check_incidents(entries, nodes, edges)
        same_group = next(k for k, n in nodes.items() if n["group"] == nodes[case["primary"]]["group"]
                          and k != case["primary"])
        changed = dict(first, meta={**first["meta"], "secondary-record-uuid": [same_group]})
        with self.assertRaisesRegex(ValueError, "different extension"):
            generate.check_incidents([changed], nodes, edges | {(uid, "affects", same_group)})
        campaign, = (dst for src, role, dst in edges if src == uid and role == "part-of")
        second = next(dst for src, role, dst in edges
                      if src == campaign and role == "targets" and dst != case["primary"])
        with self.assertRaisesRegex(ValueError, "ambiguous target"):
            generate.check_incidents(entries, nodes, edges | {(uid, "affects", second)})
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

    def test_cti_record_coverage(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        links = defaultdict(lambda: defaultdict(set))
        for src, role, dst in data["edges"]:
            links[src][role].add(dst)
        page = generate.report_views(data)["reports.html"]
        rows = json.loads(page.split('id="data">')[1].split('</script>')[0])
        self.assertEqual(len(rows), 80)
        subjects = set()
        sectors = Counter()
        for row in rows:
            refs = links[row["uuid"]]
            impacts = {(nodes[c]["code"], role, nodes[c][role])
                       for c in refs["documents"] for role in ("primary", "secondary")}
            affected = {uid for _, _, uid in impacts}
            self.assertEqual(refs["covers"], affected)
            dns = {nodes[c]["dns_target"] for c in refs["documents"]}
            self.assertEqual(refs["examines"], dns)
            impacts.update((nodes[c]["code"], "dns", nodes[c]["dns_target"]) for c in refs["documents"])
            if row["form"] == "Campaign review":
                campaign, = {u for c in refs["documents"] for u in links[c]["part-of"]}
                self.assertEqual(refs["references"], links[campaign]["targets"] - affected - dns)
                impacts.update((nodes[campaign]["code"], "context", uid) for uid in refs["references"])
            else:
                self.assertFalse(refs["references"])
            self.assertCountEqual([(t["source"], t["role"], t["uuid"]) for t in row["coverage"]], impacts)
            subjects.update(affected | dns | refs["references"])
            sectors.update({nodes[u]["group"] for u in affected | dns | refs["references"]})
        self.assertEqual((len(subjects), len(sectors)), (218, 30))
        self.assertEqual(sectors[generate.DNS], 80)
        self.assertEqual((sectors[generate.GOVERNMENT], sectors[generate.FINANCE]), (35, 33))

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
        review = next(v["uuid"] for v in entries if v["meta"].get("report-id") == ["IR-007"])
        for role, message in [("covers", "incident impacts"), ("references", "campaign context")]:
            with self.subTest(role=role):
                edge = next(e for e in edges if e[:2] == (review, role))
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_reports(entries, nodes, [e for e in edges if e != edge], expected)
        other = next(k for k, n in nodes.items() if n["group"] == generate.DNS
                     and (review, "examines", k) not in edges)
        with self.assertRaisesRegex(ValueError, "DNS evidence"):
            generate.check_reports(entries, nodes, [*edges, (review, "examines", other)], expected)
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

    def test_assessment_coverage_by_revision(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        links = defaultdict(lambda: defaultdict(set))
        for src, role, dst in data["edges"]:
            links[src][role].add(dst)
        page = generate.assessment_views(data)["attribution.html"]
        cases = json.loads(page.split('id="data">')[1].split('</script>')[0])
        subjects, sectors, roles = set(), Counter(), Counter()
        for case in cases:
            incident = nodes[case["uuid"]]
            for row in case["history"]:
                refs = links[row["uuid"]]
                self.assertEqual(refs["covers"], {incident["primary"], incident["secondary"]})
                reports = refs["based-on"]
                context = {k for r in reports for k in links[r]["references"]}
                self.assertEqual(refs["related-to"], context)
                self.assertEqual(refs["examines"], {incident["dns_target"]})
                self.assertEqual(case["observation"], incident["observation"])
                self.assertEqual(case["dns_status"], incident["dns_status"])
                self.assertCountEqual([t["uuid"] for t in row["coverage"]],
                                      refs["covers"] | refs["examines"] | context)
                for t in row["coverage"]:
                    role = {"context": "references", "dns": "examines"}.get(t["role"], "covers")
                    if role == "examines":
                        self.assertEqual(len(t["reports"]), len(reports))
                    if role == "covers":
                        self.assertEqual(incident[t["role"]], t["uuid"])
                    self.assertCountEqual(t["reports"], [nodes[r]["code"] for r in reports
                                                        if t["uuid"] in links[r][role]])
                    roles[t["role"]] += 1
                    subjects.add(t["uuid"])
                sectors.update({t["slug"] for t in row["coverage"]})
        self.assertEqual(roles, {"primary": 172, "secondary": 172, "context": 272, "dns": 172})
        self.assertEqual((len(subjects), len(sectors)), (218, 30))
        self.assertEqual(len({r["dns_note"] for c in cases for r in c["history"]}), 172)
        self.assertEqual((sectors["government"], sectors["financial-institutions"]), (92, 76))

    def test_assessment_validation(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        path = generate.ROOT / "extensions/attribution-assessments/clusters/exercise-world-attribution-assessments.json"
        entries = generate.read(path)["values"]
        nodes, edges = data["nodes"], data["edges"]
        by_code = {n["code"]: u for u, n in nodes.items() if "code" in n}
        for code, field, value, message in [
            ("AA-0008-1", "dns-status", "degraded", "inconsistent DNS evidence"),
            ("AA-0008-1", "dns-assessment", "", "dns-assessment"),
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
        for role in ("supersedes", "references", "mentions", "based-on", "covers", "related-to", "examines"):
            with self.subTest(role=role):
                changed = [e for e in edges if e[:2] != (by_code["AA-0008-3"], role)]
                with self.assertRaisesRegex(ValueError, "evidence or revision chain"):
                    generate.check_assessments(entries, nodes, changed)
        with self.assertRaisesRegex(ValueError, "evidence or revision chain"):
            generate.check_assessments(entries, nodes, edges + [(by_code["AA-0008-1"], "based-on", by_code["IR-007"])])
        # Campaign context from IR-007 must be absent until the second assessment.
        later = next(t for s, r, t in edges if s == by_code["AA-0008-2"] and r == "related-to")
        with self.assertRaisesRegex(ValueError, "evidence or revision chain"):
            generate.check_assessments(entries, nodes, edges + [(by_code["AA-0008-1"], "related-to", later)])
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
                         {"aligned": 24, "retained": 2, "revised": 6})

    def test_response_coverage_and_refusals(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        links = defaultdict(lambda: defaultdict(set))
        for src, role, dst in data["edges"]:
            links[src][role].add(dst)
        subjects, refused, released = set(), set(), set()
        dns_counts = Counter()
        for uid, node in nodes.items():
            if node["group"] != generate.RESPONSE:
                continue
            refs = links[uid]
            if node["kind"] == "sharing-community":
                drill, = refs["uses"]
                self.assertEqual(nodes[drill]["kind"], "dns-exercise")
                released.update(refs["shares"])
                cases = {c for a in refs["shares"] for c in links[a]["documents"]}
                self.assertEqual({nodes[t]["group"] for t in refs["liaises-with"]},
                                 {generate.GOVERNMENT, generate.FINANCE})
                self.assertFalse(any(uid in links[t]["member-of"] for t in refs["liaises-with"]))
            else:
                cases = refs["assigned"]
                refused.update(refs["withholds"])
            self.assertEqual(refs["covers"], {t for c in cases for t in links[c]["affects"]})
            self.assertEqual(refs["examines"], {nodes[c]["dns_target"] for c in cases})
            self.assertTrue(node["dns_duty"])
            dns_counts[node["kind"]] += len(refs["examines"])
            subjects.update(refs["covers"])
        self.assertEqual((len(subjects), len({nodes[t]["group"] for t in subjects})), (147, 28))
        self.assertEqual(dns_counts, {"national-cert": 35, "cross-border-cert": 5,
                                      "sector-csirt": 64, "sharing-community": 32})
        self.assertEqual((len(refused), len(released)), (6, 32))
        self.assertTrue(refused.isdisjoint(released))
        page = generate.sharing_views(data)["sharing.html"]
        cases = json.loads(page.split('id="data">')[1].split('</script>')[0])["cases"]
        decisions = Counter()
        for c in cases:
            self.assertEqual(c["dns"]["uuid"], nodes[c["uuid"]]["dns_target"])
            self.assertEqual(c["dns_status"], nodes[c["uuid"]]["dns_status"])
            for h in c["history"]:
                if h["uuid"] in refused:
                    decisions[h["refusal"]["authority"]] += 1
                    self.assertFalse(h["shared"])
                    forum, = links[c["team"]]["operator-of"]
                    self.assertTrue(links[forum]["references"].isdisjoint({c["uuid"], *h["reports"]}))
                else:
                    self.assertNotIn("refusal", h)
        self.assertEqual(decisions, {"GovCERT": 4, "Ministry": 2})

    def test_response_assignment_and_circulation_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes, edges = data["nodes"], data["edges"]
        metadata = {}
        for group, _, _, cluster in generate.collections(generate.ROOT):
            if group == generate.RESPONSE:
                entries = cluster["values"]
            metadata.update({v["uuid"]: v.get("meta", {}) for v in cluster["values"]})
        by_code = {n["code"]: u for u, n in nodes.items() if "code" in n}
        for role in ("member-of", "assigned", "coordinates-with", "references", "uses", "shares", "operator-of",
                     "covers", "withholds", "consults", "examines"):
            with self.subTest(role=role):
                missing = next(e for e in edges if e[1] == role and nodes[e[0]]["group"] == generate.RESPONSE)
                with self.assertRaisesRegex(ValueError, "inconsistent "+role):
                    generate.check_response_teams(entries, nodes, [e for e in edges if e != missing], metadata)
        for code in ("AA-0008-1", "AA-0008-2", "AA-0098-3"):
            with self.subTest(code=code):
                extra = (by_code["IX-01"], "shares", by_code[code])
                with self.assertRaisesRegex(ValueError, "inconsistent shares"):
                    generate.check_response_teams(entries, nodes, edges + [extra], metadata)

        # A withheld observation cannot give a forum a DNS link, even when both desks have it.
        extra = (by_code["IX-02"], "examines", by_code["DN-01-B"])
        with self.assertRaisesRegex(ValueError, "inconsistent examines"):
            generate.check_response_teams(entries, nodes, edges + [extra], metadata)
        practice = [(s, role, by_code["DN-01-B"] if s == by_code["IX-06"] and role == "uses" else t)
                    for s, role, t in edges]
        with self.assertRaisesRegex(ValueError, "DNS exercise"):
            generate.check_response_teams(entries, nodes, practice, metadata)
        extra = (by_code["IX-02"], "shares", by_code["AA-0077-2"])
        with self.assertRaisesRegex(ValueError, "inconsistent shares"):
            generate.check_response_teams(entries, nodes, edges + [extra], metadata)
        for cert, field, value, message in [
            ("CE-01", "refusal-reason", "", "invalid refusal"),
            ("CE-01", "withheld-assessment-id", "AA-0077-1", "eligible finding"),
            ("CE-01", "withheld-assessment-id", "AA-0005-2", "assigned CERT"),
            ("CE-05", "refusal-authority", "GM-09", "wrong ministry"),
        ]:
            with self.subTest(cert=cert, field=field):
                changed = [{**v, "meta": {**v["meta"], field: [value]}} if v["uuid"] == by_code[cert]
                           else v for v in entries]
                with self.assertRaisesRegex(ValueError, message):
                    generate.check_response_teams(changed, nodes, edges, metadata)

    def test_vulnerability_register(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        nodes = data["nodes"]
        advisories = {u: n for u, n in nodes.items() if n["group"] == generate.VULNERABILITIES}
        self.assertEqual(Counter(n["kind"] for n in advisories.values()), {"software": 7, "hardware": 6})
        refs = defaultdict(set)
        for src, role, dst in data["edges"]:
            if src in advisories:
                refs[role].add(dst)
        self.assertEqual(refs["mentions"], {u for u, n in nodes.items() if n["group"] == generate.ACTORS})
        self.assertEqual(len(refs["references"]), 26)
        self.assertEqual(len(refs["associated-with"]), 24)
        self.assertEqual(len(refs["examines"]), 22)
        self.assertEqual([nodes[t]["code"] for t in refs["observed-at"]], ["RC-03"])
        self.assertEqual(len(refs["affects"]), 6)
        files = generate.vulnerability_views(data)
        chart = ElementTree.fromstring(files["vulnerabilities.svg"])
        self.assertCountEqual([row.get("data-gcve") for row in chart.findall(".//*[@data-gcve]")],
                              [n["code"] for n in advisories.values()])
        self.assertIn(files["vulnerabilities.svg"], files["vulnerabilities.html"])

        rows = json.loads(files["vulnerabilities.html"].split('id="data">')[1].split('</script>')[0])
        for row in rows:
            self.assertEqual(len(row["cases"]), 2)
            for case in row["cases"]:
                incident = nodes[case["uuid"]]
                self.assertEqual(case["dns_uuid"], incident["dns_target"])
                self.assertEqual(case["observation"], incident["observation"])
                self.assertIn((case["uuid"], "part-of", case["campaign_uuid"]), data["edges"])
                self.assertIn((case["campaign_uuid"], "targets", case["dns_uuid"]), data["edges"])
        lumen = next(r for r in rows if r["product"] == "Lumen L4 CPU")
        self.assertEqual([(nodes[c["dns_uuid"]]["code"], c["dns_status"]) for c in lumen["cases"]],
                         [("RI-01", "degraded"), ("RI-01", "normal")])
        shoal = next(r for r in rows if r["product"] == "Shoal Recursor")
        self.assertEqual([(c["code"], c["campaign_code"], c["deployed"], c["version"]) for c in shoal["cases"]],
                         [("INC-2025-0036", "NC-15", False, "4.7.0"), ("INC-2025-0050", "NC-04", True, "4.7.1")])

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
            ("dns-review", " ", "dns-review"),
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
                            ("examines", "advisory relationships"), ("observed-at", "advisory relationships"),
                            ("associated-with", "advisory relationships"), ("affects", "microelectronics product")]:
            with self.subTest(role=role):
                changed = [e for e in edges if nodes[e[0]]["group"] != generate.VULNERABILITIES or e[1] != role]
                with self.assertRaisesRegex(ValueError, error):
                    generate.check_vulnerabilities(entries, nodes, changed, metadata)

        shoal = next(entry for entry in entries if "supplier" in entry["meta"])
        for field, value, error in [
            ("deployment-incident", "INC-2025-0002", "must be a cited case"),
            ("deployment-incident", "INC-2025-0036", "advisory relationships"),
            ("comparison-version", "4.7.1", "comparison version"),
            ("deployment-evidence", " ", "deployment-evidence"),
        ]:
            with self.subTest(field=field, value=value):
                changed = dict(shoal, meta={**shoal["meta"], field: [value]})
                with self.assertRaisesRegex(ValueError, error):
                    generate.check_vulnerabilities([changed], nodes, edges, metadata)
        other = next(uid for uid, node in nodes.items() if node.get("code") == "RC-08")
        swapped = [(src, role, other if src == shoal["uuid"] and role == "observed-at" else dst)
                   for src, role, dst in edges]
        with self.assertRaisesRegex(ValueError, "advisory relationships"):
            generate.check_vulnerabilities([shoal], nodes, swapped, metadata)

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

    def test_public_service_agreements(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        views = generate.government_views(data)
        register = json.loads(views["government.html"].split('id="data">')[1].split('</script>')[0])
        countries = [c["name"] for c in generate.read(generate.ROOT / "geography/country-codes.json")]
        self.assertEqual([row["country"] for row in register["directory"]], countries)
        for i, row in enumerate(register["directory"], 1):
            self.assertEqual(set(row["offices"]), {"GM", "MO", "CR", "GP"})
            for role, name in row["offices"].items():
                self.assertTrue(name.startswith(f"{role}-{i:02} · "))
        reviews = register["reviews"]
        self.assertEqual(len(reviews), 45)
        for r in reviews:
            i, j = (countries.index(c) + 1 for c in r["countries"])
            self.assertEqual(r["code"], f"GA-{i:02}-{j:02}")
        self.assertEqual(Counter(r["scopes"]["outage-notices"] for r in reviews),
                         {"agreement": 31, "no agreement": 11, "suspended": 3})
        self.assertEqual(Counter(r["scopes"]["certificate-checks"] for r in reviews),
                         {"agreement": 21, "no agreement": 19, "suspended": 5})
        chart = list(ElementTree.fromstring(views["government.svg"]).itertext())
        for country in countries:
            self.assertTrue(any(country in line for line in chart))

    def test_public_service_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        metadata = {}
        for collection, _, _, cluster in generate.collections(generate.ROOT):
            metadata.update({obj["uuid"]: obj["meta"] for obj in cluster["values"]})
            if collection == generate.GOVERNMENT:
                entries = cluster["values"]
        nodes, edges = data["nodes"], set(data["edges"])
        ids = {n["code"]: uid for uid, n in nodes.items() if n["group"] in {generate.GOVERNMENT, generate.RESPONSE}}
        for source, role, target in (
                ("GM-08", "liaises-with", "CE-08"),
                ("MO-08", "consults", "CR-09"),
                ("GA-08-09", "documents", "GM-07"),
                ("GP-08", "cooperates-with", "GP-09"),  # missing reverse link
                ("CR-08", "cooperates-with", "CR-09"),  # no agreement
                ("CR-07", "cooperates-with", "CR-09")):  # suspended
            with self.subTest(source=source, role=role, target=target), self.assertRaisesRegex(ValueError, "relationships"):
                changed = edges ^ {(ids[source], role, ids[target])}
                generate.check_government(entries, nodes, changed, metadata)
        missing = [row for row in entries if row["uuid"] != ids["GA-08-09"]]
        with self.assertRaisesRegex(ValueError, "Missing bilateral"):
            generate.check_government(missing, nodes, edges, metadata)
        country = {n["value"]: uid for uid, n in nodes.items() if n["group"] == generate.BASE}
        changed = edges ^ {(ids["GA-08-09"], "references", country[name])
                           for name in ("Brinax Collective", "Ilyndor")}
        with self.assertRaisesRegex(ValueError, "duplicate country pair"):
            generate.check_government(entries, nodes, changed, metadata)
        providers = {nodes[src]["code"]: dst for src, role, dst in edges
                     if nodes[src]["group"] == generate.GOVERNMENT and role == "uses-telecom-provider"}
        changed = edges ^ {(ids["GP-08"], "uses-telecom-provider", providers[code]) for code in ("GP-08", "GP-09")}
        with self.assertRaisesRegex(ValueError, "domestic telecom"):
            generate.check_government(entries, nodes, changed, metadata)
        with self.assertRaisesRegex(ValueError, "invalid certificate-checks"):
            metadata[ids["GA-08-09"]]["certificate-checks"] = ["unknown"]
            generate.check_government(entries, nodes, edges, metadata)

    def test_intelligence_directory(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        views = generate.intelligence_views(data)
        directory = json.loads(views["intelligence.html"].split('id="data">')[1].split('</script>')[0])
        agencies = directory["agencies"]
        self.assertEqual(Counter(a["branch"] for a in agencies), {"civilian": 10, "military": 10})
        self.assertEqual(len(directory["reviews"]), 24)
        self.assertEqual(Counter(e["decision"] for e in directory["examples"]), {"eligible": 4, "withheld": 4})
        chart = list(ElementTree.fromstring(views["intelligence.svg"]).itertext())
        for agency in agencies:
            self.assertTrue(any(agency["country"] in line for line in chart))
            self.assertEqual(bool(agency["force"]), agency["branch"] == "military")
        sharing = json.loads(generate.sharing_views(data)["sharing.html"].split('id="data">')[1].split('</script>')[0])
        finance = json.loads(generate.finance_views(data)["finance.html"].split('id="data">')[1].split('</script>')[0])
        roster = Counter(sharing["directory"][uid]["code"] for forum in sharing["forums"].values()
                         for uid in forum["members"] if data["nodes"][uid]["group"] == generate.INTELLIGENCE)
        self.assertEqual(sum(roster.values()), 24)
        self.assertEqual([name.split()[0] for name in finance["intelligence"]], ["CI-05", "CI-07"])
        roster.update(name.split()[0] for name in finance["intelligence"])
        self.assertEqual(roster, Counter(a["code"] for a in agencies for _ in a["memberships"]))

    def test_intelligence_sharing_errors(self):
        data, _ = generate.audit(generate.ROOT, generate.HERE / "base.json")
        metadata = {}
        for collection, _, _, cluster in generate.collections(generate.ROOT):
            metadata.update({obj["uuid"]: obj.get("meta", {}) for obj in cluster["values"]})
            if collection == generate.INTELLIGENCE:
                entries = cluster["values"]
        nodes, edges = data["nodes"], set(data["edges"])
        ids = {n["code"]: uid for uid, n in nodes.items()
               if n["group"] in {generate.INTELLIGENCE, generate.FINANCE, generate.RESPONSE}}
        for src, role, dst, error in (
                ("CI-01", "cooperates-with", "CI-08", "bilateral"),
                ("MI-01", "cooperates-with", "MI-02", "bilateral"),
                ("CI-01", "cooperates-with", "CI-04", "bilateral"),
                ("CI-02", "cooperates-with", "CI-01", "bilateral"),
                ("MI-07", "member-of", "IX-07", "membership"),
                ("CI-02", "liaises-with", "CE-01", "CERT"),
                ("IC-01", "documents", "CI-03", "cooperation review"),
                ("ID-08", "releasable-to", "CI-01", "release decision"),
                ("ID-01", "releasable-to", "CI-02", "release decision")):
            with self.subTest(src=src, role=role, dst=dst), self.assertRaisesRegex(ValueError, error):
                changed = edges ^ {(ids[src], role, ids[dst])}
                generate.check_intelligence(entries, nodes, changed, metadata)
        metadata[ids["ID-01"]]["product"] = ["impact summary"]
        with self.assertRaisesRegex(ValueError, "release decision"):
            generate.check_intelligence(entries, nodes, edges, metadata)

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
