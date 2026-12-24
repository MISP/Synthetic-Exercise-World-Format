#!/usr/bin/env python3
"""Check the Nacre GeoJSON, Galaxy metadata, and standalone atlas data."""

import argparse
import json
import math
import re
from pathlib import Path
from uuid import UUID


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA_START = '<script id="atlas-data" type="application/json">\n'
DATA_END = "\n</script>"
NON_GEOGRAPHIC = {
    "dns-operator", "dns-trust-anchor", "dns-zone", "dns-root-server", "dns-root-instance",
    "dns-resolver", "dns-local-copy", "dns-authority", "dns-service-name", "dns-exercise",
    "public-service-review",
    "cooperation-review", "intelligence-release-review",
    "banking-association", "financial-service-notice", "aml-review",
    "criminal-group", "registry-review", "criminal-intelligence-review",
    "social-post", "social-narrative",
    "social-platform", "influencer", "registered-account", "reviewed-account",
    "media-outlet", "media-review", "disinformation-campaign",
    "almanac-edition", "aircraft-type", "facility-company", "fictional-ethnicity", "fictional-religion",
    "rare-material-product", "chemical-product", "chemical-tanker", "drug-product", "illicit-drug-producer",
    "microelectronics-product", "military-aircraft-type", "navigation-coverage-snapshot", "navigation-interference-exercise",
    "threat-actor-profile", "threat-actor-campaign", "cyber-incident",
    "malware-family", "exercise-tool", "surveillance-vendor",
    "cti-provider", "intelligence-report", "attribution-assessment",
    "software-vulnerability", "hardware-vulnerability",
    "cross-border-cert", "sector-csirt", "sharing-community",
    "satellite-link", "satellite-navigation-service", "satellite-service",
}
COUNTRY_REFERENCES = {
    "dns-registry": "operates-in",
    "government-ministry": "operates-in", "municipal-office": "operates-in",
    "civil-registry": "operates-in", "public-service-portal": "operates-in",
    "civilian-intelligence-service": "operates-in", "military-intelligence-service": "operates-in",
    "bank": "operates-from",
    "payment-processor": "operates-from",
    "settlement-system": "operates-from",
    "financial-regulator": "operates-in",
    "country-flag": "represents",
    "media-company": "operates-from",
    "national-cert": "operates-in",
    "nuclear-arsenal-declaration": "profiles-country",
    "petroleum-country-profile": "profiles-country",
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def targets(record, role):
    return [item["dest-uuid"] for item in record.get("related", []) if item["type"] == role]


def valid_position(position):
    assert len(position) == 2, position
    longitude, latitude = position
    assert math.isfinite(longitude) and math.isfinite(latitude), position
    assert -180 <= longitude <= 180 and -90 <= latitude <= 90, position


def inside_ring(point, ring):
    x, y = point
    crossings = sum(
        (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
        for a, b in zip(ring, ring[1:])
    )
    return crossings % 2 == 1


def inside_polygon(point, polygon):
    return inside_ring(point, polygon[0]) and not any(inside_ring(point, hole) for hole in polygon[1:])


def polygons(geometry):
    return [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]


def contains(geometry, point):
    return any(inside_polygon(point, polygon) for polygon in polygons(geometry))


def segments_intersect(a, b, c, d):
    def turn(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    overlap = all(
        max(min(a[i], b[i]), min(c[i], d[i])) <= min(max(a[i], b[i]), max(c[i], d[i]))
        for i in (0, 1)
    )
    return overlap and turn(a, b, c) * turn(a, b, d) <= 0 and turn(c, d, a) * turn(c, d, b) <= 0


def production_targets(record, role, records):
    # Food, chemical and electronics layers track their own production inputs.
    # The rare materials layer records component purchases separately.
    return [key for key in targets(record, role)
            if records[key]["meta"]["entity-type"][0] not in {"rare-material-facility", "rare-material-product"}]


def check_agriculture(feature, countries, features, records):
    ident = feature["id"]
    props = feature["properties"]
    record = records[ident]
    meta = record["meta"]
    country = props["country"]
    assert props["name"] == record["value"] and country == meta["country"], props
    assert targets(record, "located-in") == [countries[country]["id"]], props
    for field, key in (("facility-id", "map_id"), ("facility-type", "facility_type"),
                       ("commodity", "commodity"), ("product", "product")):
        assert meta[field] == [props[key]], props
    suppliers = [props["supplier_id"]] if "supplier_id" in props else []
    assert production_targets(record, "supplied-by", records) == suppliers, props
    for supplier in suppliers:
        assert ident in targets(records[supplier], "supplies"), props
        assert features[supplier]["properties"]["commodity"] == props["commodity"], props
    recipients = targets(record, "supplies")
    assert set(recipients) == set(props.get("recipient_ids", [])), props
    for recipient in recipients:
        layer = features[recipient]["properties"]["layer"]
        assert layer in {"agriculture", "civil-humanitarian"}, props
        if layer == "agriculture":
            assert production_targets(records[recipient], "supplied-by", records) == [ident], props
    for role in ("draws-power-from", "receives-water-from", "stages-supplies-via"):
        for site in targets(record, role):
            assert features[site]["properties"]["country"] == country, props
    for route in targets(record, "uses-transport-route"):
        origin, = targets(record, "stages-supplies-via")
        destination, = [site for site in recipients if features[site]["properties"]["layer"] == "agriculture"]
        terminal, = targets(records[destination], "stages-supplies-via")
        transport = features[route]["properties"]
        assert "freight" in transport["services"], props
        assert {origin, terminal} == set(transport["endpoint_ids"]), props


def check_chemical_industry(feature, countries, features, records):
    ident = feature["id"]
    props = feature["properties"]
    record = records[ident]
    meta = record["meta"]
    assert props["name"] == record["value"], props
    if props["kind"] == "chemical-facility":
        country = props["country"]
        assert country == meta["country"] and targets(record, "located-in") == [countries[country]["id"]], props
        assert meta["facility-id"] == [props["map_id"]] and meta["facility-type"] == [props["facility_type"]], props
        assert production_targets(record, "supplied-by", records) == props["supplier_ids"], props
        for role, field in (("supplies", "recipient_ids"), ("sends-via", "outbound_ids"),
                            ("receives-via", "inbound_ids")):
            assert targets(record, role) == props[field], props
        products = [records[key] for key in targets(record, "manufactures")]
        assert [p["value"] for p in products] == meta["product"] == props["products"], props
        assert all(targets(p, "manufactured-by") == [ident] for p in products), props
        for role in ("draws-power-from", "receives-water-from"):
            for utility in targets(record, role):
                assert features[utility]["properties"]["country"] == country, props
        return

    start, end = props["endpoint_ids"]
    assert props["direction"] == "one-way", props
    assert targets(record, "originates-at") == [start] and targets(record, "delivers-to") == [end], props
    assert ident in targets(records[start], "sends-via") and ident in targets(records[end], "receives-via"), props
    assert start in targets(records[end], "supplied-by"), props
    for field in ("route_id", "commodity", "transport_mode"):
        assert meta[field.replace("_", "-")] == [props[field]], props
    if features[start]["properties"]["layer"] == "oil-refining":
        assert props["commodity"] in records[start]["meta"]["produces"], props
    else:
        assert end in targets(records[start], "supplies"), props
        product, = production_targets(records[end], "uses", records)
        assert product in targets(records[start], "manufactures"), props
        assert records[product]["value"] == props["commodity"] and end in targets(records[product], "used-by"), props

    # A delivery follows a freight corridor in dispatch order, even when the
    # underlying bidirectional route is stored in the opposite direction.
    mode = props["transport_mode"]
    terminals = props.get("terminal_ids", [])
    assert targets(record, "uses-site") == terminals, props
    assert len(terminals) == (0 if mode == "pipeline" else 2), props
    for terminal, site in zip(terminals, (start, end)):
        assert mode in records[terminal]["meta"]["freight-modes"], props
        assert features[terminal]["properties"]["country"] == features[site]["properties"]["country"], props
    coords = feature["geometry"]["coordinates"]
    if terminals:
        assert [coords[1], coords[-2]] == [features[k]["geometry"]["coordinates"] for k in terminals], props
        assert meta["vehicle"] == [props["vehicle"]], props
    corridors = targets(record, "uses-transport-route")
    assert corridors == ([props["corridor_id"]] if "corridor_id" in props else []), props
    if corridors:
        assert mode != "pipeline", props
        route = features[corridors[0]]
        service = route["properties"]
        assert mode == service["transport_mode"] and "freight" in service["services"], props
        path = route["geometry"]["coordinates"]
        if terminals != service["endpoint_ids"]:
            assert service["direction"] == "bidirectional" and terminals == service["endpoint_ids"][::-1], props
            path = path[::-1]
        assert coords[1:-1] == path, props
    elif mode != "pipeline":
        tanker, = targets(record, "uses")
        assert mode == "sea" and records[tanker]["value"] == props["vessel"], props
        assert targets(records[tanker], "used-by") == [ident], props


def check_drug_register(feature, countries, features, records):
    ident = feature["id"]
    props = feature["properties"]
    record = records[ident]
    meta = record["meta"]
    country = props["country"]
    assert props["name"] == record["value"] and country == meta["country"], props
    assert targets(record, "located-in") == [countries[country]["id"]], props
    assert meta["product-family"] == [props["product_family"]], props
    if props["layer"] == "licit-drugs":
        assert meta["producer-id"] == [props["map_id"]], props
        assert meta["licence-status"] == ["Active"] and len(meta["licence-id"]) == 1, props
        status = "Licensed"
        assert props["placement"] == "registered-office", props
        assert targets(record, "supplies") == props["recipient_ids"], props
        if "case_id" in props:
            assert features[props["case_id"]]["properties"]["licensed_id"] == ident, props
        producer = ident
    else:
        assert props["placement"] == "case-registry", props
        status = "Illicit"
        assert meta["case-id"] == [props["map_id"]] and meta["finding"] == [props["finding"]], props
        licensed = props["licensed_id"]
        assert features[licensed]["properties"]["case_id"] == ident, props
        references = targets(record, "references")
        producer, = [key for key in references if records[key]["meta"]["entity-type"] == ["illicit-drug-producer"]]
        operation = records[producer]
        assert operation["value"] == props["producer"] and targets(operation, "involved-in") == [ident], props
        assert operation["meta"]["case-id"] == meta["case-id"], props
        assert operation["meta"]["legal-status"] == ["Unauthorized"], props

        # A copied producer identity must never imply operational control.
        assert props["finding"] in {"Shared operator", "Impersonation"}, props
        shared = props["finding"] == "Shared operator"
        assert targets(operation, "operated-by") == ([licensed] if shared else []), props
        assert targets(operation, "impersonates") == ([] if shared else [licensed]), props
        assert targets(records[licensed], "operator-of") == ([producer] if shared else []), props
        original, = targets(records[licensed], "manufactures")
        comparison, = targets(operation, "manufactures")
        assert set(references) == {producer, comparison, licensed, original}, props
        assert targets(records[original], "similar") == [comparison], props
        assert targets(records[comparison], "similar") == [original], props
        assert records[original]["meta"]["product-family"] == meta["product-family"], props

    product_id, = targets(records[producer], "manufactures")
    product = records[product_id]
    assert targets(product, "manufactured-by") == [producer], props
    assert product["value"] == props["product"], props
    assert product["meta"]["legal-status"] == [status], props
    assert records[producer]["meta"]["product-family"] == product["meta"]["product-family"] == meta["product-family"], props


def check_microelectronics(features, countries, records, base):
    sites = {key: f["properties"] for key, f in features.items()
             if f["properties"]["layer"] == "microelectronics"}
    makers = {}
    for key, props in sites.items():
        record = records[key]
        meta = record["meta"]
        country = props["country"]
        assert props["name"] == record["value"] and country == meta["country"], props
        assert targets(record, "located-in") == [countries[country]["id"]], props
        assert meta["facility-id"] == [props["map_id"]], props
        assert meta["facility-type"] == [props["facility_type"]], props
        operator, = targets(record, "operated-by")
        name = records[operator]["value"] if operator in records else base[operator]
        assert [name] == meta["operator"] == [props["operator"]], props
        outputs = targets(record, "manufactures") + targets(record, "developer-of")
        assert [records[p]["value"] for p in outputs] == meta["product"] == props["products"], props
        for product in outputs:
            assert product not in makers, product
            makers[product] = key
            assert records[product]["meta"]["entity-type"] == ["microelectronics-product"], product
        if "process-node-nm" in meta or "process_node_nm" in props:
            node = meta["process-node-nm"]
            assert node == [str(props["process_node_nm"])], props
            for product in outputs + production_targets(record, "uses", records):
                # Blank wafers are shared across process nodes.
                product_meta = records[product]["meta"]
                if product_meta["product-type"] != ["Silicon wafer"]:
                    assert product_meta["process-node-nm"] == node, props

    for key, props in sites.items():
        record = records[key]
        inputs = production_targets(record, "uses", records)
        suppliers = {makers[product] for product in inputs}
        assert suppliers == set(props["supplier_ids"]) == set(production_targets(record, "supplied-by", records)), props
        for supplier in suppliers:
            assert key in targets(records[supplier], "supplies"), props
        recipients = targets(record, "supplies")
        assert set(recipients) == set(props["recipient_ids"]), props
        for dest in recipients:
            if dest in sites:
                assert key in sites[dest]["supplier_ids"], props
            else:
                assert features[dest]["properties"]["layer"] in {"datacenters", "civil-humanitarian"}, props
        for product in targets(record, "manufactures"):
            assert set(targets(records[product], "contains")) <= set(inputs), props
        for role in ("draws-power-from", "receives-water-from", "stages-supplies-via", "uses-telecom-provider"):
            for dest in targets(record, role):
                assert records[dest]["meta"]["country"] == props["country"], props
        for route in targets(record, "uses-transport-route"):
            origin, = targets(record, "stages-supplies-via")
            transport = features[route]["properties"]
            assert "freight" in transport["services"], props
            assert any({origin, terminal} == set(transport["endpoint_ids"])
                       for dest in recipients for terminal in targets(records[dest], "stages-supplies-via")), props


def check_rare_materials(features, countries, records):
    sites = {key: f["properties"] for key, f in features.items()
             if f["properties"]["layer"] == "rare-materials"}
    services = (
        ("power_id", "draws-power-from", "distribution-area"),
        ("water_id", "receives-water-from", "water-distribution-district"),
        ("telecom_id", "uses-telecom-provider", "telecom-operator"),
        ("terminal_id", "stages-supplies-via", "transport-terminal"),
    )
    districts = {f["properties"]["country"] for f in features.values()
                 if f["properties"]["kind"] == "water-distribution-district"}
    for key, props in sites.items():
        record = records[key]
        meta = record["meta"]
        country = props["country"]
        assert props["name"] == record["value"] and country == meta["country"], props
        assert targets(record, "located-in") == [countries[country]["id"]], props
        assert meta["facility-id"] == [props["map_id"]], props
        assert meta["facility-type"] == [props["facility_type"]], props
        operator, = targets(record, "operated-by")
        assert [records[operator]["value"]] == meta["operator"] == [props["operator"]], props
        assert key in targets(records[operator], "operator-of"), props
        for field, role, kind in services:
            expected = [props[field]] if field in props else []
            assert targets(record, role) == expected, props
            if not expected:
                assert field == "water_id" and country not in districts, props
                continue
            service = features[props[field]]["properties"]
            assert service["kind"] == kind and service["country"] == country, props

        # A delivery has two views, the site contract and the product's users.
        product, = targets(record, "manufactures")
        output = records[product]
        assert output["meta"]["entity-type"] == ["rare-material-product"], props
        assert output["meta"]["material"] == meta["material"] == [props["material"]], props
        assert targets(output, "manufactured-by") == [key], props
        assert [output["value"]] == meta["product"] == props["products"], props
        recipients = set(props["recipient_ids"])
        assert recipients and recipients == set(targets(record, "supplies")) == set(targets(output, "used-by")), props
        assert set(props["supplier_ids"]) == set(targets(record, "supplied-by")), props
        inputs = [p for src in props["supplier_ids"] for p in targets(records[src], "manufactures")]
        assert set(inputs) == set(targets(record, "uses")), props
        for src in props["supplier_ids"]:
            assert key in sites[src]["recipient_ids"] and sites[src]["material"] == props["material"], props
        for dest in recipients:
            if dest in sites:
                assert key in sites[dest]["supplier_ids"], props
            else:
                assert features[dest]["geometry"]["type"] == "Point", props

        # Only the inter-country leg between two materials sites has a booked route.
        transfers = [sites[d] for d in recipients if d in sites and sites[d]["country"] != country]
        assert ("corridor_id" in props) == bool(transfers), props
        assert targets(record, "uses-transport-route") == ([props["corridor_id"]] if transfers else []), props
        for buyer in transfers:
            route = features[props["corridor_id"]]["properties"]
            assert route["layer"] == "transport" and "freight" in route["services"], props
            assert set(route["endpoint_ids"]) == {props["terminal_id"], buyer["terminal_id"]}, props


def check_seismic(feature, countries, features, records):
    props = feature["properties"]
    record = records[feature["id"]]
    meta = record["meta"]
    coordinates = feature["geometry"]["coordinates"]
    setting = props["setting"]
    assert setting in {"onshore", "offshore"} and meta["setting"] == [setting], props
    assert meta["map-id"] == [props["map_id"]], record
    offshore = setting == "offshore"
    country = props["near_country"] if offshore else props["country"]
    region = countries[country]
    country_relation = "near-country" if offshore else "located-in"
    assert meta["near-country" if offshore else "country"] == ([country] if offshore else country), record
    assert targets(record, country_relation) == [region["id"]], record
    assert all(link["dest-uuid"] in records or link["dest-uuid"] == region["id"]
               for link in record["related"]), record

    is_trace = props["kind"] == "fault-trace"
    assert feature["geometry"]["type"] == ("LineString" if is_trace else "Point"), props
    land = [item["geometry"] for item in countries.values()] if offshore else [region["geometry"]]
    vertices = coordinates if is_trace else [coordinates]
    for point in vertices:
        assert any(contains(shape, point) for shape in land) != offshore, props

    if is_trace:
        assert meta["fault-motion"] == [props["fault_motion"]], record
        # A segment can cross a coast even when both of its vertices are at sea.
        for shape in land:
            for polygon in polygons(shape):
                for ring in polygon:
                    assert not any(segments_intersect(a, b, c, d)
                                   for a, b in zip(coordinates, coordinates[1:])
                                   for c, d in zip(ring, ring[1:])), props
    if props["kind"] == "volcano":
        assert props["summit_elevation_m"] == int(meta["summit-elevation-m"][0]), record
    if props["kind"] == "exercise-earthquake":
        source_id, = targets(record, "models-source-on")
        source = features[source_id]
        assert source["properties"]["kind"] == "fault-trace", props
        assert coordinates in source["geometry"]["coordinates"], props
        assert float(meta["magnitude-mw"][0]) == props["magnitude_mw"], record


def validate_geometry(geometry):
    kind = geometry["type"]
    coordinates = geometry["coordinates"]
    if kind == "Point":
        valid_position(coordinates)
    elif kind in {"LineString", "MultiPoint"}:
        assert len(coordinates) >= 2, geometry
        for point in coordinates:
            valid_position(point)
        if kind == "LineString":
            assert all(a != b for a, b in zip(coordinates, coordinates[1:])), geometry
    else:
        assert kind in {"Polygon", "MultiPolygon"}, kind
        for polygon in polygons(geometry):
            assert polygon, geometry
            for index, ring in enumerate(polygon):
                assert len(ring) >= 4 and ring[0] == ring[-1], geometry
                for point in ring:
                    valid_position(point)
                area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:]))
                assert (area > 0 if index == 0 else area < 0), geometry


