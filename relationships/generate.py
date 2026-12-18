#!/usr/bin/env python3
"""Audit Synthetic Exercise World relationships and render a static and searchable graph."""

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path
from uuid import UUID

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = "exercise-world"
PREFIX = BASE + "-"
ACTORS = PREFIX + "threat-actors"
CAMPAIGNS = PREFIX + "campaigns"
SOFTWARE = PREFIX + "malware-tools"
INCIDENTS = PREFIX + "cyber-incidents"
REPORTS = PREFIX + "cti-reports"
ASSESSMENTS = PREFIX + "attribution-assessments"
RESPONSE = PREFIX + "response-teams"
JUDICIAL = PREFIX + "judicial-proceedings"
ENFORCEMENT = PREFIX + "law-enforcement"
CRYPTO = PREFIX + "cryptocurrencies"
FINANCE = PREFIX + "financial-institutions"
CRIME = PREFIX + "criminal-groups"
POSTS = PREFIX + "social-posts"
SOCIAL = PREFIX + "social-media"
MEDIA = PREFIX + "media"
VULNERABILITIES = PREFIX + "vulnerabilities"
ATTACK = "mitre-attack-pattern"

# These roles have a specific inverse in the local model. Generic roles such
# as "supplies" and "part-of" have different meanings in different collections.
INVERSES = {
    "regulated-by": "regulates",
    "uses-payment-processor": "processes-payments-for",
    "terminated-by": "terminates",
    "serves-facility": "connected-via",
    "powers-facility": "powered-via",
    "uses-type": "used-on",
    "served-by": "serves",
    "within-control-area": "covers",
    "supported-by": "supports",
    "includes-site": "part-of-profile",
    "supplies-raw-water-to": "treats-water-from",
    "supplies-treated-water-to": "receives-treated-water-from",
    "visible-at": "sees-in-snapshot",
    "monitors": "observed-by",
}
INVERSES.update({b: a for a, b in INVERSES.items()})
# Check these roles within the chemical industry and microelectronics catalogues.
PRODUCT_INVERSES = {
    "manufactures": "manufactured-by",
    "manufactured-by": "manufactures",
    "uses": "used-by",
    "used-by": "uses",
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def required(obj, key, location):
    value = obj.get(key) if isinstance(obj, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{location}: missing or invalid {key}")
    return value


def identifier(record, key, location):
    value = required(record, key, location)
    try:
        if str(UUID(value)) == value:
            return value
    except ValueError:
        pass
    raise ValueError(f"{location}: invalid {key} {value!r}")


def collections(root):
    """Match both directions so an orphan definition cannot disappear from the audit."""
    folders = [root, *sorted(p for p in (root / "extensions").iterdir() if p.is_dir())]
    for folder in folders:
        names = {p.name for kind in ("galaxies", "clusters") for p in (folder / kind).glob("*.json")}
        if folder != root and not names:
            raise ValueError(f"{folder}: no galaxy or cluster collection")
        for name in sorted(names):
            galaxy, cluster = (read(folder / kind / name) for kind in ("galaxies", "clusters"))
            for key in ("type", "name", "description", "version"):
                if not cluster.get(key) or cluster[key] != galaxy.get(key):
                    raise ValueError(f"{folder}/{name}: missing or inconsistent {key}")
            kind = required(cluster, "type", name)
            if not kind.startswith(PREFIX) or name != kind + ".json":
                raise ValueError(f"{folder}/{name}: inconsistent galaxy type {kind}")
            yield kind, folder == root, galaxy, cluster


def check_profiles(profiles, actors, patterns):
    """Match the two upstream identities independently of local profile UUIDs."""
    seen = set()
    for profile in profiles:
        links = profile["related"]
        base = [r["dest-uuid"] for r in links if r["type"] == "models-role-of"]
        if len(base) != 1 or base[0] not in actors or base[0] in seen:
            raise ValueError(f"{profile['value']}: expected one distinct base actor")
        seen.add(base[0])
        actor = actors[base[0]]
        meta = profile["meta"]
        if meta.get("mapping-status") != ["synthetic"]:
            raise ValueError(f"{profile['value']}: missing synthetic assignment label")
        if (meta["actor-id"] != [actor["value"].split()[0]]
                or profile["value"] != actor["value"] + " · exercise profile"):
            raise ValueError(f"{profile['value']}: wrong base actor")
        for field in ("origin", "primary-motivation", "sophistication"):
            if "meta" in actor and meta[field] != actor["meta"][field]:
                raise ValueError(f"{profile['value']}: inconsistent {field}")
        uses = [r["dest-uuid"] for r in links if r["type"] == "uses"]
        if not uses or any(uid not in patterns for uid in uses):
            raise ValueError(f"{profile['value']}: expected ATT&CK technique UUIDs")
        if sorted(patterns[u]["external_id"] for u in uses) != sorted(meta["technique-id"]):
            raise ValueError(f"{profile['value']}: technique ID and UUID mismatch")
    if seen != set(actors):
        raise ValueError("Missing threat actor profiles")


def check_campaigns(campaigns, records, edges):
    """Check the campaign roster after all destination collections are loaded."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)
    profiles = {uid for uid, node in records.items() if node["group"] == ACTORS}
    seen, covered = set(), set()
    for entry in campaigns:
        meta = entry["meta"]
        uid = entry["uuid"]
        code, = meta["campaign-id"]
        if not code or code in seen or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: invalid or duplicate campaign ID")
        seen.add(code)
        if meta["mapping-status"] != ["synthetic"] or meta["entity-type"] != ["threat-actor-campaign"]:
            raise ValueError(f"{code}: expected a synthetic campaign")
        start, = meta["first-seen"]
        end, = meta["last-seen"]
        if date.fromisoformat(start) > date.fromisoformat(end):
            raise ValueError(f"{code}: reversed date range")
        attrs = links[uid]["attributed-to"]
        if len(attrs) != 1 or not attrs <= profiles:
            raise ValueError(f"{code}: expected one actor profile")
        actor, = attrs
        covered.add(actor)
        if meta["actor-id"] != [records[actor]["value"].split()[0]]:
            raise ValueError(f"{code}: actor ID and UUID mismatch")
        for role in ("targets", "uses"):
            if not links[uid][role] or not links[uid][role] <= links[actor][role]:
                raise ValueError(f"{code}: missing or out-of-profile {role} links")
        ids = sorted(records[t]["external_id"] for t in links[uid]["uses"])
        if ids != sorted(meta["technique-id"]):
            raise ValueError(f"{code}: technique ID and UUID mismatch")
        records[uid].update(code=code, start=start, end=end, summary=entry["description"])
    if covered != profiles:
        raise ValueError("Missing campaigns for one or more actors")


def check_software(entries, records, edges):
    """Reconcile software reports with campaign attributions and ATT&CK assignments."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)
    campaigns = {k for k, v in records.items() if v["group"] == CAMPAIGNS}
    vendors = {v["uuid"] for v in entries if v["meta"]["entity-type"] == ["surveillance-vendor"]}
    contexts = {"malware-family": {"State-sponsored", "Surveillance vendor", "Cybercriminal"},
                "exercise-tool": {"Dual-use tool"}}
    coverage = {c: Counter() for c in campaigns}
    products = defaultdict(set)
    seen = set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        kind, = meta["entity-type"]
        code, = meta["vendor-id" if uid in vendors else "software-id"]
        if not code or code in seen or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: invalid or duplicate catalogue ID")
        seen.add(code)
        if meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: expected synthetic software catalogue data")
        if uid in vendors:
            continue
        context, = meta["exercise-context"]
        if context not in contexts.get(kind, set()):
            raise ValueError(f"{code}: invalid software context")
        refs = links[uid]
        reports = refs["used-by"] & campaigns
        creators = refs.get("created-by", set())
        if context == "Surveillance vendor":
            if len(creators) != 1 or not creators <= vendors:
                raise ValueError(f"{code}: expected one surveillance vendor")
            products[next(iter(creators))].add(uid)
        elif creators:
            raise ValueError(f"{code}: unexpected vendor")
        actors = {a for c in reports for a in links[c]["attributed-to"]}
        if not reports or refs["used-by"] != reports | actors | creators:
            raise ValueError(f"{code}: inconsistent campaign, actor or vendor links")
        patterns = refs["uses"]
        if not patterns or any(records[t]["group"] != ATTACK for t in patterns):
            raise ValueError(f"{code}: expected ATT&CK patterns")
        ids = sorted(records[t]["external_id"] for t in patterns)
        if ids != sorted(meta["technique-id"]):
            raise ValueError(f"{code}: technique ID and UUID mismatch")
        supported = set()
        for campaign in reports:
            overlap = patterns & links[campaign]["uses"]
            if not overlap:
                raise ValueError(f"{code}: no common technique with {records[campaign]['code']}")
            supported.update(overlap)
            coverage[campaign][kind] += 1
        if supported != patterns:
            raise ValueError(f"{code}: technique missing from related campaigns")
        records[uid].update(context=context, techniques=ids, kind=kind, code=code)
        if creators:
            records[uid]["vendor"] = records[next(iter(creators))]["value"]
    for vendor in vendors:
        if not products[vendor] or links[vendor] != {"creates": products[vendor], "uses": products[vendor]}:
            raise ValueError(f"{records[vendor]['value']}: inconsistent vendor relationships")
    if any(counts != {"malware-family": 1, "exercise-tool": 1} for counts in coverage.values()):
        raise ValueError("Expected one family and one tool for every campaign")


def check_incidents(entries, records, edges):
    """Check each incident against its campaign, including reverse software links."""
    links = defaultdict(lambda: defaultdict(set))
    software = defaultdict(set)
    for src, role, dst in edges:
        links[src][role].add(dst)
        if role == "used-by" and records[src]["group"] == SOFTWARE:
            software[dst].add(src)
    counts, affected, seen = Counter(), defaultdict(set), set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        code, = meta["incident-id"]
        if not code or code in seen or entry["value"] != code + " · " + meta["operational-impact"][0]:
            raise ValueError(f"{code}: invalid or duplicate incident ID or impact")
        seen.add(code)
        if meta["entity-type"] != ["cyber-incident"] or meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: expected a synthetic incident")
        refs = links[uid]
        if set(refs) != {"part-of", "attributed-to", "affects", "associated-with"}:
            raise ValueError(f"{code}: unexpected or missing incident relationships")
        campaign, = refs["part-of"]
        parent = records[campaign]
        if parent["group"] != CAMPAIGNS or meta["campaign-id"] != [parent["code"]]:
            raise ValueError(f"{code}: campaign ID and UUID mismatch")
        actor, = refs["attributed-to"]
        if actor not in links[campaign]["attributed-to"] or meta["actor-id"] != [records[actor]["value"].split()[0]]:
            raise ValueError(f"{code}: inconsistent attribution")
        target, = refs["affects"]
        if target not in links[campaign]["targets"]:
            raise ValueError(f"{code}: affected record outside campaign")
        if not refs["associated-with"] <= software[campaign]:
            raise ValueError(f"{code}: software outside campaign")
        counts[campaign] += 1
        affected[campaign].add(target)
        occurred, = meta["incident-date"]
        reported, = meta["reported-date"]
        if not date.fromisoformat(parent["start"]) <= date.fromisoformat(occurred) <= date.fromisoformat(parent["end"]):
            raise ValueError(f"{code}: incident outside campaign window")
        if date.fromisoformat(reported) < date.fromisoformat(occurred):
            raise ValueError(f"{code}: report precedes incident")
        severity, = meta["severity"]
        confidence, = meta["attribution-confidence"]
        status, = meta["investigation-status"]
        hours, = meta["recovery-hours"]
        if int(hours) < 1 or severity != ("low" if int(hours) <= 4 else "moderate" if int(hours) <= 24 else "high"):
            raise ValueError(f"{code}: inconsistent severity or recovery time")
        if confidence not in {"low", "medium", "high"} or status not in {"closed", "disputed", "under review"}:
            raise ValueError(f"{code}: invalid assessment")
        records[uid].update(code=code, occurred=occurred, reported=reported, severity=severity,
                            confidence=confidence, status=status, hours=int(hours), summary=entry["description"])
    for uid, node in records.items():
        if node["group"] == CAMPAIGNS and (counts[uid] != 3 or affected[uid] != links[uid]["targets"]):
            raise ValueError(f"{node['code']}: expected three incidents covering both targets")


def check_reports(entries, records, edges, expected):
    """Compare published claims with the cited incidents without changing either source."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)
    providers, reports = set(), set()
    seen = set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        kind, = meta["entity-type"]
        if kind not in {"cti-provider", "intelligence-report"} or meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{uid}: expected synthetic CTI provider or report")
        provider = kind == "cti-provider"
        code, = meta["provider-id" if provider else "report-id"]
        if not code or code in seen or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: invalid or duplicate CTI ID")
        seen.add(code)
        records[uid].update(code=code, summary=required(entry, "description", code))
        if provider:
            providers.add(uid)
            records[uid]["category"], = meta["provider-type"]
        else:
            reports.add(uid)

    publications, differences = defaultdict(set), {}
    covered = set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        if uid not in reports:
            continue
        code = records[uid]["code"]
        refs = links[uid]
        if set(refs) != {"published-by", "documents", "mentions"}:
            raise ValueError(f"{code}: invalid report relationships")
        publisher, = refs["published-by"]
        if publisher not in providers or meta["provider-id"] != [records[publisher]["code"]]:
            raise ValueError(f"{code}: publisher mismatch")
        publications[publisher].add(uid)
        form, = meta["report-type"]
        published, = meta["publication-date"]
        cases = refs["documents"]
        sizes = {"Campaign review": 3, "Case note": 1, "Marketing brief": 1}
        if len(cases) != sizes.get(form) or any(records[c]["group"] != INCIDENTS for c in cases):
            raise ValueError(f"{code}: invalid incident citations")
        if sorted(meta["incident-id"]) != sorted(records[c]["code"] for c in cases):
            raise ValueError(f"{code}: incident ID and UUID mismatch")
        if any(date.fromisoformat(published) < date.fromisoformat(records[c]["reported"]) for c in cases):
            raise ValueError(f"{code}: published before incident report")
        covered.update(cases)
        mentions = {records[u]["group"]: u for u in refs["mentions"]}
        if len(refs["mentions"]) != 2 or set(mentions) != {ACTORS, CAMPAIGNS}:
            raise ValueError(f"{code}: expected one actor and one campaign mention")
        hours, = meta["claimed-recovery-hours"]
        claims = {"actor": records[mentions[ACTORS]]["value"].split()[0],
                  "campaign": records[mentions[CAMPAIGNS]]["code"], "hours": int(hours)}
        if (meta["claimed-actor-id"] != [claims["actor"]] or meta["claimed-campaign-id"] != [claims["campaign"]]
                or claims["hours"] < 1):
            raise ValueError(f"{code}: invalid claim or mention mismatch")
        actor, = {u for c in cases for u in links[c]["attributed-to"]}
        campaign, = {u for c in cases for u in links[c]["part-of"]}
        reference = {"actor": records[actor]["value"].split()[0], "campaign": records[campaign]["code"],
                     "hours": sum(records[c]["hours"] for c in cases)}
        conflict = {k: {"claim": v, "register": reference[k]} for k, v in claims.items() if v != reference[k]}
        if conflict:
            if form != "Marketing brief":
                raise ValueError(f"{code}: unexpected discrepancy outside a marketing brief")
            differences[code] = conflict
        records[uid].update(form=form, published=published, claims=claims, reference=reference)

    for uid in providers:
        if not publications[uid] or links[uid] != {"publishes": publications[uid]}:
            raise ValueError(f"{records[uid]['code']}: inconsistent publication links")
    if covered != {u for u, n in records.items() if n["group"] == INCIDENTS}:
        raise ValueError("Incomplete CTI incident coverage")
    for code in sorted(set(differences) | set(expected)):
        if differences.get(code) != expected.get(code):
            raise ValueError(f"{code}: discrepancies differ from the facilitator key")


def check_assessments(entries, records, edges):
    """Reconstruct evidence as it became available, without treating mentions as findings."""
    links, publications = defaultdict(lambda: defaultdict(set)), defaultdict(list)
    for src, role, dst in edges:
        links[src][role].add(dst)
        if records[src]["group"] == REPORTS and role == "documents":
            publications[dst].append(src)

    histories, seen = defaultdict(list), set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        code, = meta["assessment-id"]
        if not code or code in seen or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: invalid or duplicate assessment ID")
        seen.add(code)
        if meta["entity-type"] != ["attribution-assessment"] or meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: expected synthetic assessment")
        case, = links[uid]["documents"]
        if case not in publications or meta["incident-id"] != [records[case]["code"]]:
            raise ValueError(f"{code}: invalid incident citation")
        histories[case].append(entry)
    if set(histories) != set(publications):
        raise ValueError("Missing incident assessment history")

    fields = ("actor", "campaign")
    for case, history in histories.items():
        incident = records[case]
        reports = sorted(publications[case], key=lambda k: (records[k]["published"], records[k]["code"]))
        claims = [records[r]["claims"] for r in reports]
        disagreements = [f for f in fields if len({claim[f] for claim in claims}) > 1]
        if len(history) != len(reports) + bool(disagreements):
            raise ValueError(f"{incident['code']}: incomplete or extra assessment revisions")
        previous = None
        for revision, entry in enumerate(sorted(history, key=lambda e: int(e["meta"]["revision"][0])), 1):
            uid, meta = entry["uuid"], entry["meta"]
            code, = meta["assessment-id"]
            evidence = reports[:revision]
            expected = {
                "documents": {case}, "based-on": set(evidence),
                "references": {p for report in evidence for p in links[report]["published-by"]},
                "mentions": {m for report in evidence for m in links[report]["mentions"]},
            }
            if previous:
                expected["supersedes"] = {previous}
            if meta["revision"] != [str(revision)] or links[uid] != expected:
                raise ValueError(f"{code}: inconsistent evidence or revision chain")
            day = date.fromisoformat(records[evidence[-1]]["published"])
            disputed = disagreements if revision > 1 else []
            decision = {k: claims[0][k] for k in fields if k not in disputed}
            if revision == 1:
                status, confidence = "provisional", "low"
            elif revision <= len(reports):
                status, confidence = ("contested", "low") if disputed else ("aligned", "medium")
            else:
                day += timedelta(days=7)
                confidence = incident["confidence"]
                if confidence == "low" or incident["status"] == "disputed":
                    status = "unresolved"
                else:
                    reference = records[reports[0]]["reference"]
                    decision = {k: reference[k] for k in fields}
                    status = "revised" if any(decision[k] != claims[0][k] for k in fields) else "retained"
            if meta["assessment-date"] != [day.isoformat()]:
                raise ValueError(f"{code}: invalid assessment date")
            if (meta["assessment-status"] != [status] or meta["confidence"] != [confidence]
                    or sorted(meta.get("conflict-fields", [])) != disputed):
                raise ValueError(f"{code}: inconsistent assessment status, confidence or conflict")
            for field in fields:
                if meta.get(f"assessed-{field}-id") != ([decision[field]] if field in decision else None):
                    raise ValueError(f"{code}: unsupported {field} decision")
            records[uid].update(code=code, revision=revision, assessed=day.isoformat(), status=status,
                                confidence=confidence, disputed=disputed, decision=decision,
                                summary=required(entry, "description", code))
            previous = uid


SHAREABLE = {"aligned", "retained", "revised"}


def check_response_teams(entries, records, edges, metadata):
    """Derive each team's assignments and each community's circulation from the source records."""
    refs = defaultdict(lambda: defaultdict(set))
    assessments = defaultdict(set)
    for src, role, dst in edges:
        refs[src][role].add(dst)
        if records[src]["group"] == ASSESSMENTS and role == "documents":
            assessments[dst].add(src)

    expected = defaultdict(lambda: defaultdict(set))
    countries, sectors, forums = {}, {}, {}
    codes, regional, teams = set(), set(), set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        kind, = meta["entity-type"]
        code, = meta["response-id"]
        if not code or code in codes or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: invalid or duplicate response ID")
        codes.add(code)
        if meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: expected synthetic response record")
        records[uid].update(code=code, kind=kind, summary=entry["description"])
        if kind == "national-cert":
            country, = meta["geographic-feature-id"]
            name = meta["country"]
            if name in countries or records[country]["group"] != BASE or records[country]["value"] != name:
                raise ValueError(f"{code}: inconsistent national constituency")
            countries[name] = uid
            expected[uid]["operates-in"].add(country)
        elif kind == "cross-border-cert":
            regional.add(uid)
        elif kind == "sector-csirt":
            teams.add(uid)
            for slug in meta["sector-extension"]:
                if PREFIX + slug in sectors:
                    raise ValueError(f"{code}: duplicate sector coverage for {slug}")
                sectors[PREFIX + slug] = uid
        elif kind == "sharing-community":
            operator, = refs[uid]["operated-by"]
            if operator in forums or set(meta["sharing-status"]) != SHAREABLE or meta["audience"] != ["member teams"]:
                raise ValueError(f"{code}: invalid community operator or audience policy")
            forums[operator] = uid
            records[uid].update(category=meta["community-type"][0])
            expected[uid]["operated-by"].add(operator)
            expected[operator]["operator-of"].add(uid)
        else:
            raise ValueError(f"{code}: unknown response entity")
    if len(regional) != 1 or set(forums) != teams or set(sectors.values()) != teams:
        raise ValueError("Expected one cross-border CERT and one community per sector CSIRT")
    orbital, = regional
    for case, node in records.items():
        if node["group"] != INCIDENTS:
            continue
        target, = refs[case]["affects"]
        group = records[target]["group"]
        country = metadata[target].get("country")
        cert = countries.get(country)
        if not country and metadata[target]["entity-type"] in (["satellite-service"], ["satellite-navigation-service"]):
            cert = orbital
        if not cert or group not in sectors or not assessments[case]:
            raise ValueError(f"{node['code']}: missing CERT, sector CSIRT or assessment")
        team = sectors[group]
        forum = forums[team]
        for desk, partner in ((cert, team), (team, cert)):
            expected[desk]["assigned"].add(case)
            expected[desk]["coordinates-with"].add(partner)
            expected[desk]["member-of"].add(forum)
        for finding in assessments[case]:
            reports = refs[finding]["based-on"]
            providers = refs[finding]["references"]
            expected[cert]["uses"].add(finding)
            expected[team]["uses"].update(reports)
            expected[team]["references"].update(providers)
            if records[finding]["status"] in SHAREABLE:
                expected[forum]["shares"].add(finding)
                expected[forum]["references"].update({case} | reports | providers)
    for entry in entries:
        uid = entry["uuid"]
        for role in sorted(set(refs[uid]) | set(expected[uid])):
            if refs[uid][role] != expected[uid][role]:
                raise ValueError(f"{entry['value']}: inconsistent {role} links")


def check_vulnerabilities(entries, records, edges, metadata):
    """Keep the advisory's actor and campaign context tied to its cited cases."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)
    seen = set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        code, = meta["gcve-id"]
        published, = meta["published-date"]
        year = date.fromisoformat(published).year
        product, = meta["product"]
        if (not re.fullmatch(rf"GCVE-65534-{year}-[0-9]{{5}}", code) or code in seen
                or not product.strip() or entry["value"] != code + " · " + product):
            raise ValueError(f"{code}: invalid or duplicate GCVE ID or product label")
        seen.add(code)
        entity, = meta["entity-type"]
        if (entity not in {"software-vulnerability", "hardware-vulnerability"}
                or meta["mapping-status"] != ["synthetic"]):
            raise ValueError(f"{code}: expected a synthetic software or hardware vulnerability")
        affected, = meta["affected-version"]
        fixed, = meta["fixed-version"]
        impact, = meta["security-impact"]
        severity, = meta["severity"]
        if (not affected.strip() or not fixed.strip() or affected == fixed
                or impact not in {"confidentiality", "integrity", "availability"}
                or severity not in {"low", "moderate", "high", "critical"}):
            raise ValueError(f"{code}: invalid versions, impact or severity")

        refs = links[uid]
        cases = refs.get("references", set())
        if not cases or any(records[c]["group"] != INCIDENTS for c in cases):
            raise ValueError(f"{code}: expected incident references")
        if any(records[c]["reported"] > published for c in cases):
            raise ValueError(f"{code}: advisory precedes incident report")
        expected = {"references": cases,
                    "mentions": {a for c in cases for a in links[c]["attributed-to"]},
                    "associated-with": {p for c in cases for p in links[c]["part-of"]}}
        if entity == "hardware-vulnerability":
            targets = refs.get("affects", set())
            if len(targets) != 1 or any(
                records[t]["group"] != PREFIX + "microelectronics"
                or metadata[t]["entity-type"] != ["microelectronics-product"]
                or records[t]["value"] != product for t in targets
            ):
                raise ValueError(f"{code}: expected matching microelectronics product")
            expected["affects"] = targets
        if refs != expected:
            raise ValueError(f"{code}: inconsistent advisory relationships")
        records[uid].update(code=code, kind=entity.removesuffix("-vulnerability"), product=product,
                            affected=affected, fixed=fixed, published=published, impact=impact,
                            severity=severity, summary=required(entry, "description", code))


def check_media(entries, records, edges, metadata):
    """Keep incident citations, campaign evidence and editorial context separate."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        if records[src]["group"] in {MEDIA, REPORTS}:
            links[src][role].add(dst)

    fields = {
        "media-company": ["contract"],
        "media-outlet": ["medium", "feature"],
        "media-review": ["first-seen", "review-date", "finding", "evidence"],
        "disinformation-campaign": [],
    }
    codes = set()
    for entry in entries:
        uid = entry["uuid"]
        meta = metadata[uid]
        code, = meta["media-id"]
        kind, = meta["entity-type"]
        if not code or code in codes or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: invalid or duplicate media ID")
        codes.add(code)
        if kind not in fields or meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: invalid media record")
        node = records[uid]
        node.update(code=code, kind=kind, summary=required(entry, "description", code))
        for key in fields[kind]:
            value, = meta[key]
            if not value.strip():
                raise ValueError(f"{code}: empty {key}")
            node[key] = value

    def destination(role, group, kinds=()):
        dest, = refs[role]
        if records[dest]["group"] != group or (kinds and metadata[dest]["entity-type"][0] not in kinds):
            raise ValueError(f"{code}: invalid {role} destination")
        return dest

    targets = defaultdict(set)
    for entry in entries:
        uid = entry["uuid"]
        node = records[uid]
        kind, code, refs = node["kind"], node["code"], links[uid]
        if kind == "media-company":
            roles = {"operates-from", "uses-telecom-provider", "business-relations"}
            country = destination("operates-from", BASE)
            carrier = destination("uses-telecom-provider", PREFIX + "telecom", {"telecom-operator"})
            if records[country]["value"] != metadata[carrier]["country"]:
                raise ValueError(f"{code}: carrier country mismatch")
            partner, = refs["business-relations"]
            if records[partner]["group"] not in {PREFIX + "datacenters", PREFIX + "microelectronics"} or (
                    metadata[partner]["entity-type"] != ["facility-company"]):
                raise ValueError(f"{code}: expected a commercial partner company")
            if "models-role-of" in refs:
                roles.add("models-role-of")
                parent = destination("models-role-of", BASE)
                if records[parent]["value"] != node["value"].split(" · ", 1)[1]:
                    raise ValueError(f"{code}: base company mismatch")
        elif kind == "media-outlet":
            roles = {"operated-by", "mentions"}
            destination("operated-by", MEDIA, {"media-company"})
            destination("mentions", PREFIX + "communities", {"fictional-ethnicity", "fictional-religion"})
        elif kind == "media-review":
            roles = {"affects", "documents", "references"}
            outlet = destination("affects", MEDIA, {"media-outlet"})
            incident = destination("documents", INCIDENTS)
            report = destination("references", REPORTS, {"intelligence-report"})
            if incident not in links[report]["documents"]:
                raise ValueError(f"{code}: report does not cite incident")
            start = date.fromisoformat(node["first-seen"])
            end = date.fromisoformat(node["review-date"])
            if start < date.fromisoformat(records[incident]["reported"]) or end < max(
                    start, date.fromisoformat(records[report]["published"])):
                raise ValueError(f"{code}: media chronology conflicts with source dates")
            if node["finding"] == "disinformation":
                roles.add("part-of")
                campaign = destination("part-of", MEDIA, {"disinformation-campaign"})
                targets[campaign].add(outlet)
            elif node["finding"] not in {"verified", "error", "editorial pressure", "unresolved"}:
                raise ValueError(f"{code}: unknown finding")
        else:
            roles = {"targets"}
        if set(refs) != roles:
            raise ValueError(f"{code}: unexpected media relationships")
    for entry in entries:
        uid = entry["uuid"]
        if records[uid]["kind"] == "disinformation-campaign":
            if len(targets[uid]) < 2 or targets[uid] != links[uid]["targets"]:
                raise ValueError(f"{entry['value']}: campaign targets must match reviewed outlets")


def check_social(entries, records, edges, metadata):
    """Check identity, newsroom context and independent evidence for each decision."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        if records[src]["group"] in {SOCIAL, MEDIA}:
            links[src][role].add(dst)

    def one(src, role, group, kinds=()):
        dests = links[src].get(role, set())
        if len(dests) != 1:
            raise ValueError(f"{records[src]['value']}: expected one {role} link")
        dest, = dests
        if records[dest]["group"] != group or (kinds and metadata[dest]["entity-type"][0] not in kinds):
            raise ValueError(f"{records[src]['value']}: invalid {role} destination")
        return dest

    def operator(account):
        if "represents" in links[account]:
            outlet = one(account, "represents", MEDIA, {"media-outlet"})
            company = one(account, "operated-by", MEDIA, {"media-company"})
            if company != one(outlet, "operated-by", MEDIA):
                raise ValueError(f"{records[account]['value']}: wrong newsroom operator")
            return outlet, company
        creator = one(account, "operated-by", SOCIAL, {"influencer"})
        return creator, one(creator, "business-relations", MEDIA, {"media-company"})

    seen = set()
    for entry in entries:
        uid = entry["uuid"]
        meta, node = metadata[uid], records[uid]
        code, = meta["social-id"]
        kind, = meta["entity-type"]
        if not code or code in seen or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: invalid or duplicate social ID")
        seen.add(code)
        if meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: expected synthetic record")
        node.update(code=code, kind=kind, summary=required(entry, "description", code))
        roles, fields = set(), []
        if kind == "social-platform":
            fields = ["medium"]
        elif kind == "influencer":
            roles = {"business-relations", "mentions"}
            fields = ["specialty", "topic"]
            one(uid, "business-relations", MEDIA, {"media-company"})
            one(uid, "mentions", PREFIX + "communities", {"fictional-ethnicity", "fictional-religion"})
        elif kind == "registered-account":
            roles = {"hosted-by", "operated-by"}
            if "represents" in links[uid]:
                roles.add("represents")
            one(uid, "hosted-by", SOCIAL, {"social-platform"})
            subject, _ = operator(uid)
            if node["value"].split(" · ", 1)[1] != records[subject]["value"].split(" · ", 1)[1]:
                raise ValueError(f"{code}: mismatched directory name")
        elif kind == "reviewed-account":
            roles = {"hosted-by", "related-to", "references"}
            fields = ["first-seen", "decision-date", "authenticity", "evidence"]
            one(uid, "hosted-by", SOCIAL, {"social-platform"})
            original = one(uid, "related-to", SOCIAL, {"registered-account"})
            subject, company = operator(original)
            review = one(uid, "references", MEDIA, {"media-review"})
            outlet = one(review, "affects", MEDIA)
            if company != one(outlet, "operated-by", MEDIA) or (
                    "represents" in links[original] and subject != outlet):
                raise ValueError(f"{code}: inconsistent newsroom reference")
            first, = meta["first-seen"]
            decision, = meta["decision-date"]
            if not date.fromisoformat(records[review]["first-seen"]) <= date.fromisoformat(first) <= date.fromisoformat(decision):
                raise ValueError(f"{code}: inconsistent identity dates")
            status, = meta["authenticity"]
            if status == "fake":
                roles.add("impersonates")
                if links[uid]["impersonates"] != {subject}:
                    raise ValueError(f"{code}: wrong impersonated identity")
            elif status == "verified":
                roles.update(links[original].keys() & {"operated-by", "represents"})
                if operator(uid) != (subject, company):
                    raise ValueError(f"{code}: different verified operator")
            elif status != "unresolved":
                raise ValueError(f"{code}: invalid authenticity")

            # A matching name, media review or cyber incident alone cannot supply either link.
            for role, stem, group in [("part-of", "campaign", MEDIA), ("attributed-to", "attribution", ACTORS)]:
                day, evidence = stem + "-date", stem + "-evidence"
                if role not in links[uid]:
                    if day in meta or evidence in meta:
                        raise ValueError(f"{code}: orphan {stem} evidence")
                    continue
                roles.add(role)
                target = one(uid, role, group)
                earliest = decision
                if role == "part-of":
                    if links[review].get(role) != {target}:
                        raise ValueError(f"{code}: campaign mismatch")
                    earliest = max(earliest, records[review]["review-date"])
                if status != "fake" or date.fromisoformat(meta[day][0]) < date.fromisoformat(earliest):
                    raise ValueError(f"{code}: premature or unsupported {stem}")
                fields.extend([day, evidence])
        else:
            raise ValueError(f"{code}: invalid social record")
        if set(links[uid]) != roles:
            raise ValueError(f"{code}: unexpected social relationships")
        for field in fields:
            value, = meta[field]
            if not value.strip():
                raise ValueError(f"{code}: empty {field}")
            node[field] = value


def check_posts(entries, records, edges):
    """Validate publication provenance without assigning a byline to a copied identity."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        if records[src]["group"] in {POSTS, SOCIAL, MEDIA}:
            links[src][role].add(dst)

    def one(src, role, group, kinds):
        targets = links[src].get(role, set())
        if len(targets) != 1:
            raise ValueError(f"{records[src]['value']}: expected one {role} link")
        dst, = targets
        if records[dst]["group"] != group or records[dst]["kind"] not in kinds:
            raise ValueError(f"{records[src]['value']}: invalid {role} destination")
        return dst

    seen, stories, times = set(), {}, {}
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        node = records[uid]
        code, = meta["record-id"]
        kind, = meta["entity-type"]
        if not code or code in seen or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: invalid or duplicate post or narrative ID")
        seen.add(code)
        if meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: expected synthetic record")
        node.update(code=code, kind=kind, summary=required(entry, "description", code))
        if kind == "social-narrative":
            review = one(uid, "references", MEDIA, {"media-review"})
            stories[uid] = review
            expected = {"references": {review}}
            if "part-of" in links[review]:
                expected["part-of"] = links[review]["part-of"]
            if links[uid] != expected:
                raise ValueError(f"{code}: campaign does not match newsroom review")
        elif kind == "social-post":
            form, = meta["post-type"]
            stamp, = meta["published-at"]
            times[uid] = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
            if times[uid].strftime("%Y-%m-%dT%H:%M:%SZ") != stamp:
                raise ValueError(f"{code}: expected canonical UTC publication time")
            node.update(form=form, published=stamp)
        else:
            raise ValueError(f"{code}: invalid post record")

    roots = Counter()
    for uid, moment in times.items():
        node, refs = records[uid], links[uid]
        code, form = node["code"], node["form"]
        story = one(uid, "mentions", POSTS, {"social-narrative"})
        account = one(uid, "published-by", SOCIAL, {"registered-account", "reviewed-account"})
        platform = one(uid, "hosted-by", SOCIAL, {"social-platform"})
        if links[account]["hosted-by"] != {platform}:
            raise ValueError(f"{code}: platform does not host account")
        roles = {"mentions", "published-by", "hosted-by"}
        if records[account]["kind"] == "reviewed-account":
            if (links[account]["references"] != {stories[story]} or
                    moment.date() < date.fromisoformat(records[account]["first-seen"])):
                raise ValueError(f"{code}: wrong account review or publication date")
        else:
            operator_role = "shared-by" if form == "share" else "authored-by"
            roles.add(operator_role)
            if refs.get(operator_role) != links[account]["operated-by"]:
                raise ValueError(f"{code}: operator mismatch")
        if form == "claim":
            roots[story] += 1
            if node["summary"] != records[story]["summary"]:
                raise ValueError(f"{code}: initial claim mismatch")
        elif form in {"share", "question", "correction", "context"}:
            role = "shares" if form == "share" else "references"
            roles.add(role)
            if not refs.get(role):
                raise ValueError(f"{code}: missing source post")
            for parent in refs[role]:
                if parent not in times or links[parent]["mentions"] != {story} or times[parent] >= moment:
                    raise ValueError(f"{code}: expected an earlier post in the same narrative")
            if form == "share":
                source, = refs[role]
                if records[source]["summary"] != node["summary"]:
                    raise ValueError(f"{code}: share changed source text")
        else:
            raise ValueError(f"{code}: unsupported post type")
        if set(refs) != roles:
            raise ValueError(f"{code}: unexpected post relationships")
    if any(roots[story] != 1 for story in stories):
        raise ValueError("Each narrative needs one first observed claim")


def check_criminal_groups(entries, records, edges, metadata):
    """Check the partnership evidence separately from incident attribution and operator status."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)

    def one(src, role, collection, kind=None):
        matches = [dst for dst in links[src][role] if records[dst]["group"] == collection
                   and (not kind or metadata[dst]["entity-type"] == [kind])]
        if len(matches) != 1:
            raise ValueError(f"{records[src]['value']}: expected one {role} link to {kind or collection}")
        return matches[0]

    illicit = PREFIX + "illicit-drugs"
    licit = PREFIX + "licit-drugs"
    groups, reviews, codes = set(), defaultdict(dict), set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        kind, = meta["entity-type"]
        code, = meta["group-record-id"]
        if code in codes or not entry["value"].startswith(code + " · "):
            raise ValueError(f"Duplicate or inconsistent criminal group record ID {code}")
        codes.add(code)
        records[uid].update(kind=kind, code=code)
        if kind == "criminal-group":
            groups.add(uid)
            continue
        if kind not in {"registry-review", "criminal-intelligence-review"}:
            raise ValueError(f"{code}: unknown review type")
        group = one(uid, "documents", CRIME, "criminal-group")
        if (kind in reviews[group] or set(links[uid]) != {"documents", "references"}
                or len(links[uid]["documents"]) != 1):
            raise ValueError(f"{code}: invalid or duplicate group review")
        reviews[group][kind] = uid

    for group in groups:
        node = records[group]
        code = node["code"]
        actor = one(group, "cooperates-with", ACTORS)
        review = reviews[group].get("criminal-intelligence-review")
        if not review:
            raise ValueError(f"{code}: missing intelligence review")
        incident = one(review, "references", INCIDENTS)
        campaign = one(review, "references", CAMPAIGNS)
        report = one(review, "references", REPORTS)
        family = one(review, "references", SOFTWARE, "malware-family")
        refs = {incident, campaign, report, family}
        if len(links[review]["references"]) > 4:
            account = one(review, "references", SOCIAL, "reviewed-account")
            refs.add(account)
            if actor not in links[account]["attributed-to"]:
                raise ValueError(f"{code}: account attributed to another actor")
        if (refs != links[review]["references"] or actor not in links[campaign]["attributed-to"]
                or campaign not in links[incident]["part-of"] or incident not in links[report]["documents"]
                or not {actor, campaign} <= links[report]["mentions"]
                or not {actor, campaign} <= links[family]["used-by"]):
            raise ValueError(f"{code}: inconsistent intelligence references")
        expected = {"cooperates-with": {actor}}
        registry = reviews[group].get("registry-review")
        if registry:
            case = one(group, "involved-in", illicit, "drug-production-case")
            producer = one(group, "associated-with", illicit, "illicit-drug-producer")
            holder = one(registry, "references", licit, "licensed-drug-producer")
            product = one(registry, "references", illicit, "drug-product")
            finding, = metadata[registry]["finding"]
            role = {"Shared operator": "operated-by", "Impersonation": "impersonates"}.get(finding)
            if (links[registry]["references"] != {case, product, holder}
                    or not {producer, product, holder} <= links[case]["references"]
                    or product not in links[producer]["manufactures"] or holder not in links[producer][role]
                    or metadata[case]["finding"] != [finding]):
                raise ValueError(f"{code}: inconsistent registry finding")
            records[registry]["finding"] = finding
            expected.update({"involved-in": {case}, "associated-with": {producer}})
        if links[group] != expected:
            raise ValueError(f"{code}: unexpected direct group relationship")


def check_finance(entries, records, edges, metadata):
    """Keep oversight, service dependencies and the two reporting channels distinct."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)

    by_kind = defaultdict(set)
    codes = set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        code, = meta["financial-id"]
        kind, = meta["entity-type"]
        if code in codes or not entry["value"].startswith(code + " · ") or meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: invalid financial record")
        codes.add(code)
        by_kind[kind].add(uid)
        records[uid].update(code=code, kind=kind, summary=entry["description"])

    def one(src, role, candidates):
        matches = links[src][role] & candidates
        if len(matches) != 1:
            raise ValueError(f"{records[src]['code']}: expected one matching {role} link")
        return next(iter(matches))

    team, = by_kind["sector-csirt"]
    forum, = by_kind["sharing-community"]
    association, = by_kind["banking-association"]
    settlement, = by_kind["settlement-system"]
    banks = by_kind["bank"]
    processors = by_kind["payment-processor"]
    operators = banks | processors | {settlement}
    certs = {metadata[u]["country"]: u for u, n in records.items()
             if n["group"] == RESPONSE and n["kind"] == "national-cert"}
    partners = {u for u, n in records.items() if n["group"] == RESPONSE and n["code"] in {"SC-02", "SC-04"}}
    if (links[team]["coordinates-with"] != set(certs.values()) | partners
            or links[team]["operator-of"] != {forum} or links[forum]["operated-by"] != {team}
            or links[team]["member-of"] != {forum} or links[association]["sponsors"] != {forum}
            or set(metadata[forum]["sharing-status"]) != SHAREABLE):
        raise ValueError("Invalid finance response partners or ISAC governance")

    supervisors = {}
    for uid in by_kind["financial-regulator"]:
        country = metadata[uid]["country"]
        supervisors[country] = uid
    if (set(supervisors) != set(certs) or len(supervisors) != len(by_kind["financial-regulator"])
            or Counter(metadata[u]["country"] for u in banks) != Counter(certs.keys())):
        raise ValueError("Expected one bank and one regulator per national CERT")

    clients = set()
    for uid in operators:
        node = records[uid]
        country = metadata[uid]["country"]
        node.update(country=country, tags=metadata[uid]["financial-tags"])
        if (links[uid]["regulated-by"] != {supervisors[country]}
                or links[uid]["coordinates-with"] != {certs[country]}
                or links[uid]["member-of"] != ({forum, association} if uid in banks else {forum})):
            raise ValueError(f"{node['code']}: inconsistent supervisor, CERT or membership")
        if uid in banks:
            clients.add(one(uid, "uses-payment-processor", processors))
            if len(links[uid]["uses-payment-processor"]) != 1:
                raise ValueError(f"{node['code']}: multiple payment processors")
        if uid in processors and settlement not in links[uid]["uses"]:
            raise ValueError(f"{node['code']}: missing settlement dependency")

    if clients != processors:
        raise ValueError("Expected at least one bank per payment processor")

    notices, releases = set(), set()
    for uid in by_kind["financial-service-notice"]:
        node = records[uid]
        processor = one(uid, "references", processors)
        assessment, = links[uid]["based-on"]
        source = records[assessment]
        if source["group"] != ASSESSMENTS:
            raise ValueError(f"{node['code']}: expected an attribution assessment")
        case, = links[assessment]["documents"]
        provider, = links[case]["affects"]
        if (processor in notices or links[uid]["references"] != {processor, case}
                or provider not in links[processor]["uses"] or links[uid]["authored-by"] != {team}
                or metadata[uid]["decision-date"] != [source["assessed"]]):
            raise ValueError(f"{node['code']}: inconsistent processor or incident evidence")
        notices.add(processor)
        release = source["status"] in SHAREABLE
        if release:
            releases.add(uid)
        state = "member bulletin" if release else "team only"
        if links[uid]["releasable-to"] != ({forum} if release else set()) or metadata[uid]["circulation"] != [state]:
            raise ValueError(f"{node['code']}: inconsistent notice circulation")
        node.update(state=state, date=source["assessed"])
    if notices != processors or links[forum]["shares"] != releases:
        raise ValueError("ISAC must share exactly the eligible processor notices")

    subjects = {u for u, n in records.items() if n.get("kind") == "criminal-group"}
    if any(src in operators and dst in subjects for src, _, dst in edges):
        raise ValueError("Link criminal groups through a financial review with an explicit finding")
    findings = {"confirmed": "identifies", "under review": "suspected-link", "excluded": "mentions"}
    for uid in by_kind["aml-review"]:
        node = records[uid]
        bank = one(uid, "authored-by", banks)
        finding, = metadata[uid]["finding"]
        if finding not in findings:
            raise ValueError(f"{node['code']}: unknown AML finding")
        role = findings[finding]
        subject = one(uid, role, subjects)
        expected = {"authored-by": {bank}, "reports-to": links[bank]["regulated-by"], role: {subject}}
        registry = {u for u, n in records.items() if n.get("kind") == "registry-review"
                    and subject in links[u]["documents"]}
        if registry:
            expected["references"] = registry
        if (links[uid] != expected or metadata[uid]["audience"] != ["bank and regulator"]
                or any(uid in targets for desk in (team, forum) for targets in links[desk].values())):
            raise ValueError(f"{node['code']}: inconsistent or misdirected restricted review")
        reviewed, = metadata[uid]["review-date"]
        node.update(finding=finding, date=date.fromisoformat(reviewed).isoformat())


def check_crypto(entries, records, edges, metadata):
    """Check custody, settlement and the two independent findings before joining by exchange."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)

    kinds = defaultdict(set)
    codes = set()
    for entry in entries:
        uid, meta = entry["uuid"], entry["meta"]
        code, = meta["crypto-id"]
        kind, = meta["entity-type"]
        if not code or code in codes or not entry["value"].startswith(code + " · ") or meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: invalid cryptocurrency record")
        kinds[kind].add(uid)
        codes.add(code)
        records[uid].update(code=code, kind=kind, summary=entry["description"])
    if set(kinds) != {"cryptocurrency", "cryptocurrency-exchange", "cryptocurrency-wallet",
                      "ransomware-demand", "ransomware-payment", "wallet-review"}:
        raise ValueError("Unexpected cryptocurrency record types")

    def field(uid, key):
        value, = metadata[uid][key]
        return value

    def one(uid, role, group=CRYPTO, kind=None):
        targets = links[uid].get(role, set())
        if len(targets) == 1:
            dst, = targets
            if records[dst]["group"] == group and (not kind or records[dst].get("kind") == kind):
                return dst
        raise ValueError(f"{records[uid]['code']}: expected one {role} link to {kind or group}")

    def roles(uid, *expected):
        if set(links[uid]) != set(expected):
            raise ValueError(f"{records[uid]['code']}: unexpected relationships")

    coins, exchanges = kinds["cryptocurrency"], kinds["cryptocurrency-exchange"]
    symbols = set()
    for uid in coins:
        roles(uid, "supported-by")
        symbol = field(uid, "symbol")
        if not links[uid]["supported-by"] <= exchanges or not symbol or symbol in symbols:
            raise ValueError(f"Invalid currency or exchange listing for {symbol}")
        records[uid]["symbol"] = symbol
        symbols.add(symbol)
    for uid in exchanges:
        roles(uid, "supports", "business-relations", "regulated-by", "operates-from")
        bank = one(uid, "business-relations", FINANCE, "bank")
        authority = one(uid, "regulated-by", FINANCE, "financial-regulator")
        country = one(uid, "operates-from", BASE)
        if (links[bank]["regulated-by"] != {authority} or links[bank]["operates-from"] != {country}
                or metadata[uid]["country"] != records[country]["value"] or not links[uid]["supports"] <= coins):
            raise ValueError(f"{records[uid]['code']}: inconsistent jurisdiction or listing")
        records[uid].update(bank=bank, authority=authority, country=records[country]["value"],
                            listings=sorted(links[uid]["supports"]))

    senders = defaultdict(set)
    for uid in kinds["cryptocurrency-wallet"]:
        asset = one(uid, "uses", kind="cryptocurrency")
        custody = field(uid, "custody")
        if custody == "exchange":
            roles(uid, "uses", "hosted-by")
            host = one(uid, "hosted-by", kind="cryptocurrency-exchange")
            if asset not in links[host]["supports"]:
                raise ValueError(f"{records[uid]['code']}: currency unavailable at exchange")
        elif custody == "self":
            roles(uid, "uses", "sends")
            host = None
            senders[one(uid, "sends", kind="ransomware-payment")].add(uid)
        else:
            raise ValueError("Unknown wallet custody")
        records[uid].update(asset=asset, host=host)

    payments = {}
    for uid in kinds["ransomware-payment"]:
        roles(uid, "uses", "references", "sends-to")
        demand = one(uid, "references", kind="ransomware-demand")
        dest = one(uid, "sends-to", kind="cryptocurrency-wallet")
        asset = one(uid, "uses", kind="cryptocurrency")
        settled = date.fromisoformat(field(uid, "settlement-date"))
        amount = field(uid, "settled-units")
        if (demand in payments or len(senders[uid]) != 1 or links[demand]["references"] != {dest}
                or asset != records[dest]["asset"] or amount != field(demand, "requested-units")
                or settled < date.fromisoformat(field(demand, "demand-date"))):
            raise ValueError(f"{records[uid]['code']}: inconsistent settlement evidence")
        sender, = senders[uid]
        if records[sender]["asset"] != asset:
            raise ValueError(f"{records[uid]['code']}: payer currency mismatch")
        records[uid].update(sender=sender, date=settled.isoformat(), amount=amount)
        payments[demand] = uid

    # Each exchange supplies a comparison. Only identical wallet UUIDs establish overlap.
    attribution = {"confirmed": "attributed-to", "unresolved": "suspected-link", "excluded": "mentions"}
    findings = {"confirmed": "identifies", "under review": "suspected-link", "excluded": "mentions"}
    for kind, key in (("ransomware-demand", "demand"), ("wallet-review", "review")):
        seen = set()
        for uid in kinds[kind]:
            node = records[uid]
            wallet = one(uid, "references", kind="cryptocurrency-wallet")
            exchange = records[wallet]["host"]
            if not exchange or exchange in seen:
                raise ValueError(f"{node['code']}: expected a distinct exchange for each {kind}")
            seen.add(exchange)
            records[exchange][key] = uid
            node["wallet"] = wallet
            if key == "demand":
                state, verdict = field(uid, "payment-status"), field(uid, "attribution")
                amount = field(uid, "requested-units")
                if (verdict not in attribution or state not in {"paid", "unpaid", "disputed"}
                        or (state == "paid") != (uid in payments) or not re.fullmatch("[1-9][0-9]*", amount)):
                    raise ValueError(f"{node['code']}: invalid demand or payment status")
                roles(uid, "references", attribution[verdict])
                node.update(actor=one(uid, attribution[verdict], ACTORS), verdict=verdict, state=state,
                            date=date.fromisoformat(field(uid, "demand-date")).isoformat(),
                            amount=amount, payment=payments.get(uid))
            else:
                review = one(uid, "based-on", FINANCE, "aml-review")
                finding = records[review]["finding"]
                role = findings[finding]
                roles(uid, "references", "based-on", role)
                subject = one(uid, role, CRIME, "criminal-group")
                reviewed = date.fromisoformat(field(uid, "review-date"))
                if (links[review][role] != {subject} or links[review]["authored-by"] != {records[exchange]["bank"]}
                        or field(uid, "finding") != finding or field(uid, "audience") != "bank and regulator"
                        or reviewed < date.fromisoformat(records[review]["date"])):
                    raise ValueError(f"{node['code']}: inconsistent bank review")
                node.update(review=review, subject=subject, finding=finding, date=reviewed.isoformat())
        if seen != exchanges:
            raise ValueError(f"Missing exchange {key}")


def check_enforcement(entries, records, edges, metadata):
    """Match the two reporting channels by jurisdiction and source UUIDs."""
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)

    by_kind = defaultdict(set)
    codes = set()
    for entry in entries:
        uid = entry["uuid"]
        meta = metadata[uid]
        code, = meta["enforcement-id"]
        kind, = meta["entity-type"]
        if not code or code in codes or not entry["value"].startswith(code + " · ") or meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: invalid law enforcement record")
        codes.add(code)
        by_kind[kind].add(uid)
        node = records[uid]
        node.update(code=code, kind=kind, summary=entry["description"])
        if kind not in {"law-enforcement-agency", "financial-intelligence-unit"}:
            day, = meta["record-date"]
            node["date"] = date.fromisoformat(day).isoformat()

    # Build the allowed graph from the bank, exchange, wallet and demand records.
    expected = defaultdict(lambda: defaultdict(set))
    used = set()

    def select(kind, role, destination):
        matches = [uid for uid in by_kind[kind] if destination in links[uid].get(role, ())]
        if len(matches) != 1 or matches[0] in used:
            raise ValueError(f"Expected one distinct {kind} for {records[destination]['value']}")
        uid = matches[0]
        used.add(uid)
        expected[uid][role].add(destination)
        return uid

    def audience(uid, label):
        if metadata[uid]["audience"] != [label]:
            raise ValueError(f"{records[uid]['code']}: incorrect audience")

    offices = {}
    for bank, node in records.items():
        if node["group"] != FINANCE or node.get("kind") != "bank":
            continue
        country, = links[bank]["operates-from"]
        police = select("law-enforcement-agency", "operates-in", country)
        unit = select("financial-intelligence-unit", "operates-in", country)
        for office, peer, role in ((police, unit, "coordinates-with"), (unit, police, "regulated-by")):
            if metadata[office]["country"] != node["country"] or metadata[office]["geographic-feature-id"] != [country]:
                raise ValueError("Agency jurisdiction mismatch")
            liaison, = links[bank][role]
            expected[office]["coordinates-with"].add(peer)
            expected[office]["liaises-with"].add(liaison)
            records[office].update(country=node["country"], peer=peer, liaison=liaison)
        expected[unit]["contact-for"].add(bank)
        records[unit].update(bank=bank, exchanges=[])
        offices[bank] = (unit, police)

    for exchange, ex in records.items():
        if ex["group"] != CRYPTO or ex.get("kind") != "cryptocurrency-exchange":
            continue
        bank = ex["bank"]
        unit, police = offices[bank]
        expected[unit]["contact-for"].add(exchange)
        demand, review = records[ex["demand"]], records[ex["review"]]
        inquiry = select("police-investigation", "documents", ex["demand"])
        verdict = demand["verdict"]
        actor_role = {"confirmed": "identifies", "unresolved": "suspected-link", "excluded": "mentions"}[verdict]
        expected[police]["assigned"].add(inquiry)
        expected[inquiry][actor_role].add(demand["actor"])
        if metadata[inquiry]["attribution"] != [verdict] or records[inquiry]["date"] < demand["date"]:
            raise ValueError("Inconsistent inquiry date or attribution")

        reports = []
        for author, source in ((bank, review), (exchange, demand)):
            report = select("financial-disclosure", "authored-by", author)
            audience(report, "FIU only")
            expected[report]["reports-to"].add(unit)
            expected[report]["references"].add(source["wallet"])
            if records[report]["date"] < source["date"]:
                raise ValueError("Disclosure precedes its evidence")
            reports.append(report)

        assessment = select("fiu-assessment", "based-on", reports[0])
        audience(assessment, "FIU only")
        finding, subject = review["finding"], review["subject"]
        role = {"confirmed": "identifies", "under review": "suspected-link", "excluded": "mentions"}[finding]
        decision = {"confirmed": "disseminate", "under review": "retain", "excluded": "close"}[finding]
        expected[assessment]["based-on"].add(reports[1])
        expected[assessment]["authored-by"].add(unit)
        expected[assessment][role].add(subject)
        assessed = records[assessment]["date"]
        if (metadata[assessment]["finding"] != [finding] or metadata[assessment]["disposition"] != [decision]
                or any(records[r]["date"] > assessed for r in reports)):
            raise ValueError("Inconsistent FIU finding, disposition or date")

        brief = None
        if decision == "disseminate":
            brief = select("financial-intelligence-brief", "based-on", assessment)
            audience(brief, "assigned police agency")
            if records[brief]["date"] < max(assessed, records[inquiry]["date"]):
                raise ValueError("Brief precedes the assessment or inquiry")
            expected[unit]["shares"].add(brief)
            expected[brief]["authored-by"].add(unit)
            expected[brief]["reports-to"].add(police)
            expected[brief]["references"].add(inquiry)
            expected[brief]["identifies"].add(subject)
        records[unit]["exchanges"].append(exchange)
        records[assessment].update(exchange=exchange, reports=reports, inquiry=inquiry, brief=brief,
                                   decision=decision, unit=unit)

    if used != {entry["uuid"] for entry in entries}:
        raise ValueError("Unexpected or unmatched law enforcement record")
    for uid in sorted(used):
        if links[uid] != expected[uid]:
            raise ValueError(f"{records[uid]['code']}: incorrect law enforcement relationships")
    for unit, _ in offices.values():
        records[unit]["exchanges"].sort()


def check_judicial(entries, records, edges, metadata):
    """Match the docket to police evidence, then verify every application, ruling and return."""
    links = defaultdict(lambda: defaultdict(set))
    incoming = defaultdict(set)
    for src, role, dst in edges:
        links[src][role].add(dst)
        if records[src]["group"] == JUDICIAL:
            incoming[role, dst].add(src)

    codes = set()
    for entry in entries:
        uid = entry["uuid"]
        meta = metadata[uid]
        code, = meta["judicial-id"]
        kind, = meta["entity-type"]
        if not code or code in codes or not entry["value"].startswith(code + " · ") or meta["mapping-status"] != ["synthetic"]:
            raise ValueError(f"{code}: invalid judicial record")
        codes.add(code)
        records[uid].update(code=code, kind=kind, summary=entry["description"])
        if kind not in {"public-prosecutor", "criminal-court", "warrant-subject", "judicial-asset"}:
            day, = meta["record-date"]
            records[uid]["date"] = date.fromisoformat(day).isoformat()

    expected = defaultdict(lambda: defaultdict(set))

    def select(role, dst, kind):
        matches = [uid for uid in incoming[role, dst] if records[uid]["kind"] == kind]
        if len(matches) != 1:
            raise ValueError(f"Expected one {kind} for {records[dst]['value']}")
        uid, = matches
        expected[uid][role].add(dst)
        return uid

    def ordered(*events):
        dates = [records[uid]["date"] for uid in events if uid]
        if dates != sorted(dates):
            raise ValueError("Inconsistent judicial chronology")

    def application(uid, case, hearing, prosecutor, court, police, demand):
        measure, = metadata[uid]["measure"]
        if measure not in {"arrest", "seizure"}:
            raise ValueError("Unknown judicial measure")
        arrest = measure == "arrest"
        target_kind = "warrant-subject" if arrest else "judicial-asset"
        target, = links[uid]["identifies"]
        if (records[target]["group"] != JUDICIAL or records[target]["kind"] != target_kind
                or target in expected):
            raise ValueError(f"Expected a distinct {target_kind} for {records[uid]['code']}")
        expected[target] = defaultdict(set)
        if not arrest:
            wallet = demand["wallet"]
            currency = records[wallet]["asset"]
            records[target]["wallet"] = wallet
            expected[target]["references"].add(wallet)
            expected[target]["uses"].add(currency)
            units, = metadata[target]["units"]
            if (not re.fullmatch("[1-9][0-9]*", units) or int(units) > int(demand["amount"])
                    or not records[target]["value"].startswith(
                        f'{records[target]["code"]} · {units} {records[currency]["symbol"]} ')):
                raise ValueError("Inconsistent judicial asset amount or currency")
        expected[uid]["references"].add(case)
        expected[uid]["authored-by"].add(prosecutor)
        expected[uid]["identifies"].add(target)
        decision, = incoming["based-on", uid]
        kind = records[decision]["kind"]
        if kind not in {"judicial-refusal", "arrest-warrant" if arrest else "seizure-order"}:
            raise ValueError("Ruling does not match the application")
        expected[court]["issuer-of"].add(decision)
        expected[decision]["based-on"].add(uid)
        expected[decision]["references"].add(hearing)
        action = None
        if incoming["executes", decision]:
            action, = incoming["executes", decision]
            if kind == "judicial-refusal" or records[action]["kind"] != ("arrest" if arrest else "asset-seizure"):
                raise ValueError("Invalid execution of a judicial decision")
            expected[action]["executes"].add(decision)
            expected[action]["executed-by"].add(police)
            expected[action]["references"].add(target)
        ordered(case, uid, hearing, decision, action)
        records[uid].update(measure=measure, target=target, decision=decision, action=action)
        return measure

    offices = {}
    for police, agency in records.items():
        if agency["group"] != ENFORCEMENT or agency.get("kind") != "law-enforcement-agency":
            continue
        country, = links[police]["operates-in"]
        prosecutor = select("operates-in", country, "public-prosecutor")
        court = select("operates-in", country, "criminal-court")
        for office in (prosecutor, court):
            if (metadata[office]["country"] != agency["country"]
                    or metadata[office]["geographic-feature-id"] != [country]):
                raise ValueError("Judicial jurisdiction mismatch")
        expected[prosecutor]["liaises-with"].update((police, agency["peer"]))
        records[prosecutor].update(country=agency["country"], court=court, police=police, unit=agency["peer"])
        offices[agency["peer"]] = prosecutor

    for source in records.values():
        if source["group"] != ENFORCEMENT or source.get("kind") != "fiu-assessment":
            continue
        inquiry, brief = source["inquiry"], source["brief"]
        case = select("based-on", inquiry, "judicial-proceeding")
        hearing = select("documents", case, "judicial-hearing")
        prosecutor = offices[source["unit"]]
        office = records[prosecutor]
        court = office["court"]
        demand_id, = links[inquiry]["documents"]
        demand = records[demand_id]
        if metadata[case]["police-attribution"] != [demand["verdict"]]:
            raise ValueError("Judicial file changed the police attribution")
        expected[case]["mentions"].add(demand["actor"])
        expected[prosecutor]["assigned"].add(case)
        expected[court]["assigned"].add(case)
        expected[hearing]["authored-by"].add(court)
        ordered(inquiry, brief, case, hearing)
        subject = None
        if brief:
            subject, = links[brief]["identifies"]
            expected[case]["references"].add(brief)
            expected[case]["mentions"].add(subject)
        applications = {}
        for uid in incoming["references", case]:
            if records[uid]["kind"] != "judicial-application":
                raise ValueError("Unexpected judicial case reference")
            measure = application(uid, case, hearing, prosecutor, court, office["police"], demand)
            if measure in applications:
                raise ValueError("Duplicate application for the same measure")
            applications[measure] = uid
        records[case].update(prosecutor=prosecutor, hearing=hearing, inquiry=inquiry, brief=brief,
                             subject=subject, actor=demand["actor"], attribution=demand["verdict"],
                             applications=applications)

    if set(expected) != {entry["uuid"] for entry in entries}:
        raise ValueError("Unmatched judicial record")
    for uid in sorted(expected):
        if links[uid] != expected[uid]:
            raise ValueError(f"{records[uid]['code']}: inconsistent judicial relationships")


def audit(root, base_path, attack_path=HERE / "attack.json"):
    records, groups, owners = {}, {}, {}
    edges = set()

    def register(obj, where):
        uid = identifier(obj, "uuid", where)
        if uid in owners:
            raise ValueError(f"{where}: duplicate UUID {uid} also in {owners[uid]}")
        owners[uid] = where
        return uid

    base = read(base_path)
    if not isinstance(base, dict) or base.get("type") != BASE:
        raise ValueError(f"{base_path}: expected {BASE}")
    if "uuid" in base:
        register(base, str(base_path))
    actors = {}
    for obj in base["values"]:
        uid = register(obj, str(base_path))
        records[uid] = {"group": BASE, "value": required(obj, "value", uid)}

        # Cached base records contain names and UUIDs only.
        entity = obj.get("meta", {}).get("entity-type")
        if entity == ["threat-actor"] or (entity is None and obj["value"].startswith("TA-")):
            actors[uid] = obj

    campaigns = []
    software = []
    incidents = []
    judicial = []
    enforcement = []
    crypto = []
    finance = []
    criminal_groups = []
    posts = []
    social = []
    media = []
    vulnerabilities = []
    reports = []
    assessments = []
    response, metadata = [], {}
    for group, top, galaxy, cluster in collections(root):
        if group in groups:
            raise ValueError(f"duplicate collection {group}")
        register(galaxy, group + " galaxy")
        register(cluster, group + " collection")
        values = cluster["values"]
        if not isinstance(values, list) or not values:
            raise ValueError(f"{group}: expected a nonempty values array")
        groups[group] = {"scope": "root" if top else "extension", "records": len(values)}
        if group == ACTORS:
            catalog = read(attack_path)
            if catalog["type"] != ATTACK:
                raise ValueError(f"{attack_path}: expected {ATTACK}")
            patterns = {}
            for entry in catalog["values"]:
                uid = register(entry, str(attack_path))
                patterns[uid] = {"group": ATTACK, "value": required(entry, "value", uid),
                                 "external_id": required(entry["meta"], "external_id", uid)}
            records.update(patterns)
        for index, obj in enumerate(values):
            where = f"{group} values[{index}]"
            uid = register(obj, where)
            value = required(obj, "value", where)
            records[uid] = {"group": group, "value": value}
            metadata[uid] = obj.get("meta", {})
            where += f" ({value})"
            links = obj.get("related", [])
            if not isinstance(links, list):
                raise ValueError(f"{where}: expected related array")
            for n, link in enumerate(links):
                ref = f"{where} related[{n}]"
                dest = identifier(link, "dest-uuid", ref)
                role = required(link, "type", ref)
                edge = uid, role, dest
                if uid == dest:
                    raise ValueError(f"{ref}: self-link {role} {uid}")
                if edge in edges:
                    raise ValueError(f"{ref}: duplicate relationship {role} {dest}")
                edges.add(edge)
        if group == ACTORS:
            check_profiles(values, actors, patterns)
        if group == CAMPAIGNS:
            campaigns = values
        if group == SOFTWARE:
            software = values
        if group == INCIDENTS:
            incidents = values
        if group == MEDIA:
            media = values
        if group == SOCIAL:
            social = values
        if group == JUDICIAL:
            judicial = values
        if group == ENFORCEMENT:
            enforcement = values
        if group == CRYPTO:
            crypto = values
        if group == FINANCE:
            finance = values
        if group == CRIME:
            criminal_groups = values
        if group == POSTS:
            posts = values
        if group == VULNERABILITIES:
            vulnerabilities = values
        if group == REPORTS:
            reports = values
        if group == ASSESSMENTS:
            assessments = values
        if group == RESPONSE:
            response = values

    if ACTORS in groups:
        targeting = {src for src, role, _ in edges if role == "targets"}
        for uid, record in records.items():
            if record["group"] == ACTORS and uid not in targeting:
                raise ValueError(f"{record['value']}: missing extension targets")

    if not any(group["scope"] == "extension" for group in groups.values()):
        raise ValueError("No extension collections found")

    errors, notes = [], []
    for src, role, dst in sorted(edges):
        group = records[src]["group"]
        context = f"{group} / {records[src]['value']} ({src})"
        if dst not in records:
            errors.append(f"{context}: unresolved {role} → {dst}")
            continue
        destination = records[dst]["group"]
        if group == ACTORS and role == "targets":
            if destination == ACTORS or groups.get(destination, {}).get("scope") != "extension":
                errors.append(f"{context}: expected a target in another extension")
        if group != destination:
            continue
        inverse = INVERSES.get(role)
        if group in {"exercise-world-microelectronics", "exercise-world-chemical-industry"}:
            inverse = PRODUCT_INVERSES.get(role, inverse)
        if inverse and (dst, inverse, src) not in edges:
            errors.append(f"{context}: {role} → {dst} missing reverse {inverse}")
        if role == "coordinates-with" and (dst, role, src) not in edges:
            notes.append(f"{context}: one-way {role} → {records[dst]['value']}")
    if errors:
        raise ValueError("\n".join(errors))

    if campaigns:
        check_campaigns(campaigns, records, edges)
    if software:
        check_software(software, records, edges)
    if incidents:
        check_incidents(incidents, records, edges)
    if vulnerabilities:
        check_vulnerabilities(vulnerabilities, records, edges, metadata)
    if reports:
        check_reports(reports, records, edges, read(HERE / "report-discrepancies.json"))

    if assessments:
        check_assessments(assessments, records, edges)
    if response:
        check_response_teams(response, records, edges, metadata)

    if media:
        check_media(media, records, edges, metadata)

    if social:
        check_social(social, records, edges, metadata)

    if posts:
        check_posts(posts, records, edges)

    if criminal_groups:
        check_criminal_groups(criminal_groups, records, edges, metadata)

    if finance:
        check_finance(finance, records, edges, metadata)

    if crypto:
        check_crypto(crypto, records, edges, metadata)

    if enforcement:
        check_enforcement(enforcement, records, edges, metadata)

    if judicial:
        check_judicial(judicial, records, edges, metadata)

    # Keep every local record, but only referenced upstream records.
    targets = {dst for _, _, dst in edges}
    nodes = {k: v for k, v in records.items() if v["group"] not in (BASE, ATTACK) or k in targets}
    return {"groups": groups, "nodes": nodes, "edges": sorted(edges)}, notes


def cross_links(data):
    extensions = {k for k, v in data["groups"].items() if v["scope"] == "extension"}
    pairs = defaultdict(Counter)
    for src, role, dst in data["edges"]:
        a, b = data["nodes"][src]["group"], data["nodes"][dst]["group"]
        if a != b and a in extensions and b in extensions:
            pairs[a, b][role] += 1
    return extensions, pairs


def columns(pairs):
    """Order opposite ends by their neighbours' mean rank to reduce crossings."""
    left = sorted({a for a, b in pairs})
    right = sorted({b for a, b in pairs})

    def rank(node, side, opposite):
        positions = [opposite.index(edge[1 - side]) for edge in pairs if edge[side] == node]
        return sum(positions) / len(positions)

    for _ in range(8):
        left.sort(key=lambda node: rank(node, 0, right))
        right.sort(key=lambda node: rank(node, 1, left))
    return left, right


def label(group):
    slug = group.removeprefix(PREFIX)
    return {"financial-institutions": "Finance", "datacenters": "Data centers", "civil-humanitarian": "Civil & humanitarian",
            "malware-tools": "Malware & tools", "cti-reports": "CTI reports",
            "attribution-assessments": "Attribution", "response-teams": "Response teams"}.get(
        slug, slug.replace("-", " ").capitalize()
    )


def overview(data):
    extensions, pairs = cross_links(data)
    left, right = columns(pairs)
    isolated = sorted(extensions - set(left) - set(right))
    counts = {pair: sum(roles.values()) for pair, roles in pairs.items()}
    colors = ["#11796e", "#425dad", "#b25324", "#8554a2", "#27789d", "#9d3e61"]
    # One labelled port per pair, with extra space between source groups.
    ports, centers = {}, {}
    y = 140
    for a in left:
        start = y
        for b in right:
            if (a, b) in pairs:
                ports[a, b] = y
                y += 22
        centers[a] = (start + y - 22) / 2
        y += 17
    height = y + 42 + 24 * len(isolated)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" viewBox="0 0 1040 {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#162f46">',
        '<title>Direct relationships between Nacre extensions</title>',
        '<desc>Read from left to right. Each line counts directed relationships between two extensions.</desc>',
        '<rect width="100%" height="100%" fill="#f8fafc"/>',
    ]

    def text(x, y, value, size=16, weight=400, color="#162f46", anchor="start"):
        svg.append(f'<text x="{x}" y="{y+size*.34:g}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>')

    text(32, 38, "Nacre  /  Extension relationships", 26, 700)
    text(32, 73, f"{len(extensions)} extensions    ·    {len(pairs)} directed pairs    ·    "
         f"{sum(counts.values())} references between extensions", 16, 400, "#445f74")
    for x, title in [(32, "SOURCE"), (228, "OUT"), (277, "PAIR"), (728, "DESTINATION"), (974, "IN")]:
        text(x, 109, title, 13, 700, "#51677a")
    for a, center in centers.items():
        midpoints = [pos for (src, _), pos in ports.items() if src == a]
        first, last = min(midpoints), max(midpoints)
        svg.append(f'<rect x="21" y="{first-15}" width="300" height="{last-first+30}" rx="7" fill="#eaf0f5"/>')
        text(32, center, label(a), 13 if len(label(a)) > 23 else 15, 600)
        text(244, center, sum(counts.get((a, b), 0) for b in right), 16, 700, "#162f46", "middle")

    for n, b in enumerate(right):
        end = 129 + (n + .5) * (y - 157) / len(right)
        color = colors[n % len(colors)]
        incoming = [a for a in left if (a, b) in pairs]
        for a in incoming:
            start = ports[a, b]
            count = counts[a, b]
            detail = ", ".join(f"{r} × {v}" for r, v in sorted(pairs[a, b].items()))
            title = f"{label(a)} → {label(b)} · {detail}"
            svg.append(f'<g data-source="{escape(a)}" data-target="{escape(b)}"><title>{escape(title)}</title>')
            text(301, start, count, 16, 700, color, "middle")
            svg.append(f'<path d="M325 {start} C480 {start} 530 {end:g} 690 {end:g}" '
                       f'fill="none" stroke="{color}" stroke-width="{1.3+count**.5:.2f}" opacity=".82"/></g>')
        svg.append(f'<path d="M690 {end-6:g} l13 6 -13 6 Z" fill="{color}"/>')
        text(728, end, label(b), 15, 600)
        text(995, end, sum(counts[a, b] for a in incoming), 18, 700, color, "end")
    svg.append(f'<path d="M32 {y-5} H1008" stroke="#cad6de"/>')
    for n, a in enumerate(isolated):
        text(32, y+17+n*24, label(a) + "  ·  No direct links to other extensions", 15)
    text(32, height-16, "Source: Synthetic Exercise World  ·  CC BY 4.0  ·  Each link follows related[].dest-uuid.", 13, 400, "#51677a")
    return "\n".join([*svg, "</svg>", ""])


def focus_chart(data, group, pairs):
    """Show both directions for one extension, with internal and base totals kept separate."""
    outbound = {b: roles for (a, b), roles in pairs.items() if a == group}
    inbound = {a: roles for (a, b), roles in pairs.items() if b == group}
    sources = Counter(data["nodes"][dst]["group"] for src, _, dst in data["edges"]
                      if data["nodes"][src]["group"] == group)
    outgoing = sum(sum(roles.values()) for roles in outbound.values())
    incoming = sum(sum(roles.values()) for roles in inbound.values())
    maximum = max((sum(roles.values()) for rows in (outbound, inbound) for roles in rows.values()), default=1)
    teal, blue, ink, muted = "#097669", "#465bb0", "#162f46", "#465f74"
    svg = []

    def text(x, y, value, size=17, weight=400, color=ink, anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>')

    text(32, 38, "NACRE   /   EXTENSION RELATIONSHIPS", 15, 700, teal)
    text(32, 83, label(group), 32, 700)
    text(1008, 81, f'{data["groups"][group]["records"]} records', 21, 600, muted, "end")
    metrics = [
        ("Outgoing", outgoing, teal, "cross", group, ""),
        ("Incoming", incoming, blue, "cross", "", group),
        ("Internal", sources[group], ink, "within", group, group),
        ("To base world", sources[BASE], ink, "base", group, BASE),
    ]
    if sources[ATTACK] and not sources[group]:
        # These profiles link directly to the external catalogue.
        metrics[2] = ("ATT&CK", sources[ATTACK], ink, "attack", group, ATTACK)
    elif sources[ATTACK] and not sources[BASE]:
        metrics[3] = ("ATT&CK", sources[ATTACK], ink, "attack", group, ATTACK)
    for j, (name, count, color, scope, source, target) in enumerate(metrics):
        x = 32 + j * 248
        if j == 2:
            svg.append('<g class="secondary">')
        if count:
            svg.append(f'<g data-source="{escape(source)}" data-target="{escape(target)}" '
                       f'data-scope="{scope}"><title>{name} · {count}</title>')
        svg.append(f'<rect x="{x}" y="108" width="232" height="96" rx="9" fill="#eaf0f5"/>')
        text(x+18, 139, name, 17, 600, muted)
        text(x+18, 185, count, 35, 700, color)
        if count:
            svg.append('</g>')

    svg.extend(['</g>', '<g class="breakdown">'])
    y = 247
    for heading, rows, color in [("Outgoing to", outbound, teal), ("Incoming from", inbound, blue)]:
        text(32, y, heading, 20, 700, color)
        text(534, y, "Links", 16, 600, muted, "end")
        text(569, y, "Relationship type", 16, 600, muted)
        y += 14
        if not rows:
            text(32, y+31, "No references in this direction", 17, 400, muted)
            y += 46
        for other, roles in sorted(rows.items(), key=lambda item: (-sum(item[1].values()), item[0])):
            a, b = (group, other) if rows is outbound else (other, group)
            count = sum(roles.values())
            details = [f"{role} × {n}" for role, n in sorted(roles.items(), key=lambda x: (-x[1], x[0]))]
            height = 48 + 23 * (len(details)-1)
            mid = y + height // 2
            svg.extend([
                f'<g data-source="{escape(a)}" data-target="{escape(b)}" data-scope="cross">',
                f'<title>{escape(label(a))} → {escape(label(b))} · {escape(", ".join(details))}</title>',
                f'<rect x="25" y="{y}" width="990" height="{height}" fill="#f8fafc"/>',
                f'<path d="M32 {y}h976" stroke="#d6e1ea"/>',
                f'<rect x="303" y="{mid-7}" width="172" height="14" rx="3" fill="#e0e9f0"/>',
                f'<rect x="303" y="{mid-7}" width="{172*count/maximum:.2f}" height="14" rx="3" fill="{color}"/>',
            ])
            text(32, mid+6, label(other), 17, 600)
            text(534, mid+7, count, 20, 700, color, "end")
            for index, detail in enumerate(details):
                text(569, y+30+23*index, detail, 17, 400, muted)
            svg.append('</g>')
            y += height
        y += 40
    text(32, y, "Bars count direct links between extensions.", 16, 400, muted)
    svg.append('</g>')
    y += 25
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{y}" viewBox="0 0 1040 {y}" '
        'font-family="DejaVu Sans, sans-serif">',
        f'<title>{escape(label(group))} relationships on Nacre</title>',
        f'<desc>{outgoing} outgoing and {incoming} incoming cross-extension links. '
        f'{sources[group]} internal links and {sources[BASE]} references to the base world.</desc>',
        '<rect width="100%" height="100%" fill="#f8fafc"/>',
        *svg, '</svg>', ''
    ])


