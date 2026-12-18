#!/usr/bin/env python3
"""Refresh the geographic parts of the editable extension SVGs from the atlas."""

import argparse
import json
import xml.etree.ElementTree as ET
from itertools import combinations
from math import dist, floor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
ET.register_namespace("inkscape", "http://www.inkscape.org/namespaces/inkscape")

# Each panel crops the same political map. Offsets and uniform scale in SVG units.
PANELS = {
    "compact": (-142, 151, .635),
    "main": (-209, 165, .875),
    "flags": (-248, 169, .87),
    "seismic": (-163, 165, .78),
    "ground": (-20, 727, .263),
    "geo": (49, 1060, .254),
    "meo": (539, 1060, .254),
    "leo": (1029, 1060, .254),
    "footprints": (-32, 232, .49),
    "visibility": (696, 232, .49),
}


def number(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def svg(parent, tag, **attrs):
    return ET.SubElement(parent, f"{{{SVG}}}{tag}", attrs)


class Atlas:
    def __init__(self, data):
        reference = data["coordinate_reference"]
        self.version = reference["id"]
        self.grid = reference["map_grid"]
        self.features = {f["id"]: f for f in data["features"]}

    def project(self, panel, point):
        """Interpolate between the printed ticks, including the compressed southern latitudes."""
        lon, lat = point
        step = self.grid["interval_degrees"]

        def pixel(degrees, axis):
            ticks = self.grid[axis]
            i = min(floor(degrees / step), len(ticks) - 2)
            return ticks[i] + (degrees / step - i) * (ticks[i + 1] - ticks[i])

        x, y, scale = PANELS[panel]
        return x + scale * pixel(180 + lon, "longitude_x"), y + scale * pixel(90 - lat, "latitude_y")

    def line(self, panel, points):
        # The projection changes slope at each tick. Split long segments there.
        step = self.grid["interval_degrees"]
        yield self.project(panel, points[0])
        for a, b in zip(points, points[1:]):
            cuts = set()
            for u, v in zip(a, b):
                lo, hi = sorted((u, v))
                tick = (floor(lo / step) + 1) * step
                while tick < hi:
                    cuts.add((tick - u) / (v - u))
                    tick += step
            for t in sorted(cuts):
                yield self.project(panel, [u + t * (v - u) for u, v in zip(a, b)])
            yield self.project(panel, b)

    def geometry(self, panel, feature_id):
        geom = self.features[feature_id]["geometry"]
        coords = geom["coordinates"]
        if geom["type"] == "Point":
            return [[self.project(panel, coords)]]
        if geom["type"] == "LineString":
            return [list(self.line(panel, coords))]
        if geom["type"] not in ("Polygon", "MultiPolygon"):
            raise ValueError(f"Unsupported map geometry for {feature_id}: {geom['type']}")
        polygons = [coords] if geom["type"] == "Polygon" else coords
        return [list(self.line(panel, ring)) for poly in polygons for ring in poly]

    def point(self, panel, feature_id):
        geom = self.features[feature_id]["geometry"]
        if geom["type"] != "Point":
            raise ValueError(f"Expected a point for {feature_id}")
        return self.project(panel, geom["coordinates"])

    def grid_lines(self, node, panel):
        del node[:]
        labelled = node.get("data-grid") == "labelled"
        for axis, limit in enumerate((180, 90)):
            for degree in range(-limit, limit + 1, self.grid["interval_degrees"]):
                ends = [(degree, 90), (degree, -90)] if axis == 0 else [(-180, degree), (180, degree)]
                (x, y), (x2, y2) = [self.project(panel, p) for p in ends]
                if labelled:
                    if abs(degree) > (90 if axis == 0 else 60):
                        continue
                    if axis == 1:
                        x, x2 = (91, 957) if panel == "seismic" else (89, 792)
                    sign = ("WE" if axis == 0 else "SN")[degree > 0] if degree else ""
                    svg(node, "text", x=number(x if not axis else x - 5), y=number(y - 6 if not axis else y + 4),
                        **{"text-anchor": "middle" if not axis else "end"}).text = f"{abs(degree)}°{sign}"
                svg(node, "path", d=path_data([(x, y), (x2, y2)]))

    def overlap(self, node, panel):
        """Shade points inside at least 1, 4 and 5 Waymark polygons using nested SVG clips."""
        del node[:]
        defs = svg(node, "defs")
        clips = []
        for feature in self.features.values():
            props = feature["properties"]
            if props["layer"] != "satellite-navigation" or props["kind"] != "coverage-footprint":
                continue
            key = "clip-" + feature["id"]
            clips.append(key)
            clip = svg(defs, "clipPath", id=key)
            svg(clip, "path", d=" ".join(path_data(line) for line in self.geometry(panel, feature["id"])))
        for count, color in [(1, "#4f628a"), (4, "#307d89"), (5, "#55a094")]:
            for subset in combinations(clips, count):
                group = node
                for key in subset:
                    group = svg(group, "g", **{"clip-path": f"url(#{key})"})
                svg(group, "rect", x="789", y="230", width="689", height="428", fill=color)

    def draw(self, node, panel=None):
        panel = node.get("data-panel", panel)
        if "data-grid" in node.attrib:
            self.grid_lines(node, panel)
            return
        if "data-overlap" in node.attrib:
            self.overlap(node, panel)
            return
        if "data-feature" in node.attrib:
            feature = node.get("data-feature")
            if "data-to" in node.attrib:
                lines = [[self.point(panel, feature), self.point(panel, node.get("data-to"))]]
            else:
                lines = self.geometry(panel, feature)
            if node.tag == f"{{{SVG}}}path":
                node.set("d", " ".join(path_data(line) for line in lines))
            else:
                x, y = along(lines[0], float(node.get("data-at", "0")))
                dx, dy = map(float, node.get("data-offset", "0 0").split())
                node.set("transform", f"translate({number(x + dx)} {number(y + dy)})")
        for child in node:
            self.draw(child, panel)


def path_data(points):
    closed = points[0] == points[-1]
    vertices = points[:-1] if closed else points
    return "M " + " L ".join(f"{number(x)},{number(y)}" for x, y in vertices) + (" Z" if closed else "")


def along(points, fraction):
    """Anchor a route badge by distance along the projected line."""
    if not 0 <= fraction <= 1:
        raise ValueError(f"Invalid data-at fraction {fraction}")
    remaining = fraction * sum(dist(a, b) for a, b in zip(points, points[1:]))
    for a, b in zip(points, points[1:]):
        length = dist(a, b)
        if length and remaining <= length:
            return tuple(u + (v - u) * remaining / length for u, v in zip(a, b))
        remaining -= length
    return points[-1]


def render(atlas, root):
    root.set("data-coordinate-reference", atlas.version)
    atlas.draw(root)
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode") + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on stale maps without changing files")
    args = parser.parse_args()
    atlas = Atlas(json.loads((ROOT / "geography/nacre.geojson").read_text(encoding="utf-8")))
    maps = sorted((ROOT / "extensions").glob("*/*-map.svg"))
    stale = []
    for path in maps:
        original = path.read_text(encoding="utf-8")
        root = ET.fromstring(original)
        if root.find(".//*[@data-feature]") is None:
            raise ValueError(f"No atlas bindings in {path}")
        updated = render(atlas, root)
        if original != updated:
            stale.append(path.name)
            if not args.check:
                path.write_text(updated, encoding="utf-8")
    if args.check and stale:
        raise SystemExit("Run python3 geography/render_maps.py to update " + ", ".join(stale))
    print(f"{len(maps)} extension maps on {atlas.version}")


if __name__ == "__main__":
    main()