def country_codes(countries, records):
    """Check Nacre's user-assigned codes and join flag metadata by country UUID."""
    fields = ("alpha2", "alpha3", "numeric")
    by_id = {}
    seen = {key: set() for key in fields}
    for name, feature in countries.items():
        props = feature["properties"]
        uid = feature["id"]
        assert props["country"] == name, props
        assert props["alpha2"] == "X" + name[0].upper(), props
        assert props["alpha3"] == "X" + name[:2].upper(), props
        assert re.fullmatch(r"X[A-Z]{2}", props["alpha3"]), props
        assert re.fullmatch(r"9[0-9]{2}", props["numeric"]), props
        row = {"name": name, "uuid": uid}
        for key in fields:
            value = props[key]
            assert value not in seen[key], f"{name}: duplicate {key} code {value}"
            seen[key].add(value)
            row[key] = value
        by_id[uid] = row

    flags = set()
    for entry in records.values():
        meta = entry["meta"]
        if meta["entity-type"] != ["country-flag"]:
            continue
        uid, = targets(entry, "represents")
        assert uid in by_id and uid not in flags, entry
        flags.add(uid)
        for key in fields:
            assert meta["country-" + key] == [by_id[uid][key]], entry
    assert flags == by_id.keys(), "Expected one flag for each country"
    return sorted(by_id.values(), key=lambda row: row["numeric"])