def target_matrix(names, targets):
    """One symbol per target UUID. Sharing is measured across the full roster."""
    cells = defaultdict(list)
    totals = Counter()
    for row in targets:
        for actor in row["actors"]:
            cells[row["group"], actor].append(row)
            totals[row["group"]] += 1
    width, height = 362 + 41 * len(names), 214 + 37 * len(totals)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · Fictional targets by actor and extension</title>',
        '<desc>Columns show TA numbers. Each U marks a record unique to one actor. '
        'Each S marks a record shared with at least one other actor.</desc>',
        '<rect width="100%" height="100%" fill="#101d28"/>',
        '<text x="26" y="46" font-weight="700" font-size="30">Nacre · Targets by actor and extension</text>',
        f'<text x="26" y="81" font-size="17">{sum(totals.values())} fictional assignments across '
        f'{len(targets)} records</text>',
        '<text x="610" y="81" font-size="17" fill="#8fe6d2">U   Unique record</text>',
        '<text x="825" y="81" font-size="17" fill="#ffd18c">S   Shared record</text>',
        '<g font-size="15" font-weight="700" text-anchor="middle">',
        '<text x="26" y="123" text-anchor="start">EXTENSION</text>',
        '<text x="293" y="123">LINKS</text>',
    ]
    for j, name in enumerate(names):
        code = name.split()[0].removeprefix("TA-")
        svg.append(f'<text x="{351+j*41}" y="123"><title>{escape(name)}</title>{escape(code)}</text>')
    for i, group in enumerate(sorted(totals, key=lambda g: (-totals[g], g))):
        y = 138 + 37*i
        svg.append(f'<text x="26" y="{y+22}" text-anchor="start">{escape(label(group))}</text>'
                   f'<text x="293" y="{y+22}">{totals[group]}</text>')
        for j, name in enumerate(names):
            x = 333 + j*41
            records = cells[group, name]
            if not records:
                svg.append(f'<rect x="{x}" y="{y}" width="37" height="33" rx="4" fill="#203444"/>')
                continue
            title = name + " · " + ", ".join(r["name"] for r in records)
            svg.append(f'<g data-actor="{escape(name)}" data-group="{escape(group)}">'
                       f'<title>{escape(title)}</title>'
                       f'<rect x="{x}" y="{y}" width="37" height="33" rx="4" fill="#385163"/>')
            for n, record in enumerate(records):
                symbol, color = ("U", "#8fe6d2") if len(record["actors"]) == 1 else ("S", "#ffd18c")
                cx = x + 18 + (2*n - len(records) + 1)*7
                svg.append(f'<text x="{cx}" y="{y+22}" fill="{color}">{symbol}</text>')
            svg.append("</g>")
    svg.append(f'</g><text x="26" y="{height-26}" font-size="16">'
               'Columns show TA numbers. Each letter represents one record. Blank cells have no assignment.</text>')
    return "\n".join([*svg, "</svg>", ""])


