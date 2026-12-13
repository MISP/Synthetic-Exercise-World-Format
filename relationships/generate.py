#!/usr/bin/env python3
"""Audit Synthetic Exercise World relationships and render a static and searchable graph."""

import argparse
import json
from collections import Counter, defaultdict
from html import escape
from pathlib import Path
from uuid import UUID

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = "exercise-world"
PREFIX = BASE + "-"

# These roles have a specific inverse in the local model. Generic roles such
# as "supplies" and "part-of" have different meanings in different collections.
INVERSES = {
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
# These roles are reciprocal in the microelectronics catalogue only.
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


def audit(root, base_path):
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
    for obj in base["values"]:
        uid = register(obj, str(base_path))
        records[uid] = {"group": BASE, "value": required(obj, "value", uid)}

    for group, top, galaxy, cluster in collections(root):
        if group in groups:
            raise ValueError(f"duplicate collection {group}")
        register(galaxy, group + " galaxy")
        register(cluster, group + " collection")
        values = cluster["values"]
        if not isinstance(values, list) or not values:
            raise ValueError(f"{group}: expected a nonempty values array")
        groups[group] = {"scope": "root" if top else "extension", "records": len(values)}
        for index, obj in enumerate(values):
            where = f"{group} values[{index}]"
            uid = register(obj, where)
            value = required(obj, "value", where)
            records[uid] = {"group": group, "value": value}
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

    if not any(group["scope"] == "extension" for group in groups.values()):
        raise ValueError("No extension collections found")

    errors, notes = [], []
    for src, role, dst in sorted(edges):
        group = records[src]["group"]
        context = f"{group} / {records[src]['value']} ({src})"
        if dst not in records:
            errors.append(f"{context}: unresolved {role} → {dst}")
            continue
        if group != records[dst]["group"]:
            continue
        inverse = INVERSES.get(role)
        if group == "exercise-world-microelectronics":
            inverse = PRODUCT_INVERSES.get(role, inverse)
        if inverse and (dst, inverse, src) not in edges:
            errors.append(f"{context}: {role} → {dst} missing reverse {inverse}")
        if role == "coordinates-with" and (dst, role, src) not in edges:
            notes.append(f"{context}: one-way {role} → {records[dst]['value']}")
    if errors:
        raise ValueError("\n".join(errors))

    # Keep every local record, but only the referenced portion of the upstream world.
    targets = {dst for _, _, dst in edges}
    nodes = {k: v for k, v in records.items() if v["group"] != BASE or k in targets}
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
    return {"datacenters": "Data centers", "civil-humanitarian": "Civil & humanitarian"}.get(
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
    for x, title in [(32, "SOURCE"), (280, "LINKS"), (728, "DESTINATION"), (947, "TOTAL")]:
        text(x, 109, title, 13, 700, "#51677a")
    for a, center in centers.items():
        midpoints = [pos for (src, _), pos in ports.items() if src == a]
        first, last = min(midpoints), max(midpoints)
        svg.append(f'<rect x="21" y="{first-15}" width="300" height="{last-first+30}" rx="7" fill="#eaf0f5"/>')
        text(32, center, label(a), 16, 600)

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
        text(728, end, label(b), 16, 600)
        text(995, end, sum(counts[a, b] for a in incoming), 18, 700, color, "end")
    svg.append(f'<path d="M32 {y-5} H1008" stroke="#cad6de"/>')
    for n, a in enumerate(isolated):
        text(32, y+17+n*24, label(a) + "  ·  No direct links to other extensions", 15)
    text(32, height-16, "Source: Synthetic Exercise World  ·  CC BY 4.0  ·  Each link follows related[].dest-uuid.", 13, 400, "#51677a")
    return "\n".join([*svg, "</svg>", ""])


def render(data):
    svg = overview(data)
    template = (HERE / "template.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    html = template.replace("<!-- GRAPH -->", svg).replace("<!-- DATA -->", payload)
    base = {"type": BASE, "values": [
        {"uuid": uid, "value": v["value"]} for uid, v in sorted(data["nodes"].items()) if v["group"] == BASE
    ]}
    return {"overview.svg": svg, "explorer.html": html, "base.json": json.dumps(base, indent=2) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-cluster", type=Path, default=HERE / "base.json",
                        help="Upstream exercise-world.json (defaults to the cached UUID and name subset)")
    parser.add_argument("--output-dir", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true", help="Fail if generated files differ, without writing")
    parser.add_argument("--json", type=Path, help="Also write the full local relationship graph as JSON")
    args = parser.parse_args()
    try:
        data, notes = audit(ROOT, args.base_cluster)
        for note in notes:
            print("Review:", note)
        extensions, pairs = cross_links(data)
        print(f"{len(extensions)} extensions, {len(pairs)} directed pairs, "
              f"{sum(sum(v.values()) for v in pairs.values())} cross-extension relationships")
        outputs = {args.output_dir / name: body for name, body in render(data).items()}
        if args.json:
            if args.json.resolve() in {path.resolve() for path in [*outputs, args.base_cluster]}:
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