def check_atlas(data, codes, write_atlas):
    lookup = HERE / "country-codes.json"
    atlas = HERE / "atlas.html"
    source = atlas.read_text(encoding="utf-8")
    before, marker, rest = source.partition(DATA_START)
    embedded, end, after = rest.partition(DATA_END)
    assert marker and end, "Atlas data block is missing"
    if write_atlas:
        lookup.write_text(json.dumps(codes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        packed = (HERE / "nacre.geojson").read_text(encoding="utf-8").strip().replace("<", r"\u003c")
        atlas.write_text(before + marker + packed + end + after, encoding="utf-8")
    else:
        assert load(lookup) == codes, "Run geography/validate.py --write-atlas"
        assert json.loads(embedded) == data, "Run geography/validate.py --write-atlas"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-cluster", type=Path, help="Optional pinned upstream exercise-world.json for country UUID checks")
    parser.add_argument("--write-atlas", action="store_true", help="Refresh the standalone atlas and country code lookup after validation")
    args = parser.parse_args()

    data = load(HERE / "nacre.geojson")
    reference = data["coordinate_reference"]
    assert data["type"] == "FeatureCollection"
    assert reference["body"] == "Nacre" and reference["axis_order"] == ["longitude", "latitude"]
    assert reference["elevation_units"] == "metres above Nacre mean sea level"
    features = {}
    countries = {}
    for feature in data["features"]:
        ident = feature["id"]
        assert feature["type"] == "Feature" and str(UUID(ident)) == ident
        assert ident not in features, ident
        validate_geometry(feature["geometry"])
        features[ident] = feature
        props = feature["properties"]
        assert props["layer"] in data["layers"], props
        if props["kind"] == "country":
            assert props["name"] not in countries and props["layer"] == "world", props
            countries[props["name"]] = feature

    if args.base_cluster:
        upstream = {entry["value"]: entry for entry in load(args.base_cluster)["values"]
                    if entry["meta"]["entity-type"] == ["country"]}
        assert countries.keys() == upstream.keys()
        for name, feature in countries.items():
            assert feature["id"] == upstream[name]["uuid"]
            assert feature["properties"]["capital"] == upstream[name]["meta"]["capital"][0]

    records = {}
    cluster_paths = sorted([*(ROOT / "clusters").glob("*.json"), *(ROOT / "extensions").glob("*/clusters/*.json")])
    for path in cluster_paths:
        cluster = load(path)
        definition = load(path.parent.with_name("galaxies") / path.name)
        assert definition["type"] == cluster["type"] and definition["version"] == cluster["version"], path
        for entry in cluster["values"]:
            assert entry["uuid"] not in records, entry
            records[entry["uuid"]] = entry
            meta = entry["meta"]
            entity, = meta["entity-type"]
            if entity in NON_GEOGRAPHIC:
                assert "geographic-feature-id" not in meta, entry
                continue
            feature_id, = meta["geographic-feature-id"]
            assert meta["coordinate-reference"] == [reference["id"]], entry
            if entity in COUNTRY_REFERENCES:
                assert targets(entry, COUNTRY_REFERENCES[entity]) == [feature_id]
                assert features[feature_id]["properties"]["kind"] == "country"
            else:
                assert feature_id == entry["uuid"], entry
                assert features[feature_id]["properties"]["layer"] == cluster["type"].removeprefix("exercise-world-"), entry
            geometry = features[feature_id]["geometry"]
            if geometry["type"] == "Point":
                assert geometry["coordinates"] == [float(meta["longitude"][0]), float(meta["latitude"][0])], entry
                depth = features[feature_id]["properties"].get("depth_km")
                if depth is not None:
                    assert float(meta["depth-km"][0]) == depth, entry
            else:
                assert "longitude" not in meta and "latitude" not in meta, entry

    # A declaration and its flag must both refer to the named country's polygon.
    for entry in records.values():
        meta = entry["meta"]
        if meta["entity-type"] == ["nuclear-arsenal-declaration"]:
            flag_id, = targets(entry, "illustrated-by")
            flag = records[flag_id]["meta"]
            assert flag["entity-type"] == ["country-flag"], entry
            assert meta["geographic-feature-id"] == flag["geographic-feature-id"] == [
                countries[meta["country"]]["id"]
            ], entry

    base = load(args.base_cluster or ROOT / "relationships" / "base.json")
    check_rare_materials(features, countries, records)
    check_microelectronics(features, countries, records, {r["uuid"]: r["value"] for r in base["values"]})

    capitals = {}
    for ident, feature in features.items():
        geometry = feature["geometry"]
        props = feature["properties"]
        coordinates = geometry["coordinates"]
        country = props.get("country")
        if geometry["type"] == "Point" and country:
            if props.get("setting") in {"offshore", "shoreline-intake"}:
                assert not any(contains(item["geometry"], coordinates) for item in countries.values()), props
            else:
                assert contains(countries[country]["geometry"], coordinates), props
        if props["kind"] == "capital":
            assert country not in capitals, props
            assert type(props.get("elevation_m")) is int, props
            assert props["name"] == countries[country]["properties"]["capital"], props
            assert props["country_id"] == countries[country]["id"], props
            capitals[country] = feature
        if props.get("host_id"):
            assert coordinates == features[props["host_id"]]["geometry"]["coordinates"], props
        if props["layer"] in {"licit-drugs", "illicit-drugs"}:
            check_drug_register(feature, countries, features, records)
        if props["layer"] == "chemical-industry":
            check_chemical_industry(feature, countries, features, records)
        if props["layer"] == "agriculture":
            check_agriculture(feature, countries, features, records)
        if props["layer"] == "arms-manufacturers":
            record = records[ident]
            meta = record["meta"]
            assert props["name"] == record["value"] and country == meta["country"], props
            assert targets(record, "located-in") == [countries[country]["id"]], props
            assert meta["facility-id"] == [props["map_id"]], props
            assert meta["facility-type"] == [props["facility_type"]], props
            for role, field in (("owned-by", "owner"), ("operated-by", "operator")):
                company, = targets(record, role)
                assert records[company]["meta"]["company-type"] == ["arms-manufacturer"], props
                assert records[company]["value"] == props[field], props
            hosts = [props["host_id"]] if "host_id" in props else []
            assert targets(record, "hosted-at") == hosts, props
        if props["kind"] == "force-liaison":
            record = records[ident]
            meta = record["meta"]
            host = features[props["host_id"]]["properties"]
            assert host["country"] == country == meta["country"], props
            assert props["country_id"] == countries[country]["id"], props
            assert targets(record, "located-in") == [props["country_id"]], record
            assert meta["entity-type"] == ["force-organization"], record
            assert meta["force-type"] == [props["layer"]], record
            assert meta["service-model"] == [props["service_model"]], record
            assert meta["liaison-site"] == [host["name"]], record
            host_targets = [] if host["kind"] == "capital" else [props["host_id"]]
            assert targets(record, "has-liaison-at") == host_targets, record
            assert all(link["dest-uuid"] in records or link["dest-uuid"] == props["country_id"]
                       for link in record["related"]), record
        if props["layer"] == "seismic":
            check_seismic(feature, countries, features, records)
        if geometry["type"] == "LineString" and props["kind"] != "fault-trace":
            start, end = props["endpoint_ids"]
            assert props["direction"] in {"one-way", "bidirectional"}, props
            assert coordinates[0] == features[start]["geometry"]["coordinates"], props
            assert coordinates[-1] == features[end]["geometry"]["coordinates"], props
        if geometry["type"] == "MultiPoint":
            assert coordinates == [features[key]["geometry"]["coordinates"] for key in props["access_ids"]], props
        if props["kind"] == "coverage-footprint":
            record = records[ident]
            relation = "visible-at" if props["layer"] == "satellite-navigation" else "covers-site"
            for site_id in targets(record, relation):
                assert contains(geometry, features[site_id]["geometry"]["coordinates"]), (props, site_id)
        if props["layer"] != "world" and ident not in records:
            assert props["layer"] == "veyra" and props["placement"] == "cutaway-surface-projection", props
    assert capitals.keys() == countries.keys()
    check_atlas(data, country_codes(countries, records), args.write_atlas)
    print(f"Validated {len(features)} geographic features across {len(data['layers'])} layers.")


if __name__ == "__main__":
    main()