def actor_views(data, techniques):
    """Generate both matrices and the comparison from direct profile relationships."""
    nodes = data["nodes"]
    actors = {src: nodes[dst]["value"] for src, role, dst in data["edges"]
              if nodes[src]["group"] == ACTORS and role == "models-role-of"}
    profiles = defaultdict(set)
    assignments = defaultdict(list)
    for src, role, dst in data["edges"]:
        if src in actors and role == "uses":
            profiles[actors[src]].add(nodes[dst]["external_id"])
        if src in actors and role == "targets":
            assignments[dst].append(actors[src])
    names = sorted(profiles)
    rows = [{"id": t["meta"]["external_id"], "name": t["value"].rsplit(" - ", 1)[0],
             "uuid": t["uuid"], "actors": [a for a in names if t["meta"]["external_id"] in profiles[a]]}
            for t in techniques]
    targets = [{"uuid": uid, "name": nodes[uid]["value"], "group": nodes[uid]["group"],
                "extension": label(nodes[uid]["group"]), "actors": sorted(assigned)}
               for uid, assigned in assignments.items()]
    targets.sort(key=lambda t: (t["extension"], t["name"], t["uuid"]))
    matrix = target_matrix(names, targets)
    payload = json.dumps({"techniques": rows, "targets": targets}, ensure_ascii=False).replace("<", r"\u003c")
    html = (HERE / "compare-template.html").read_text(encoding="utf-8").replace("<!-- DATA -->", payload)

    html = html.replace("<!-- TARGETS -->", matrix)
    width, height = 346 + 41 * len(names), 210 + 37 * len(names)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · Shared ATT&amp;CK techniques</title>',
        '<desc>Each cell counts exact technique IDs common to the row and column actors.</desc>',
        '<rect width="100%" height="100%" fill="#101d28"/>',
        '<text x="30" y="52" font-weight="700" font-size="32">Nacre · Shared ATT&amp;CK techniques</text>',
        '<text x="31" y="86" font-size="17">Choose a row and a TA number. Darker green means more shared IDs.</text>',
    ]
    colors = ["#203241", "#d0ede8", "#92d9cb", "#47bfa8", "#168673", "#096354", "#064b44"]
    for i, a in enumerate(names):
        y = 145 + i * 37
        svg.append(f'<text x="30" y="{y+22}" font-size="17">{escape(a)}</text>')
        svg.append(f'<text x="{322+41*i}" y="128" font-size="15" text-anchor="middle">{escape(a.split()[0].removeprefix("TA-"))}</text>')
        for j, b in enumerate(names):
            n = len(profiles[a] & profiles[b])
            fill = "#384e65" if i == j else colors[min(n, len(colors)-1)]
            ink = "#122535" if 0 < n < 4 and i != j else "#f2fafb"
            x = 303 + 41*j
            svg.append(f'<g><title>{escape(a)} / {escape(b)} · {n}</title>'
                       f'<rect x="{x}" y="{y}" width="38" height="34" rx="4" fill="{fill}"/>'
                       f'<text x="{x+19}" y="{y+23}" text-anchor="middle" fill="{ink}" font-size="17">{n}</text></g>')
    svg.append(f'<text x="30" y="{height-24}" font-size="16">Diagonal = profile size. Counts reflect fictional assignments only.</text>')
    return {"compare.html": html, "actor-targets.svg": matrix, "actor-overlap.svg": "\n".join([*svg, "</svg>", ""])}


def software_matrix(rows, actors):
    """Group reports by software UUID and actor, retaining each campaign number."""
    items = {}
    cells = defaultdict(list)
    for row in rows:
        for item in row["software"]:
            items[item["uuid"]] = item
            cells[item["uuid"], row["actor"]].append(row["code"])
    width = 550 + 36*len(actors)

    def heading(item):
        if item["kind"] == "exercise-tool":
            return "Dual-use tools"
        return item["context"] + " · " + item.get("vendor", "malware families")

    categories = list(dict.fromkeys(heading(item) for item in sorted(items.values(), key=lambda i: i["code"])))
    ordered = sorted(items.items(), key=lambda pair: (categories.index(heading(pair[1])), pair[1]["code"]))
    height = 176 + 38*len(items) + 32*len(categories)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · Malware families and tools by actor</title>',
        '<desc>Columns identify actor profiles. Numbers in each cell identify the campaigns '
        'reporting that software. ATT&amp;CK IDs cover the whole row.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        '<text x="24" y="46" font-size="31" font-weight="700">Nacre · Malware families and tools</text>',
        '<text x="24" y="80" font-size="17">Read down an actor column for campaign numbers (NC). '
        'Read across to compare profiles. ATT&amp;CK IDs cover the whole row.</text>',
        '<text x="24" y="120" font-size="15" font-weight="700">SOFTWARE  /  ACTOR (TA)</text>',
        f'<text x="{width-280}" y="120" font-size="15" font-weight="700">MITRE ATT&amp;CK</text>',
    ]
    for j, actor in enumerate(actors):
        number = actor.split()[0].removeprefix("TA-")
        svg.append(f'<text x="{268+36*j}" y="120" font-size="14" text-anchor="middle">'
                   f'<title>{escape(actor)}</title>{escape(number)}</text>')
    y, context = 130, None
    for uid, item in ordered:
        color = "#89e3cc" if item["kind"] == "malware-family" else "#ffcb81"
        title = heading(item)
        if title != context:
            context = title
            svg.append(f'<text x="24" y="{y+22}" fill="{color}" font-weight="700" font-size="16">{escape(title)}</text>')
            y += 32
        svg.append(f'<g data-software="{uid}"><rect x="14" y="{y}" width="{width-28}" height="36" fill="#1d3547"/>'
                   f'<text x="24" y="{y+23}" font-size="16">{escape(item["value"])}</text>'
                   f'<text x="{width-280}" y="{y+23}" font-size="15">{escape(" · ".join(item["techniques"]))}</text>')
        for j, actor in enumerate(actors):
            codes = cells[uid, actor]
            x = 251 + j*36
            fill = color if codes else "#142b3c"
            svg.append(f'<rect x="{x}" y="{y+1}" width="34" height="34" rx="4" fill="{fill}"/>')
            for k, code in enumerate(codes):
                baseline = y+23 if len(codes) == 1 else y+15+15*k
                svg.append(f'<text x="{x+17}" y="{baseline}" text-anchor="middle" fill="#102334" '
                           f'font-size="14" font-weight="700"><title>{escape(actor)} · {escape(code)}</title>'
                           f'{escape(code.removeprefix("NC-"))}</text>')
        svg.append('</g>')
        y += 38
    svg.append(f'<text x="24" y="{y+28}" font-size="16">Fictional exercise reports. Shared software alone cannot establish attribution.</text>')
    return "\n".join([*svg, "</svg>", ""])


def campaign_views(data):
    """Render a printable timeline and the same selectable bars in the standalone view."""
    nodes = data["nodes"]
    links = defaultdict(lambda: defaultdict(list))
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] == CAMPAIGNS:
            links[src][role].append(dst)
        elif nodes[src]["group"] == SOFTWARE and role == "used-by" and nodes[dst]["group"] == CAMPAIGNS:
            links[dst]["software"].append({**nodes[src], "uuid": src})
    rows = []
    for uid, refs in links.items():
        actor, = refs["attributed-to"]
        targets = [{"uuid": k, "name": nodes[k]["value"], "extension": label(nodes[k]["group"])}
                   for k in refs["targets"]]
        techniques = [{"uuid": k, "id": nodes[k]["external_id"], "name": nodes[k]["value"].rsplit(" - ", 1)[0]}
                      for k in refs["uses"]]
        rows.append({**nodes[uid], "uuid": uid, "actor": nodes[actor]["value"].split(" · ")[0],
                     "software": sorted(refs["software"], key=lambda s: s["code"]),
                     "actor_uuid": actor, "targets": sorted(targets, key=lambda t: t["name"]),
                     "techniques": sorted(techniques, key=lambda t: t["id"])})
    rows.sort(key=lambda r: (r["actor"], r["start"], r["code"]))
    actors = sorted({r["actor"] for r in rows})
    year = date.fromisoformat(rows[0]["start"]).year
    origin = date(year, 1, 1)
    days = (date(year+1, 1, 1) - origin).days
    height = 201 + 40*len(actors)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · Fictional campaign reporting windows</title>',
        '<desc>Each row shows one actor. Bars span the first through last reported dates, inclusive.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        f'<text x="26" y="46" font-size="31" font-weight="700">Nacre · Campaigns in {year}</text>',
        f'<text x="26" y="82" font-size="17">{len(rows)} fictional campaigns across {len(actors)} actor profiles</text>',
        '<text x="26" y="127" font-size="16" font-weight="700">THREAT ACTOR</text>',
    ]
    for j, (name, color) in enumerate([("First campaign", "#89e3cc"), ("Second campaign", "#ffcb81")]):
        x = 770 + j*216
        svg.append(f'<rect x="{x}" y="66" width="18" height="18" rx="4" fill="{color}"/>'
                   f'<text x="{x+26}" y="81" font-size="16">{name}</text>')
    for i, actor in enumerate(actors):
        y = 142 + i*40
        svg.append(f'<rect x="16" y="{y}" width="1208" height="39" fill="{"#1d3547" if i%2 else "#182e3f"}"/>'
                   f'<text x="26" y="{y+25}" font-size="17">{escape(actor)}</text>')
    for m, name in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1):
        x = 308 + (date(year, m, 1)-origin).days * 912/days
        svg.append(f'<text x="{x+35:.1f}" y="127" font-size="16" text-anchor="middle">{name}</text>'
                   f'<path d="M{x:.1f} 142 V{height-59}" stroke="#3b5567"/>')
    counts = Counter()
    for row in rows:
        first, last = (date.fromisoformat(row[k]) for k in ("start", "end"))
        if first.year != year or last.year != year:
            raise ValueError("Campaign timeline expects one exercise year")
        x = 308 + (first-origin).days * 912/days
        width = ((last-first).days+1) * 912/days
        y = 148 + actors.index(row["actor"])*40
        color = "#89e3cc" if not counts[row["actor"]] else "#ffcb81"
        counts[row["actor"]] += 1
        svg.append(f'<g data-code="{escape(row["code"])}"><title>{escape(row["actor"])} · {escape(row["value"])} · '
                   f'{first} to {last}</title><rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="28" rx="5" fill="{color}"/>'
                   f'<text x="{x+width/2:.1f}" y="{y+19}" text-anchor="middle" fill="#102334" '
                   f'font-size="15" font-weight="700">{escape(row["code"])}</text></g>')
    svg.append(f'<text x="26" y="{height-22}" font-size="16">Bars cover the first and last reported dates. '
               'Overlapping dates alone do not establish a connection.</text>')
    timeline = "\n".join([*svg, "</svg>", ""])
    payload = json.dumps(rows, ensure_ascii=False).replace("<", r"\u003c")
    html = (HERE / "campaigns-template.html").read_text(encoding="utf-8")
    files = {"campaigns.svg": timeline}
    if SOFTWARE in data["groups"]:
        files["software.svg"] = software_matrix(rows, actors)
        html = html.replace("<!-- MATRIX -->", files["software.svg"])
    files["campaigns.html"] = html.replace("<!-- TIMELINE -->", timeline).replace("<!-- DATA -->", payload)
    return files


def incident_views(data):
    """Render the register and the printable occurrence timeline from the same links."""
    nodes = data["nodes"]
    links = defaultdict(lambda: defaultdict(list))
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] == INCIDENTS:
            links[src][role].append(dst)

    def reference(uid):
        return {"uuid": uid, "name": nodes[uid]["value"]}

    rows = []
    for uid, refs in links.items():
        actor, = refs["attributed-to"]
        campaign, = refs["part-of"]
        target, = refs["affects"]
        rows.append({**nodes[uid], "uuid": uid, "campaign": reference(campaign),
                     "actor": {**reference(actor), "name": nodes[actor]["value"].split(" · ")[0]},
                     "target": reference(target), "extension": label(nodes[target]["group"]),
                     "software": sorted(map(reference, refs["associated-with"]), key=lambda item: item["name"])})
    rows.sort(key=lambda row: (row["occurred"], row["code"]))
    actors = sorted({row["actor"]["name"] for row in rows})
    year = date.fromisoformat(rows[0]["occurred"]).year
    origin = date(year, 1, 1)

    def position(iso):
        day = date.fromisoformat(iso)
        if day.year != year:
            raise ValueError("Incident timeline expects one exercise year")
        return 320 + (day - origin).days * 3

    height = 201 + 36*len(actors)
    colors = {"low": "#89e3cc", "moderate": "#ffcf83", "high": "#ff9289"}
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · Cyber incidents by actor and severity</title>',
        '<desc>Each letter marks a fictional incident. L means low, M moderate and H high severity. '
        'Each row shows the actor named in the attribution assessment.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        f'<text x="24" y="46" font-weight="700" font-size="31">Nacre · Cyber incidents in {year}</text>',
        f'<text x="24" y="83" font-size="18">{len(rows)} incidents across {len(actors)} actor profiles</text>',
        '<text x="24" y="126" font-weight="700" font-size="15">ATTRIBUTED ACTOR</text>',
    ]

    def marker(level):
        return (f'<rect x="-12" y="-12" width="24" height="24" rx="6" fill="{colors[level]}"/>'
                f'<text y="5" text-anchor="middle" fill="#102334" font-size="15" font-weight="700">{level[0].upper()}</text>')

    totals = Counter(row["severity"] for row in rows)
    for i, level in enumerate(colors):
        svg.append(f'<g transform="translate({850+195*i} 76)">{marker(level)}'
                   f'<text x="22" y="6" font-size="17">{level.title()} · {totals[level]}</text></g>')
    for i, actor in enumerate(actors):
        y = 142 + i*36
        fill = "#1d3547" if i % 2 else "#182e3f"
        svg.append(f'<rect x="14" y="{y}" width="1412" height="35" fill="{fill}"/>'
                   f'<text x="24" y="{y+24}" font-size="17">{escape(actor)}</text>')
    for m, name in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1):
        x = position(date(year, m, 1).isoformat())
        svg.append(f'<text x="{x+44}" y="126" font-size="16" text-anchor="middle">{name}</text>'
                   f'<path d="M{x} 142 V{height-59}" stroke="#3b5567"/>')
    for row in rows:
        y = 160 + actors.index(row["actor"]["name"])*36
        title = f'{row["value"]} · {row["target"]["name"]} · {row["severity"]} · {row["occurred"]} / reported {row["reported"]}'
        svg.append(f'<g data-incident="{escape(row["code"])}" data-occurred="{position(row["occurred"])}" '
                   f'data-reported="{position(row["reported"])}" data-y="{y}" transform="translate({position(row["occurred"])} {y})">'
                   f'<title>{escape(title)}</title>{marker(row["severity"])}</g>')
    svg.append(f'<text x="24" y="{height-23}" font-size="17"><tspan id="basis">Occurrence date</tspan>'
               ' · Severity reflects recovery time. Attribution confidence is assessed separately.</text>')
    timeline = "\n".join([*svg, "</svg>", ""])
    payload = json.dumps(rows, ensure_ascii=False).replace("<", r"\u003c")
    html = (HERE / "incidents-template.html").read_text(encoding="utf-8")
    return {"incidents.svg": timeline,
            "incidents.html": html.replace("<!-- TIMELINE -->", timeline).replace("<!-- DATA -->", payload)}


def report_views(data):
    """Position reports by the actor named by the publisher, including disputed mentions."""
    nodes = data["nodes"]
    links = defaultdict(lambda: defaultdict(list))
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] == REPORTS and role != "publishes":
            links[src][role].append(dst)

    def ref(uid):
        return {"uuid": uid, "name": nodes[uid]["value"]}

    rows = []
    for uid, refs in links.items():
        provider, = refs["published-by"]
        mentions = {nodes[u]["group"]: u for u in refs["mentions"]}
        actor = mentions[ACTORS]
        rows.append({**nodes[uid], "uuid": uid, "provider": ref(provider),
                     "category": nodes[provider]["category"], "profile": nodes[provider]["summary"],
                     "actor": {"uuid": actor, "name": nodes[actor]["value"].split(" · ")[0]},
                     "campaign": ref(mentions[CAMPAIGNS]),
                     "incidents": sorted(map(ref, refs["documents"]), key=lambda c: c["name"])})
    rows.sort(key=lambda r: (r["published"], r["code"]))
    providers = sorted({r["provider"]["name"] for r in rows})
    actors = sorted({r["actor"]["name"] for r in rows})
    cells = defaultdict(list)
    for row in rows:
        cells[row["actor"]["name"], row["provider"]["name"]].append(row)

    styles = {"Campaign review": ("R", "#89e3cc"), "Case note": ("N", "#a7ceff"),
              "Marketing brief": ("M", "#ffcb81")}
    width, height = 330 + 142*len(providers), 230 + 42*len(actors)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · CTI reports by publisher and named actor</title>',
        '<desc>Each cell lists report numbers. R denotes a campaign review, N a case note and M a marketing brief. '
        'The rows follow published claims, including intentionally incorrect attributions.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        '<text x="24" y="46" font-weight="700" font-size="31">Nacre · Who reported which actor?</text>',
        f'<text x="24" y="85" font-size="18">{len(rows)} publications from {len(providers)} providers</text>',
        '<text x="24" y="150" font-size="16" font-weight="700">ACTOR NAMED IN REPORT</text>',
    ]
    for j, (form, (letter, color)) in enumerate(styles.items()):
        x = 592 + j*278
        svg.append(f'<rect x="{x}" y="67" width="22" height="22" rx="4" fill="{color}"/>'
                   f'<text x="{x+32}" y="84" font-size="17">{letter} · {form}</text>')
    for j, provider in enumerate(providers):
        code, name = provider.split(" · ", 1)
        x = 380 + j*142
        svg.append(f'<text x="{x}" y="129" text-anchor="middle" font-weight="700" font-size="16">{escape(code)}</text>'
                   f'<text x="{x}" y="153" text-anchor="middle" font-size="14">{escape(name)}</text>')
    for i, actor in enumerate(actors):
        y = 172 + i*42
        fill = "#1d3547" if i % 2 else "#182e3f"
        svg.append(f'<rect x="14" y="{y}" width="{width-28}" height="41" fill="{fill}"/>'
                   f'<text x="24" y="{y+27}" font-size="17">{escape(actor)}</text>')
        for j, provider in enumerate(providers):
            x = 380 + j*142
            svg.append(f'<path d="M{x-71} {y}v41" stroke="#3b5567"/>')
            reports = cells[actor, provider]
            for k, r in enumerate(reports):
                pos = x + (k-(len(reports)-1)/2)*66
                form = r["form"]
                letter, color = styles[form]
                title = f'{r["value"]} · {provider} · {actor} · {form}'
                svg.append(f'<g data-report="{escape(r["code"])}"><title>{escape(title)}</title>'
                           f'<rect x="{pos-30}" y="{y+6}" width="60" height="30" rx="6" fill="{color}"/>'
                           f'<text x="{pos}" y="{y+26}" text-anchor="middle" fill="#102334" font-size="15" '
                           f'font-weight="700">{letter} {escape(r["code"].removeprefix("IR-"))}</text></g>')
    svg.append(f'<text x="24" y="{height-23}" font-size="17">Read M 003 as marketing brief IR-003. '
               'Rows show publisher claims. Check each attribution against the cited incidents.</text>')
    matrix = "\n".join([*svg, "</svg>", ""])
    payload = json.dumps(rows, ensure_ascii=False).replace("<", r"\u003c")
    html = (HERE / "reports-template.html").read_text(encoding="utf-8")
    return {"reports.svg": matrix,
            "reports.html": html.replace("<!-- MATRIX -->", matrix).replace("<!-- DATA -->", payload)}


def assessment_views(data):
    """Build the full as-of register and a printable comparison of the contested cases."""
    nodes = data["nodes"]
    refs = defaultdict(lambda: defaultdict(list))
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] in {ASSESSMENTS, REPORTS}:
            refs[src][role].append(dst)

    def publication(uid):
        publisher, = refs[uid]["published-by"]
        mentions = {nodes[m]["group"]: m for m in refs[uid]["mentions"]}
        actor, campaign = mentions[ACTORS], mentions[CAMPAIGNS]
        return {"uuid": uid, "code": nodes[uid]["code"], "name": nodes[uid]["value"],
                "published": nodes[uid]["published"], "form": nodes[uid]["form"],
                "provider": nodes[publisher]["value"], "provider_uuid": publisher,
                "actor": nodes[actor]["value"].split(" · ")[0], "actor_uuid": actor,
                "campaign": nodes[campaign]["value"], "campaign_uuid": campaign}

    histories = defaultdict(list)
    for uid, node in nodes.items():
        if node["group"] == ASSESSMENTS:
            incident, = refs[uid]["documents"]
            sources = sorted(map(publication, refs[uid]["based-on"]), key=lambda p: (p["published"], p["code"]))
            histories[incident].append({**node, "uuid": uid, "sources": sources})
    cases = [{"uuid": k, "name": nodes[k]["value"], "code": nodes[k]["code"],
              "history": sorted(v, key=lambda row: row["revision"])} for k, v in histories.items()]
    cases.sort(key=lambda c: c["code"])
    disputed = [case for case in cases if case["history"][-1]["disputed"]]
    height = 201 + 69*len(disputed)
    colors = {"revised": "#89e3cc", "retained": "#a7ceff", "unresolved": "#ffcb81"}
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1330 {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · Conflicting attribution assessments</title>',
        '<desc>Each row compares the first and second publications with the subsequent desk decision. '
        'Amber text identifies disputed identifiers. Open means the desk withheld a finding.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        '<text x="24" y="46" font-weight="700" font-size="31">Nacre · Conflicting attribution assessments</text>',
        f'<text x="24" y="82" font-size="18">{len(disputed)} disputed cases · Amber identifiers differ between reports. '
        'The desk reviews each case seven days after the second publication.</text>',
    ]
    for x, name in [(24, "INCIDENT"), (231, "FIRST PUBLICATION"), (545, "SECOND PUBLICATION"), (871, "DESK REVIEW")]:
        svg.append(f'<text x="{x}" y="128" font-size="16" font-weight="700">{name}</text>')
    for i, case in enumerate(disputed):
        y = 144 + 69*i
        last = case["history"][-1]
        fill = "#1d3547" if i % 2 else "#182e3f"
        svg.append(f'<g data-case="{escape(case["code"])}"><title>{escape(case["name"])}</title>'
                   f'<rect x="14" y="{y}" width="1302" height="68" fill="{fill}"/>'
                   f'<text x="24" y="{y+28}" font-size="18">{escape(case["code"])}</text>'
                   f'<text x="24" y="{y+52}" font-size="16" fill="#b9cddd">{escape(" + ".join(last["disputed"]))}</text>')
        for x, source in zip((231, 545), last["sources"]):
            svg.append(f'<text x="{x}" y="{y+26}" font-size="16" fill="#b9cddd">{source["published"]} · '
                       f'{escape(source["provider"].split()[0])} · {escape(source["code"])}</text>')
            for offset, field in [(0, "actor"), (97, "campaign")]:
                color = "#ffcb81" if field in last["disputed"] else "#eef6fa"
                svg.append(f'<text x="{x+offset}" y="{y+52}" font-size="19" font-weight="700" fill="{color}">'
                           f'{escape(source[field].split()[0])}</text>')
        status = last["status"]
        decision = " · ".join(last["decision"].get(k, "Open") for k in ("actor", "campaign"))
        svg.append(f'<text x="871" y="{y+26}" font-size="16" fill="#b9cddd">{last["assessed"]} · '
                   f'{last["confidence"]} confidence</text>'
                   f'<text x="871" y="{y+52}" font-size="19" font-weight="700">{escape(decision)}</text>'
                   f'<text x="1293" y="{y+41}" font-size="18" text-anchor="end" font-weight="700" '
                   f'fill="{colors[status]}">{status.title()}</text></g>')
    svg.append(f'<text x="24" y="{height-23}" font-size="17">Decisions list actor first, then campaign. '
               'Open means the desk withheld that finding. Revised and retained refer to the first assessment.</text>')
    chart = "\n".join([*svg, "</svg>", ""])
    payload = json.dumps(cases, ensure_ascii=False).replace("<", r"\u003c")
    html = (HERE / "attribution-template.html").read_text(encoding="utf-8")
    return {"attribution.svg": chart, "attribution.html": html.replace("<!-- DATA -->", payload)}


def sharing_views(data):
    """Summarize incident assignments and the subset circulated to each membership."""
    nodes = data["nodes"]
    refs = defaultdict(lambda: defaultdict(list))
    assigned, revisions, members = defaultdict(list), defaultdict(list), defaultdict(list)
    for src, role, dst in data["edges"]:
        refs[src][role].append(dst)
        if nodes[src]["group"] == RESPONSE:
            if role == "assigned":
                assigned[dst].append(src)
            if role == "member-of":
                members[dst].append(src)
        if nodes[src]["group"] == ASSESSMENTS and role == "documents":
            revisions[dst].append(src)

    def desks(*kinds):
        return sorted((u for u, n in nodes.items() if n["group"] == RESPONSE and n["kind"] in kinds),
                      key=lambda u: nodes[u]["code"])

    certs = desks("national-cert", "cross-border-cert")
    teams = desks("sector-csirt")
    directory = {u: n for u, n in nodes.items() if n["group"] == RESPONSE}
    forums = {}
    for team in teams:
        forum, = refs[team]["operator-of"]
        forums[team] = {"uuid": forum, "members": sorted(members[forum], key=lambda k: nodes[k]["code"])}
    cases, reports = [], {}
    counts, shared = Counter(), Counter()
    for case in sorted(assigned, key=lambda u: nodes[u]["code"]):
        cert, = set(assigned[case]) & set(certs)
        team, = set(assigned[case]) & set(teams)
        forum = forums[team]["uuid"]
        target, = refs[case]["affects"]
        history = []
        for uid in sorted(revisions[case], key=lambda k: nodes[k]["revision"]):
            finding = nodes[uid]
            sources = sorted(refs[uid]["based-on"], key=lambda k: nodes[k]["published"])
            for report in sources:
                provider, = refs[report]["published-by"]
                reports[report] = {"name": nodes[report]["value"], "code": nodes[report]["code"],
                                   "provider": nodes[provider]["value"], "provider_uuid": provider}
            history.append({"uuid": uid, "code": finding["code"], "date": finding["assessed"],
                            "status": finding["status"], "reports": sources,
                            "shared": uid in refs[forum]["shares"]})
        counts[cert, team] += 1
        shared[cert, team] += any(h["shared"] for h in history)
        cases.append({"uuid": case, "code": nodes[case]["code"], "name": nodes[case]["value"],
                      "target": nodes[target]["value"], "reported": nodes[case]["reported"],
                      "cert": cert, "team": team, "history": history})

    width, height = 306 + 160*len(teams), 275 + 51*len(certs)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · Response teams and information sharing</title>',
        '<desc>Rows show CERTs. Columns pair a sector CSIRT with its community. Each occupied cell '
        'shows assigned incidents followed by the number with a member bulletin.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        '<text x="24" y="46" font-weight="700" font-size="31">Nacre · Response teams and information sharing</text>',
        f'<text id="matrixTotal" x="24" y="84" font-size="18">{len(cases)} incidents · {sum(shared.values())} member bulletins</text>',
        '<text x="516" y="84" font-size="18">Read each cell as</text>',
        '<text x="682" y="84" font-size="18" font-weight="700" fill="#89e3cc">assigned incidents</text>',
        '<text x="882" y="84" font-size="18">/</text>',
        '<text x="907" y="84" font-size="18" font-weight="700" fill="#ffcb81">member bulletins</text>',
        '<text x="24" y="133" font-size="15" font-weight="700">CERT / SECTOR CSIRT</text>',
        '<text x="24" y="158" font-size="15" fill="#bfd2dd">Sharing community</text>',
    ]
    for j, team in enumerate(teams):
        x = 367 + j*160
        name = nodes[team]["value"].split(" · ")[1].removesuffix(" CSIRT")
        forum = nodes[forums[team]["uuid"]]["value"].split(" · ")[1]
        svg.append(f'<text x="{x}" y="133" font-weight="700" text-anchor="middle" font-size="17">{escape(name)}</text>'
                   f'<text x="{x}" y="158" text-anchor="middle" font-size="14" fill="#bfd2dd">{escape(forum)}</text>')
    for i, cert in enumerate(certs):
        y = 176 + i*51
        fill = "#1d3547" if i % 2 else "#182e3f"
        svg.append(f'<rect x="14" y="{y}" width="{width-28}" height="50" fill="{fill}"/>'
                   f'<text x="24" y="{y+31}" font-size="17">{escape(nodes[cert]["value"])}</text>')
        for j, team in enumerate(teams):
            x = 367 + j*160
            total, sent = counts[cert, team], shared[cert, team]
            if not total:
                svg.append(f'<text x="{x}" y="{y+31}" text-anchor="middle" fill="#829eaf">—</text>')
                continue
            title = f'{nodes[cert]["value"]} · {nodes[team]["value"]} · {total} assigned · {sent} shared'
            svg.append(f'<g data-cert="{cert}" data-team="{team}"><title>{escape(title)}</title>'
                       f'<rect x="{x-67}" y="{y+5}" width="134" height="40" rx="6" fill="#102334"/>'
                       f'<text x="{x}" y="{y+32}" text-anchor="middle" font-size="20" font-weight="700">'
                       f'<tspan fill="#89e3cc">{total}</tspan> / <tspan fill="#ffcb81">{sent}</tspan></text></g>')
    svg.append(f'<text x="24" y="{height-56}" font-size="17">A dash means no assignment. Zero bulletins means the pair handled cases without circulating a finding.</text>'
               f'<text x="24" y="{height-26}" font-size="17">Only aligned, revised and retained findings go to members. The original source reports stay with the response teams.</text>')
    matrix = "\n".join([*svg, "</svg>", ""])
    payload = json.dumps({"directory": directory, "forums": forums, "cases": cases, "reports": reports},
                         ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    html = (HERE / "sharing-template.html").read_text(encoding="utf-8")
    return {"sharing.svg": matrix,
            "sharing.html": html.replace("<!-- MATRIX -->", matrix).replace("<!-- DATA -->", payload)}


def vulnerability_views(data):
    """Render a printable catalogue and case-level drill-down from the same UUIDs."""
    nodes = data["nodes"]
    links = defaultdict(lambda: defaultdict(list))
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] in {VULNERABILITIES, INCIDENTS}:
            links[src][role].append(dst)
    rows = []
    for uid, node in nodes.items():
        if node["group"] != VULNERABILITIES:
            continue
        cases = []
        for case in links[uid]["references"]:
            actor, = links[case]["attributed-to"]
            campaign, = links[case]["part-of"]
            target, = links[case]["affects"]
            cases.append({"uuid": case, "code": nodes[case]["code"], "value": nodes[case]["value"],
                          "actor": nodes[actor]["value"].split(" · ")[0], "actor_uuid": actor,
                          "campaign": nodes[campaign]["value"], "campaign_uuid": campaign,
                          "target": nodes[target]["value"], "confidence": nodes[case]["confidence"],
                          "status": nodes[case]["status"]})
        rows.append({**node, "uuid": uid, "product_uuid": next(iter(links[uid]["affects"]), ""),
                     "cases": sorted(cases, key=lambda case: case["code"])})
    rows.sort(key=lambda row: (row["kind"] != "software", row["code"]))

    height = 136 + 44*len(rows) + 48*len({row["kind"] for row in rows})
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eef6fa">',
        '<title>Nacre · Software and hardware vulnerabilities</title>',
        '<desc>Fictional GCVE advisories with version changes and related incident numbers.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        '<text x="24" y="46" font-weight="700" font-size="30">Nacre · Vulnerability register</text>',
        '<text x="1136" y="44" text-anchor="end" fill="#89e3cc">GNA 65534   /   EXERCISE ONLY</text>',
    ]
    columns = (24, 288, 532, 705, 880, 1000)
    for x, title in zip(columns, ["GCVE ID", "PRODUCT", "AFFECTED → FIXED", "IMPACT", "SEVERITY", "INC-2025-…"]):
        svg.append(f'<text x="{x}" y="90" font-size="14" font-weight="700" fill="#b3cadb">{title}</text>')
    y, kind = 102, None
    for i, row in enumerate(rows):
        if row["kind"] != kind:
            kind = row["kind"]
            svg.append(f'<text x="24" y="{y+32}" font-size="19" font-weight="700" '
                       f'fill="#89e3cc">{escape(kind.title())}</text>')
            y += 48
        code = escape(row["code"])
        bg = "#203b51" if i % 2 == 0 else "#193247"
        svg.extend([f'<g data-gcve="{code}"><title>{escape(row["value"])}</title>',
                    f'<rect x="12" y="{y}" width="1136" height="42" rx="4" fill="{bg}"/>'])
        cells = [row["code"], row["product"], row["affected"] + " → " + row["fixed"],
                 row["impact"].title(), row["severity"].title(),
                 " · ".join(case["code"].split("-")[-1] for case in row["cases"])]
        for x, value in zip(columns, cells):
            color = "#ffab94" if value in ("High", "Critical") else "#eef6fa"
            svg.append(f'<text x="{x}" y="{y+27}" font-size="17" fill="{color}">{escape(value)}</text>')
        svg.append('</g>')
        y += 44
    svg.append('</svg>')
    chart = "\n".join(svg) + "\n"
    payload = json.dumps(rows, ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    html = (HERE / "vulnerabilities-template.html").read_text(encoding="utf-8")
    return {"vulnerabilities.svg": chart,
            "vulnerabilities.html": html.replace("<!-- REGISTER -->", chart).replace("<!-- DATA -->", payload)}


def media_views(data):
    """Resolve the evidence trails once for the print and interactive editions."""
    nodes = data["nodes"]
    refs = defaultdict(dict)
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] == MEDIA and role != "targets":
            refs[src][role] = dst

    def record(uid):
        return dict(nodes[uid], uuid=uid)

    rows = []
    for uid, node in nodes.items():
        if node["group"] != MEDIA or node["kind"] != "media-review":
            continue
        outlet = refs[uid]["affects"]
        company = refs[outlet]["operated-by"]
        campaign = refs[uid].get("part-of")
        rows.append(dict(record(uid), outlet=record(outlet), company=record(company),
                         community=record(refs[outlet]["mentions"]), country=record(refs[company]["operates-from"]),
                         partner=record(refs[company]["business-relations"]), carrier=record(refs[company]["uses-telecom-provider"]),
                         incident=record(refs[uid]["documents"]), report=record(refs[uid]["references"]),
                         campaign=record(campaign) if campaign else None))
    rows.sort(key=lambda r: (r["first-seen"], r["code"]))
    height = 152 + len(rows) * 44
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#f3f8fa">',
        '<title>Nacre · Media review register</title>',
        '<desc>Newsroom leads, the incident and report checked by each desk, and final findings. '
        'Matching MD numbers identify coordinated disinformation.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        '<text x="24" y="41" font-size="28" font-weight="bold">Nacre  /  Media review register</text>',
        '<text x="24" y="74" font-size="17" fill="#9adfdb">2025   ·   Incident numbers omit INC-2025-'
        '   ·   Matching MD codes identify a confirmed campaign</text>',
    ]
    columns = [24, 112, 203, 403, 683, 794, 906, 1114]
    headings = ["CASE", "SEEN", "OUTLET", "LEAD", "INCIDENT", "REPORT", "FINDING", "CAMPAIGN"]
    for x, name in zip(columns, headings):
        svg.append(f'<text x="{x}" y="116" fill="#a2bccf" font-size="15" font-weight="bold">{name}</text>')
    colors = {"disinformation": "#ffbb90", "editorial pressure": "#ffe29d", "verified": "#89e3cc",
              "unresolved": "#cad7e1", "error": "#a7ceff"}
    for index, row in enumerate(rows):
        y = 130 + index * 44
        finding = row["finding"]
        values = [row["code"], row["first-seen"][5:], row["outlet"]["value"].split(" · ", 1)[1],
                  row["value"].split(" · ", 1)[1], row["incident"]["code"][-4:], row["report"]["code"],
                  finding.capitalize(), row["campaign"]["code"] if row["campaign"] else "—"]
        fill = "#1c3547" if index % 2 == 0 else "#152c3e"
        svg.append(f'<g data-review="{escape(row["code"])}"><title>{escape(row["evidence"])}</title>'
                   f'<rect x="14" y="{y}" width="1212" height="42" fill="{fill}"/>')
        for x, value in zip(columns, values):
            color = colors[finding] if x >= columns[-2] else "#f3f8fa"
            svg.append(f'<text x="{x}" y="{y+28}" font-size="17" fill="{color}">{escape(value)}</text>')
        svg.append('</g>')
    chart = "\n".join(svg + ["</svg>"]) + "\n"
    payload = json.dumps(rows, ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    html = (HERE / "media-template.html").read_text(encoding="utf-8")
    return {"media.svg": chart, "media.html": html.replace("<!-- DATA -->", payload)}


def social_views(data):
    """Build the directory, account comparisons and printable facilitator chart."""
    nodes = data["nodes"]
    refs = defaultdict(dict)
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] == SOCIAL:
            refs[src][role] = dst

    def item(uid):
        node = nodes[uid]
        return dict(uuid=uid, name=node["value"].split(" · ")[0 if node["group"] == ACTORS else -1],
                    code=node.get("code", ""))

    directory, rows = [], []
    for uid, node in nodes.items():
        if node["group"] != SOCIAL or node["kind"] not in {"registered-account", "reviewed-account"}:
            continue
        links = refs[uid]
        row = dict(node, uuid=uid, platform=item(links["hosted-by"]))
        if node["kind"] == "registered-account":
            owner = links["operated-by"]
            if "represents" in links:
                row.update(company=item(owner), identity=item(links["represents"]))
            else:
                row.update(company=item(refs[owner]["business-relations"]), identity=item(owner),
                           community=item(refs[owner]["mentions"]), specialty=nodes[owner]["specialty"],
                           topic=nodes[owner]["topic"])
            directory.append(row)
        else:
            row.update(original=links["related-to"], review=item(links["references"]))
            for role, key in [("part-of", "campaign"), ("attributed-to", "actor")]:
                if role in links:
                    row[key] = item(links[role])
            rows.append(row)
    directory.sort(key=lambda r: r["code"])
    rows.sort(key=lambda r: (r["first-seen"], r["code"]))
    originals = {r["uuid"]: r for r in directory}
    height = 152 + len(rows) * 44
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eff8fb">',
        '<title>Nacre · Social account comparisons</title>',
        '<desc>Each reviewed account is paired with its directory reference. Campaign and actor '
        'columns show separate findings. A dash means no assignment.</desc>',
        '<rect width="100%" height="100%" fill="#102334"/>',
        '<text x="24" y="42" font-size="28" font-weight="bold">Nacre  /  Social account comparisons</text>',
        '<text x="24" y="76" font-size="17" fill="#99ded7">2025   ·   Compare the two platform records'
        '   ·   A dash means no campaign or actor assignment</text>',
    ]
    columns = [24, 111, 247, 444, 534, 687, 845, 945, 1095]
    headings = ["CASE", "PLATFORM", "DISPLAY NAME", "FILE", "DIRECTORY", "IDENTITY", "REVIEW", "CAMPAIGN", "ACTOR"]
    for x, name in zip(columns, headings):
        svg.append(f'<text x="{x}" y="116" fill="#acc6d8" font-size="15" font-weight="bold">{name}</text>')
    colors = {"fake": "#ffb68f", "verified": "#88e1c4", "unresolved": "#ffe39b"}
    for i, row in enumerate(rows):
        ref = originals[row["original"]]
        values = [row["code"], row["platform"]["name"], ref["identity"]["name"], ref["code"],
                  ref["platform"]["name"], row["authenticity"].capitalize(), row["review"]["code"],
                  row.get("campaign", {}).get("code", "—"), row.get("actor", {}).get("name", "—").split()[0]]
        y = 130 + i * 44
        fill = "#203a4c" if i % 2 == 0 else "#152c3e"
        accent = colors[row["authenticity"]]
        svg.append(f'<g data-case="{escape(row["code"])}"><title>{escape(row["evidence"])}</title>'
                   f'<rect x="14" y="{y}" width="1212" height="42" fill="{fill}"/>'
                   f'<circle cx="671" cy="{y+21}" r="5" fill="{accent}"/>')
        for x, value in zip(columns, values):
            color = accent if x == columns[5] else "#eff8fb"
            svg.append(f'<text x="{x}" y="{y+28}" font-size="17" fill="{color}">{escape(value)}</text>')
        svg.append('</g>')
    payload = json.dumps(dict(directory=directory, rows=rows), ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    html = (HERE / "social-template.html").read_text(encoding="utf-8")
    return {"social.svg": "\n".join(svg + ["</svg>"]) + "\n", "social.html": html.replace("<!-- DATA -->", payload)}


def post_chart(story, platforms):
    """Lay out platforms in lanes and route citations between publication columns."""
    rows = story["posts"]
    width = 186 + 140 * len(rows)
    height = 220 + 100 * len(platforms)
    lanes = {p["uuid"]: 180 + i * 100 for i, p in enumerate(platforms)}
    points = {p["code"]: (230 + i * 140, lanes[p["platform"]["uuid"]]) for i, p in enumerate(rows)}
    palette = {"claim": "#ffb386", "share": "#81d8fe", "question": "#ffe294",
               "correction": "#82e6bf", "context": "#d2bbff"}
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'font-family="DejaVu Sans, sans-serif" fill="#eff8fb">',
        f'<title>Nacre · {escape(story["title"])} · Post trail</title>',
        '<desc>Read from left to right in publication order. Arrows run from an earlier post '
        'to a share or response. The four horizontal lanes represent platforms.</desc>',
        '<defs><marker id="tip" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto">'
        '<path d="M0 0 L6 3 L0 6Z" fill="#9dbacd"/></marker></defs>',
        f'<rect width="{width}" height="{height}" rx="10" fill="#102334"/>',
        f'<text x="22" y="41" font-size="26" font-weight="bold">{escape(story["code"])}  /  {escape(story["title"])}</text>',
        '<text x="22" y="76" font-size="16" fill="#b3d5e7">2025 UTC   ·   Publication order, spaced equally'
        '   ·   Solid arrows show shares, dashed arrows show citations</text>',
    ]
    for p in platforms:
        y = lanes[p["uuid"]]
        svg.append(f'<rect x="14" y="{y-47}" width="{width-28}" height="94" rx="6" fill="#193449"/>'
                   f'<text x="30" y="{y+5}" font-size="18" font-weight="600">{escape(p["name"])}</text>')
    tracks = defaultdict(list)
    for row in rows:
        code = escape(row["code"])
        x, y = points[row["code"]]
        style = '' if row["form"] == "share" else ' stroke-dasharray="6 4"'
        for i, source in enumerate(row["sources"]):
            a, b = points[source]
            end = y + 18 * (i - (len(row["sources"]) - 1) / 2)
            if x - a > 140:
                # Allocate separate tracks so overlapping citations stay distinguishable.
                gutter = b + (50 if y >= b else -50)
                track = next((k for k, last in enumerate(tracks[gutter]) if last < a), len(tracks[gutter]))
                if track == len(tracks[gutter]):
                    tracks[gutter].append(x)
                tracks[gutter][track] = x
                bend = gutter - 14 + 10 * track
                corner = x - 68 - i * 8
                path = f'M{a+track*9} {b} V{bend} H{corner} V{end} H{x-55}'
            else:
                path = f'M{a+51} {b} C{a+84} {b} {x-84} {end} {x-55} {end}'
            svg.append(f'<path data-to="{code}" data-from="{escape(source)}" d="{path}" stroke="#9dbacd"'
                       f' stroke-width="2.1" fill="none" marker-end="url(#tip)"{style}/>')
    for i, row in enumerate(rows, 1):
        x, y = points[row["code"]]
        code = escape(row["code"])
        color = palette[row["form"]]
        svg.append(f'<g data-post="{code}" text-anchor="middle"><title>{code} · {escape(row["text"])}</title>'
                   f'<text x="{x}" y="116" font-size="16" fill="#c1d9e8">{row["published"][5:10]}  {row["published"][11:16]}</text>'
                   f'<rect x="{x-51}" y="{y-26}" width="102" height="52" rx="9" fill="{color}"/>'
                   f'<text x="{x}" y="{y-4}" font-size="16" font-weight="bold" fill="#102334">{i} · {escape(row["account"]["code"])}</text>'
                   f'<text x="{x}" y="{y+16}" font-size="15" fill="#102334">{row["form"].capitalize()}</text></g>')
    svg.append(f'<text x="24" y="{height-24}" font-size="16" fill="#b3d5e7">'
               'SR  Reviewed account   ·   SC  Creator   ·   SN  Newsroom   ·   Dates use month-day</text></svg>')
    return "\n".join(svg) + "\n"


def post_views(data):
    nodes = data["nodes"]
    refs = defaultdict(lambda: defaultdict(list))
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] == POSTS:
            refs[src][role].append(dst)

    def item(uid):
        node = nodes[uid]
        return dict(uuid=uid, code=node["code"], name=node["value"].split(" · ")[-1])

    stories = {}
    for uid in refs:
        node = nodes[uid]
        if node["kind"] == "social-narrative":
            review, = refs[uid]["references"]
            stories[uid] = dict(uuid=uid, title=item(uid)["name"], code=node["code"], review=item(review),
                                reviewed=nodes[review]["review-date"], finding=nodes[review]["finding"],
                                campaign=item(refs[uid]["part-of"][0]) if "part-of" in refs[uid] else None, posts=[])
    for uid, links in refs.items():
        node = nodes[uid]
        if node["kind"] != "social-post":
            continue
        account, = links["published-by"]
        platform, = links["hosted-by"]
        story, = links["mentions"]
        person = links.get("authored-by") or links.get("shared-by")
        record = nodes[account]
        sources = links.get("shares") or links.get("references", [])
        stories[story]["posts"].append(dict(
            uuid=uid, code=node["code"], text=node["summary"], form=node["form"], published=node["published"],
            account=item(account), platform=item(platform), operator=item(person[0]) if person else None,
            decision=record.get("decision-date"), status=record.get("authenticity", "registered"),
            sources=sorted(nodes[k]["code"] for k in sources)))
    platforms = sorted((item(k) for k, v in nodes.items() if v["group"] == SOCIAL and v["kind"] == "social-platform"),
                       key=lambda p: p["code"])
    ordered = sorted(stories.values(), key=lambda s: s["code"])
    for story in ordered:
        story["posts"].sort(key=lambda row: (row["published"], row["code"]))
        story["chart"] = post_chart(story, platforms)
    featured = next((s for s in ordered if s["code"] == "PN-04"), ordered[0])
    payload = json.dumps(ordered, ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    html = (HERE / "posts-template.html").read_text(encoding="utf-8")
    return {"posts.svg": featured["chart"], "posts.html": html.replace("<!-- DATA -->", payload)}


def criminal_group_chart(data):
    """One row per group. Only the partner and producer columns assert direct ties."""
    nodes = data["nodes"]
    groups = sorted((uid for uid, n in nodes.items() if n.get("kind") == "criminal-group"),
                    key=lambda uid: nodes[uid]["code"])
    reviews, refs = defaultdict(dict), defaultdict(dict)
    for src, role, dst in data["edges"]:
        if nodes[src]["group"] != CRIME:
            continue
        if role == "documents":
            reviews[dst][nodes[src]["kind"]] = src
        elif role == "references":
            if nodes[src]["kind"] == "criminal-intelligence-review":
                refs[src][nodes[dst]["group"]] = nodes[dst]["value"].split(" · ")[0]
        else:
            refs[src][role] = nodes[dst]["value"].split(" · ")[0]

    height = 190 + 92 * len(groups)
    ink, muted, teal = "#163548", "#455f70", "#14665f"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 {height}" '
           'font-family="DejaVu Sans, sans-serif" role="img" aria-labelledby="title desc">',
           '<title id="title">Nacre criminal groups and the records behind each link</title>',
           '<desc id="desc">Groups are paired by shared actor names. Compare the actor IDs, '
           'registry findings and intelligence sources before attributing an incident.</desc>',
           '<rect width="100%" height="100%" fill="#f7f5ee"/>']

    def label(x, y, text, size=17, weight=400, color=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}">{escape(text)}</text>')

    label(30, 43, "Nacre criminal groups", 31, 700)
    label(30, 74, "Read across each file. A shared actor name or malware family can appear in two separate investigations.", 18)
    for x, title in zip((34, 285, 565, 820, 1026),
                        ("GROUP", "PRODUCER / CASE", "ACTOR PARTNER", "REVIEW SOURCES", "INCIDENT / REPORT")):
        label(x, 118, title, 15, 700, muted)
    for i, group in enumerate(groups):
        y = 132 + i * 92
        color = ("#1c756e", "#8b5034", "#685193")[i // 2 % 3]
        svg.append(f'<rect x="22" y="{y}" width="1196" height="86" fill="white"/>')
        svg.append(f'<rect x="22" y="{y}" width="5" height="86" fill="{color}"/>')
        first, second = y + 34, y + 63
        row = refs[group]
        dossier = reviews[group]["criminal-intelligence-review"]
        sources = refs[dossier]
        code, name = nodes[group]["value"].split(" · ", 1)
        label(34, first, name, 18, 700)
        label(34, second, code + "  /  " + nodes[dossier]["code"], 16, 400, muted)
        registry = reviews[group].get("registry-review")
        if registry:
            case = row["involved-in"].split()[-1]
            finding = nodes[registry]["finding"]
            label(285, first, row["associated-with"], 18, 700)
            label(285, second, case + "  ·  " + finding, 16, 400, "#924622" if finding == "Impersonation" else teal)
        else:
            label(285, first, "No registry link", 17, 400, muted)
            if SOCIAL in sources:
                label(285, second, "Account  ·  " + sources[SOCIAL], 16, 400, muted)
        actor, alias = row["cooperates-with"].split(" ", 1)
        label(565, first, actor, 18, 700, color)
        label(565, second, alias)
        label(820, first, sources[CAMPAIGNS], 18, 700)
        label(820, second, sources[SOFTWARE])
        label(1026, first, sources[INCIDENTS], 17, 700)
        label(1026, second, sources[REPORTS])
    label(30, height - 23, "Registry findings concern the licence holder. Intelligence reviews cite incidents for comparison only.", 17, 400, muted)
    return "\n".join([*svg, "</svg>"]) + "\n"


def finance_views(data):
    """Build the directory and both exercise views from the audited UUID links."""
    nodes = data["nodes"]
    links = defaultdict(lambda: defaultdict(list))
    for src, role, dst in data["edges"]:
        links[src][role].append(dst)

    def ids(kind):
        return sorted((u for u, n in nodes.items() if n["group"] == FINANCE and n["kind"] == kind),
                      key=lambda u: nodes[u]["code"])

    def name(uid):
        return nodes[uid]["value"]

    def target(uid, role):
        dst, = links[uid][role]
        return dst

    def operator(uid):
        return dict(name=name(uid), supervisor=name(target(uid, "regulated-by")),
                    cert=name(target(uid, "coordinates-with")), tags=nodes[uid]["tags"])

    banks = []
    for uid in ids("bank"):
        banks.append(dict(operator(uid), country=nodes[uid]["country"],
                          processor=name(target(uid, "uses-payment-processor"))))
    notices = []
    for uid in ids("financial-service-notice"):
        assessment = target(uid, "based-on")
        case = target(assessment, "documents")
        processor, = set(links[uid]["references"]) - {case}
        notices.append(dict(operator(processor), notice=name(uid), date=nodes[uid]["date"],
                            state=nodes[uid]["state"], summary=nodes[uid]["summary"], incident=name(case),
                            assessment=nodes[assessment]["code"], status=nodes[assessment]["status"],
                            provider=name(target(case, "affects"))))
    reviews = []
    for uid in ids("aml-review"):
        node = nodes[uid]
        group, = [dst for role in ("identifies", "suspected-link", "mentions") for dst in links[uid][role]]
        reviews.append(dict(name=name(uid), date=node["date"], finding=node["finding"], group=name(group),
                            summary=node["summary"], bank=name(target(uid, "authored-by")),
                            recipient=name(target(uid, "reports-to")), registry=list(map(name, links[uid]["references"]))))
    team, = ids("sector-csirt")
    directory = dict(banks=banks, notices=notices, reviews=reviews, settlement=operator(ids("settlement-system")[0]),
                     team=name(team), forum=name(target(team, "operator-of")),
                     association=name(ids("banking-association")[0]),
                     partners=sorted(map(name, links[team]["coordinates-with"])))
    template = (HERE / "finance-template.html").read_text(encoding="utf-8")
    payload = json.dumps(directory, sort_keys=True, ensure_ascii=False).replace("<", r"\u003c")
    return {"finance.html": template.replace("<!-- DATA -->", payload),
            "finance.svg": finance_chart(directory)}


def finance_chart(directory):
    """Group client banks by processor, retaining each bank's national oversight."""
    ink, teal, grey = "#163448", "#14665f", "#475e70"
    height = 238 + 51 * len(directory["banks"])
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="{height}" viewBox="0 0 1360 {height}" '
           'font-family="DejaVu Sans, sans-serif" role="img" aria-labelledby="title desc">',
           '<title id="title">Banking and payment services on Nacre</title>',
           '<desc id="desc">Banks grouped by payment processor, with national regulators, CERTs and service notice decisions.</desc>',
           '<rect width="100%" height="100%" fill="#f7f5ee"/>']

    def label(x, y, value, size=17, weight=400, color=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}">{escape(value)}</text>')

    label(32, 48, "Nacre banking and payments", 33, 700)
    label(32, 83, "All processors use " + directory["settlement"]["name"] + ". Each bank reports to its own national authority.", 19)
    for x, title in zip((36, 358, 665, 881, 1123), ("BANK", "REGULATOR", "NATIONAL CERT", "PROCESSOR", "NOTICE")):
        label(x, 132, title, 15, 700, grey)
    top = 149
    for i, notice in enumerate(directory["notices"]):
        clients = [b for b in directory["banks"] if b["processor"] == notice["name"]]
        h = len(clients) * 51
        color = (teal, "#315d8b", "#71497e")[i % 3]
        svg.append(f'<rect x="22" y="{top}" width="1316" height="{h-6}" fill="white"/>')
        svg.append(f'<rect x="22" y="{top}" width="5" height="{h-6}" fill="{color}"/>')
        for j, bank in enumerate(clients):
            y = top + j * 51 + 30
            label(36, y, bank["name"], 17, 700)
            label(358, y, bank["supervisor"], 16)
            label(665, y, bank["cert"], 16)
        y = top + h // 2
        code, title = notice["name"].split(" · ")
        label(881, y - 10, code, 16, 700, color)
        label(881, y + 15, title, 18, 700, color)
        label(1123, y - 10, notice["notice"].split(" · ")[0], 16, 700)
        label(1123, y + 15, notice["state"].capitalize(), 17, 700, teal if notice["state"] == "member bulletin" else "#984221")
        top += h
    label(32, top + 32, directory["team"] + " operates " + directory["forum"], 19, 700)
    label(32, top + 62, "The ISAC circulates approved service notices. Money laundering reviews stay with the bank and its regulator.", 17, 400, grey)
    return "\n".join([*svg, "</svg>"]) + "\n"


def crypto_views(data):
    """Compare cases by custodian, preserving wallet identity and separate findings."""
    nodes = data["nodes"]

    def name(uid):
        return nodes[uid]["value"]

    def wallet(uid):
        asset = nodes[nodes[uid]["asset"]]
        return dict(name=name(uid), code=nodes[uid]["code"], currency=asset["value"], symbol=asset["symbol"])

    rows = []
    exchanges = [n for n in nodes.values() if n["group"] == CRYPTO and n["kind"] == "cryptocurrency-exchange"]
    for exchange in sorted(exchanges, key=lambda n: n["code"]):
        demand, review = nodes[exchange["demand"]], nodes[exchange["review"]]
        payment = nodes.get(demand["payment"])
        receipt = None
        if payment:
            receipt = dict(name=payment["value"], date=payment["date"], amount=payment["amount"],
                           sender=name(payment["sender"]))
        rows.append(dict(exchange=exchange["value"], country=exchange["country"], bank=name(exchange["bank"]),
                         authority=name(exchange["authority"]), listings=sorted(map(name, exchange["listings"])),
                         demand=demand["value"], date=demand["date"], requested=demand["amount"],
                         destination=wallet(demand["wallet"]), actor=name(demand["actor"]).split(" · ")[0],
                         attribution=demand["verdict"], state=demand["state"], evidence=demand["summary"],
                         receipt=receipt, review=review["value"], reviewed=review["date"], finding=review["finding"],
                         bankFile=name(review["review"]), group=name(review["subject"]), notes=review["summary"],
                         reviewedWallet=wallet(review["wallet"]), same=demand["wallet"] == review["wallet"]))
    template = (HERE / "crypto-template.html").read_text(encoding="utf-8")
    payload = json.dumps(rows, sort_keys=True, ensure_ascii=False).replace("<", r"\u003c")
    return {"crypto.html": template.replace("<!-- DATA -->", payload), "crypto.svg": crypto_chart(rows)}


def crypto_chart(rows):
    """Print the two wallet IDs side by side so the join is visible without colour."""
    height = 190 + 104 * len(rows)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="{height}" viewBox="0 0 1360 {height}" '
           'font-family="DejaVu Sans, sans-serif" role="img" aria-labelledby="title desc">',
           '<title id="title">Nacre wallet comparisons</title>',
           '<desc id="desc">Ransomware demands and independent bank reviews grouped by exchange. '
           'Compare the two wallet identifiers and read attribution and laundering findings separately.</desc>',
           '<rect width="100%" height="100%" fill="#f3f6f7"/>']

    def label(x, y, value, size=17, weight=400, color="#163448"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}">{escape(value)}</text>')

    label(30, 47, "Nacre  /  One exchange, two files", 33, 700)
    label(30, 81, "Read each row across. A shared wallet alone cannot establish the source of funds or the author of a demand.", 20)
    for x, title in zip((30, 295, 569, 840, 1085),
                        ("RANSOMWARE DEMAND", "ACTOR FINDING", "WALLET COMPARISON", "BANK REVIEW", "GROUP FINDING")):
        label(x, 125, title, 16, 700, "#51677a")
    top = 140
    for r in rows:
        svg.append(f'<rect x="18" y="{top}" width="1324" height="96" fill="white"/>')
        color = "#10695f" if r["same"] else "#475e70"
        svg.append(f'<rect x="548" y="{top}" width="270" height="96" fill="{color}"/>')
        label(30, top + 36, r["demand"], 17, 700)
        label(30, top + 69, f'{r["state"].capitalize()} · {r["requested"]} {r["destination"]["symbol"]} asked')
        label(295, top + 36, r["actor"], 17, 700)
        label(295, top + 69, r["attribution"].capitalize())
        label(569, top + 36, r["exchange"].split(" · ")[1], 17, 700, "white")
        pair = r["destination"]["code"] + (" = " if r["same"] else " ≠ ") + r["reviewedWallet"]["code"]
        label(569, top + 69, pair, 19, 700, "white")
        label(840, top + 36, r["bank"].split(" · ")[1], 17, 700)
        label(840, top + 69, r["review"].split(" · ")[0] + " · " + r["bankFile"].split(" · ")[0])
        label(1085, top + 36, r["group"], 16, 700)
        label(1085, top + 69, r["finding"].capitalize())
        top += 104
    label(30, top + 25, "Only paid demands have settlement records. Amounts use fictional currencies and cannot be added across symbols.", 18)
    return "\n".join([*svg, "</svg>"]) + "\n"


def enforcement_views(data):
    """Present dated police and FIU records separately, including countries with no case."""
    nodes = data["nodes"]

    def name(uid):
        return nodes[uid]["value"]

    def document(item):
        return {key: item[key] for key in ("code", "value", "date", "summary")}

    offices, cases = [], []
    for node in sorted((n for n in nodes.values() if n["group"] == ENFORCEMENT), key=lambda n: n["code"]):
        if node["kind"] == "financial-intelligence-unit":
            police = nodes[node["peer"]]
            offices.append(dict(country=node["country"], unit=node["value"], police=police["value"],
                                cert=name(police["liaison"]), regulator=name(node["liaison"]),
                                bank=name(node["bank"]), exchanges=sorted(map(name, node["exchanges"]))))
        elif node["kind"] == "fiu-assessment":
            ex = nodes[node["exchange"]]
            demand, review = nodes[ex["demand"]], nodes[ex["review"]]
            bank_report, exchange_report = node["reports"]
            cases.append(dict(country=ex["country"], bankReport=document(nodes[bank_report]),
                              exchangeReport=document(nodes[exchange_report]), exchange=ex["value"],
                              bankWallet=nodes[review["wallet"]]["code"], destination=nodes[demand["wallet"]]["code"],
                              assessment=document(node), decision=node["decision"],
                              finding=review["finding"], subject=name(review["subject"]),
                              inquiry=document(nodes[node["inquiry"]]), demand=demand["value"], payment=demand["state"],
                              actor=name(demand["actor"]).split(" · ")[0], attribution=demand["verdict"],
                              brief=document(nodes[node["brief"]]) if node["brief"] else None))
    template = (HERE / "enforcement-template.html").read_text(encoding="utf-8")
    payload = json.dumps(dict(offices=offices, cases=cases), sort_keys=True, ensure_ascii=False).replace("<", r"\u003c")
    return {"enforcement.html": template.replace("<!-- DATA -->", payload),
            "enforcement.svg": enforcement_chart(offices, cases)}


def enforcement_chart(offices, cases):
    """Show which assessments resulted in a separate brief to the assigned police agency."""
    height = 206 + 103 * len(cases)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="{height}" viewBox="0 0 1400 {height}" '
           'font-family="DejaVu Sans, sans-serif" role="img" aria-labelledby="title desc">',
           '<title id="title">Nacre financial intelligence and police inquiries</title>',
           '<desc id="desc">Read from the reporting bank and exchange to the FIU decision. Only named '
           'briefs reach the police. Each police inquiry has a separate actor finding.</desc>',
           '<rect width="100%" height="100%" fill="#f3f6f7"/>']

    def label(x, y, value, size=17, weight=400, color="#163448"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}">{escape(value)}</text>')

    label(30, 48, "Nacre  /  Financial intelligence and police inquiries", 33, 700)
    label(30, 84, "Banks and exchanges report to their FIU. Police investigate each demand independently.", 21)
    for x, title in zip((30, 290, 573, 817, 1095),
                        ("REPORTING ENTITIES", "FIU GROUP FINDING", "FIU DECISION", "POLICE INQUIRY", "ACTOR FINDING")):
        label(x, 132, title, 16, 700, "#51677a")
    directory = {office["country"]: office for office in offices}
    top = 149
    for case in cases:
        office = directory[case["country"]]
        brief = case["brief"]
        color = {"disseminate": "#10695f", "retain": "#865617", "close": "#475e70"}[case["decision"]]
        svg.append(f'<rect x="18" y="{top}" width="1364" height="95" fill="white"/>')
        svg.append(f'<rect x="554" y="{top}" width="236" height="95" fill="{color}"/>')
        label(30, top + 36, office["bank"].split(" · ")[1], 17, 700)
        label(30, top + 68, case["exchange"].split(" · ")[1])
        label(290, top + 36, case["subject"], 16, 700)
        label(290, top + 68, office["unit"].split()[0] + " · " + case["finding"])
        label(573, top + 36, case["decision"].capitalize(), 19, 700, "white")
        route = brief["code"] + " → " + office["police"].split()[0] if brief else "No brief"
        label(573, top + 68, route, 17, 400, "white")
        label(817, top + 36, case["inquiry"]["code"] + " · " + case["country"], 16, 700)
        label(817, top + 68, case["demand"])
        label(1095, top + 36, case["actor"], 17, 700)
        label(1095, top + 68, case["attribution"].capitalize())
        top += 103
    label(30, top + 31, "A brief conveys a limited finding about a group. It does not establish who made a demand or where a payment went.", 18)
    return "\n".join([*svg, "</svg>"]) + "\n"


def judicial_views(data):
    """Render the register from audited links, preserving each dated event."""
    nodes = data["nodes"]

    def name(uid):
        return nodes[uid]["value"]

    def event(item):
        return {key: item[key] for key in ("code", "kind", "value", "date", "summary")}

    offices, cases = [], []
    for node in sorted((n for n in nodes.values() if n["group"] == JUDICIAL), key=lambda n: n["code"]):
        if node["kind"] == "public-prosecutor":
            offices.append(dict(prosecutor=node["value"], country=node["country"], court=name(node["court"]),
                                police=name(node["police"]), unit=name(node["unit"])))
        elif node["kind"] == "judicial-proceeding":
            office = nodes[node["prosecutor"]]
            applications = {}
            for measure, uid in sorted(node["applications"].items()):
                request = nodes[uid]
                action = request["action"]
                wallet = nodes[request["target"]].get("wallet")
                applications[measure] = dict(request=event(request), target=name(request["target"]),
                                             wallet=name(wallet) if wallet else None,
                                             exchange=name(nodes[wallet]["host"]) if wallet else None,
                                             ruling=event(nodes[request["decision"]]),
                                             action=event(nodes[action]) if action else None)
            cases.append(dict(filing=event(node), hearing=event(nodes[node["hearing"]]), country=office["country"],
                              inquiry=name(node["inquiry"]), actor=name(node["actor"]).split(" · ")[0],
                              attribution=node["attribution"], brief=name(node["brief"]) if node["brief"] else None,
                              group=name(node["subject"]) if node["subject"] else None, applications=applications))
    template = (HERE / "judicial-template.html").read_text(encoding="utf-8")
    payload = json.dumps(dict(offices=offices, cases=cases), sort_keys=True, ensure_ascii=False).replace("<", r"\u003c")
    return {"judicial.html": template.replace("<!-- DATA -->", payload),
            "judicial.svg": judicial_chart(offices, cases)}


def judicial_chart(offices, cases):
    """Show applications, judicial decisions and police actions on separate dated tracks."""
    height = 206 + 112 * len(cases)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1420" height="{height}" viewBox="0 0 1420 {height}" '
           'font-family="DejaVu Sans, sans-serif" role="img" aria-labelledby="title desc">',
           '<title id="title">Nacre judicial proceedings</title>',
           '<desc id="desc">Read each row from prosecutor and court to hearing, arrest warrant and seizure order. '
           'Only a dated police return establishes an arrest or a seizure.</desc>',
           '<rect width="100%" height="100%" fill="#f3f6f7"/>']

    def label(x, y, value, size=17, weight=400, color="#163448"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}">{escape(value)}</text>')

    def track(x, y, application):
        if not application:
            label(x, y + 56, "No application", 18, 400, "#51677a")
            return
        ruling, action = application["ruling"], application["action"]
        refused = ruling["kind"] == "judicial-refusal"
        color = "#89491c" if refused else "#315d8b" if not action else "#10695f"
        svg.append(f'<rect x="{x}" y="{y+12}" width="5" height="80" fill="{color}"/>')
        label(x + 16, y + 30, application["target"].split(" · ")[1], 17, 700)
        status = "Refused" if refused else "Issued"
        label(x + 16, y + 56, f'{ruling["code"]} · {status} {ruling["date"]}')
        if action:
            verb = "Arrested" if action["kind"] == "arrest" else "Seized"
            result = f'{action["code"]} · {verb} {action["date"]}'
        else:
            result = "No authority to act" if refused else "No execution recorded"
        label(x + 16, y + 82, result, 17, 700, color)

    label(30, 48, "Nacre  /  Judicial proceedings", 34, 700)
    label(30, 85, "A court issues an order. A separate police record establishes whether the arrest or seizure took place.", 20)
    for x, title in zip((30, 303, 560, 780, 1095),
                        ("PROCEEDING", "PROSECUTOR / COURT", "HEARING", "ARREST WARRANT", "ASSET SEIZURE")):
        label(x, 132, title, 16, 700, "#51677a")
    directory = {item["country"]: item for item in offices}
    top = 149
    for case in cases:
        office = directory[case["country"]]
        svg.append(f'<rect x="18" y="{top}" width="1384" height="104" fill="white"/>')
        label(30, top + 44, case["filing"]["value"], 17, 700)
        label(30, top + 72, case["country"])
        label(303, top + 44, office["prosecutor"], 17, 700)
        label(303, top + 72, office["court"].split(" · ")[1], 16)
        label(560, top + 44, case["hearing"]["code"], 17, 700)
        label(560, top + 72, case["hearing"]["date"])
        track(780, top, case["applications"].get("arrest"))
        track(1095, top, case["applications"].get("seizure"))
        top += 112
    label(30, top + 31, "All individuals are fictional. Arrest leaves guilt undecided. Provisional seizure leaves ownership undecided.", 18)
    return "\n".join([*svg, "</svg>"]) + "\n"


def pivotick_index(data):
    """Point the browser at the same collections that Quarto publishes, including the full base."""
    world = read(HERE / "world.json")
    if world["type"] != BASE:
        raise ValueError("world.json must contain the exercise world")
    base = {}
    links = set()
    for entry in world["values"]:
        uid = identifier(entry, "uuid", BASE)
        if uid in base or data["nodes"].get(uid, {}).get("group", BASE) != BASE:
            raise ValueError(f"{uid}: duplicate world UUID")
        base[uid] = required(entry, "value", uid)
        for link in entry.get("related", []):
            edge = uid, required(link, "type", uid), identifier(link, "dest-uuid", uid)
            if edge in links or edge[0] == edge[2]:
                raise ValueError(f"{uid}: duplicate or self-referencing world link")
            links.add(edge)
    for uid, node in data["nodes"].items():
        if node["group"] == BASE and base.get(uid) != node["value"]:
            raise ValueError(f"{uid}: world.json does not match the audited base")
    if any(dst not in base for _, _, dst in links):
        raise ValueError("Unresolved world relationship")

    sources = {}
    for group, info in sorted(data["groups"].items()):
        path = ROOT if info["scope"] == "root" else ROOT / "extensions" / group.removeprefix(PREFIX)
        file = path / "clusters" / (group + ".json")
        if not file.is_file():
            raise ValueError(f"Missing browser collection {file}")
        sources[group] = {"name": label(group), "url": "../" + file.relative_to(ROOT).as_posix()}
    sources[BASE] = {"name": "Base world", "url": "world.json"}
    sources[ATTACK] = {"name": "MITRE ATT&CK", "url": "attack.json"}
    return {
        "collections": sources,
        "records": len(base) + sum(n["group"] != BASE for n in data["nodes"].values()),
        "relationships": len(links) + len(data["edges"]),
    }


def render(data):
    svg = overview(data)
    extensions, pairs = cross_links(data)
    charts = {group: focus_chart(data, group, pairs) for group in sorted(extensions)}
    views = "".join(f'<template data-group="{escape(group)}">{chart}</template>\n'
                    for group, chart in charts.items())
    template = (HERE / "template.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    html = template.replace("<!-- GRAPH -->", svg).replace("<!-- VIEWS -->", views).replace("<!-- DATA -->", payload)
    base = {"type": BASE, "values": [
        {"uuid": uid, "value": v["value"]} for uid, v in sorted(data["nodes"].items()) if v["group"] == BASE
    ]}
    files = {"overview.svg": svg, "explorer.html": html, "base.json": json.dumps(base, indent=2) + "\n"}
    if PREFIX + "microelectronics" in charts:
        files["microelectronics.svg"] = charts[PREFIX + "microelectronics"]
    if ACTORS in charts:
        techniques = [{"uuid": uid, "value": v["value"], "meta": {"external_id": v["external_id"]}}
                      for uid, v in data["nodes"].items() if v["group"] == ATTACK]
        techniques.sort(key=lambda t: t["meta"]["external_id"])
        files["attack.json"] = json.dumps({"type": ATTACK, "values": techniques}, indent=2) + "\n"
        files.update(actor_views(data, techniques))
    if CAMPAIGNS in charts:
        files.update(campaign_views(data))
    if INCIDENTS in charts:
        files.update(incident_views(data))
    if REPORTS in charts:
        files.update(report_views(data))
    if ASSESSMENTS in charts:
        files.update(assessment_views(data))
    if RESPONSE in charts:
        files.update(sharing_views(data))
    if VULNERABILITIES in charts:
        files.update(vulnerability_views(data))
    if MEDIA in charts:
        files.update(media_views(data))
    if SOCIAL in charts:
        files.update(social_views(data))
    if JUDICIAL in charts:
        files.update(judicial_views(data))
    if ENFORCEMENT in charts:
        files.update(enforcement_views(data))
    if CRYPTO in charts:
        files.update(crypto_views(data))
    if FINANCE in charts:
        files.update(finance_views(data))
    if CRIME in charts:
        files["criminal-groups.svg"] = criminal_group_chart(data)
    if POSTS in charts:
        files.update(post_views(data))
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-cluster", type=Path, default=HERE / "base.json",
                        help="Upstream exercise-world.json (defaults to the cached UUID and name subset)")
    parser.add_argument("--attack-cluster", type=Path, default=HERE / "attack.json",
                        help="Upstream mitre-attack-pattern.json (defaults to the cached subset)")
    parser.add_argument("--output-dir", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true", help="Fail if generated files differ, without writing")
    parser.add_argument("--json", type=Path, help="Also write the full local relationship graph as JSON")
    args = parser.parse_args()
    try:
        data, notes = audit(ROOT, args.base_cluster, args.attack_cluster)
        for note in notes:
            print("Review:", note)
        extensions, pairs = cross_links(data)
        print(f"{len(extensions)} extensions, {len(pairs)} directed pairs, "
              f"{sum(sum(v.values()) for v in pairs.values())} cross-extension relationships")
        outputs = {args.output_dir / name: body for name, body in render(data).items()}
        outputs[args.output_dir / "pivotick-index.json"] = json.dumps(pivotick_index(data), indent=2) + "\n"
        if args.json:
            if args.json.resolve() in {path.resolve() for path in [*outputs, args.base_cluster, args.attack_cluster]}:
                raise ValueError("Choose a separate path for --json")
            outputs[args.json] = json.dumps(data, indent=2, sort_keys=True) + "\n"
        for path, body in outputs.items():
            if args.check:
                if not path.exists() or path.read_bytes() != body.encode():
                    raise ValueError(f"{path} missing or stale, regenerate without --check")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(body.encode())
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
