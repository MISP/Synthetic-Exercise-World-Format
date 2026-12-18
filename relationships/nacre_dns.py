"""Validate the Nacre DNS delegation tree and render the tabletop material."""

import json
from collections import defaultdict
from html import escape
from ipaddress import ip_address, ip_network


def check(entries, records, edges, metadata):
    links = defaultdict(lambda: defaultdict(set))
    for src, role, dst in edges:
        links[src][role].add(dst)

    by_code = {}
    for entry in entries:
        uid = entry["uuid"]
        meta = metadata[uid]
        code, = meta["dns-id"]
        if code in by_code or not entry["value"].startswith(code + " · "):
            raise ValueError(f"{code}: duplicate or inconsistent DNS identifier")
        by_code[code] = uid
        records[uid].update(code=code, kind=meta["entity-type"][0], summary=entry["description"], dns=meta)

    checked = set()

    def node(code, kind, **fields):
        uid = by_code.get(code)
        if not uid or records[uid]["kind"] != "dns-" + kind:
            raise ValueError(f"{code}: expected DNS {kind}")
        checked.add(code)
        for key, value in fields.items():
            if metadata[uid].get(key.replace("_", "-")) != [value]:
                raise ValueError(f"{code}: invalid {key}")
        return uid

    def expect(uid, role, *targets):
        if links[uid][role] != set(targets):
            raise ValueError(f"{records[uid]['value']}: inconsistent {role}")

    def target(uid, role, kind, country=None):
        destinations = links[uid][role]
        if len(destinations) == 1:
            dst, = destinations
            if (metadata[dst].get("entity-type") == [kind]
                    and (country is None or metadata[dst].get("country") == country)):
                return dst
        raise ValueError(f"{records[uid]['value']}: expected {role} → {kind}")

    council = node("DO-00", "operator")
    anchor = node("DT-01", "trust-anchor")
    root = node("DZ-00", "zone", zone=".", dnssec="signed")
    directory = node("DZ-11", "zone", zone="test.", dnssec="signed")
    expect(anchor, "managed-by", council)
    expect(anchor, "authenticates", root)
    expect(root, "managed-by", council)
    expect(root, "delegates-to", directory)
    expect(directory, "managed-by", council)
    connectivity = target(council, "liaises-with", "sector-csirt")
    if metadata[connectivity].get("response-id") != ["SC-02"]:
        raise ValueError("Expected the connectivity CSIRT")
    finance, = [uid for uid, meta in metadata.items() if meta.get("response-id") == ["SC-07"]
                and meta.get("entity-type") == ["sector-csirt"]]

    roots = set()
    addresses = set()
    for i in range(1, 5):
        operator = node(f"DO-{i:02}", "operator")
        server = node(f"RS-{i:02}", "root-server")
        roots.add(server)
        expect(server, "operated-by", operator)
        expect(operator, "operator-of", server)
        expect(operator, "liaises-with", connectivity)
        expect(server, "serves", root)
        if not metadata[server]["hostname"][0].endswith(".root.test."):
            raise ValueError("Expected a private root hostname")
        for key, block in (("ipv4", "192.0.2.0/24"), ("ipv6", "2001:db8::/32")):
            address = ip_address(metadata[server][key][0])
            if address in addresses or address not in ip_network(block):
                raise ValueError(f"Expected a unique documentation address for {key}")
            addresses.add(address)

        instances = [node(f"RI-{j:02}", "root-instance") for j in (2 * i - 1, 2 * i)]
        expect(server, "has-instance", *instances)
        hosts = set()
        for uid in instances:
            expect(uid, "instance-of", server)
            dc = target(uid, "hosted-at", "data-center")
            hosts.add(dc)
            circuit = target(uid, "connected-via", "facility-fiber-circuit")
            feed = target(uid, "powered-via", "facility-power-feed")
            if (circuit not in links[dc]["connected-via"] or feed not in links[dc]["powered-via"]
                    or metadata[circuit]["access-policy"] != ["shared-transit"]
                    or metadata[feed]["feed-role"] != ["normal"]):
                raise ValueError(f"{records[uid]['code']}: invalid site dependencies")
            expect(uid, "uses-telecom-provider", *links[circuit]["provided-by"])
            expect(uid, "draws-power-from", *links[feed]["draws-from"])
            records[uid]["site"] = {key: metadata[source][key][0] for source, key in (
                (dc, "facility-id"), (dc, "longitude"), (dc, "latitude"), (circuit, "circuit-id"),
                (circuit, "facility-entry"), (feed, "feed-id"))}
        if len(hosts) != 2:
            raise ValueError("Root instances must use separate facilities")
    expect(root, "served-by", *roots)

    def authorities(zone, suffix, name, first, second):
        servers = []
        for letter, operator in zip("AB", (first, second)):
            uid = node(f"NS-{suffix}-{letter}", "authority", hostname=f"ns-{letter.lower()}.{name}")
            expect(uid, "serves", zone)
            expect(uid, "operated-by", operator)
            servers.append(uid)
        expect(zone, "served-by", *servers)
        return servers

    parents = authorities(directory, "11", "test.", council, council)
    if len({target(uid, "hosted-at", "data-center") for uid in parents}) != 2:
        raise ValueError("Directory authorities need separate facilities")
    children = set()
    countries = set()
    for i in range(1, 11):
        n = f"{i:02}"
        registry = node("NR-" + n, "registry")
        country = metadata[registry]["country"]
        countries.add(country)
        country_id, = links[registry]["operates-in"]
        if records[country_id]["group"] != "exercise-world" or records[country_id]["value"] != country:
            raise ValueError(f"NR-{n}: incorrect country")
        cert = target(registry, "liaises-with", "national-cert", country)
        name = country.split()[0].lower() + ".test."
        zone = node("DZ-" + n, "zone", zone=name, dnssec="signed")
        children.add(zone)
        expect(registry, "manages", zone)
        expect(zone, "managed-by", registry)
        expect(zone, "part-of", directory)
        resolver = node("RC-" + n, "resolver", validation="enabled")
        carrier = target(resolver, "operated-by", "telecom-operator", country)
        servers = authorities(zone, n, name, registry, carrier)
        expect(resolver, "trusts", anchor)
        shared = any(metadata[line]["service-state"] == ["shared-transit"] for line in links[carrier]["terminates"])
        copies = set()
        if not shared:
            copy = node("LM-" + n, "local-copy")
            expect(copy, "operated-by", registry)
            expect(copy, "mirrors", root, directory)
            copies.add(copy)
        expect(resolver, "uses-root", *(roots if shared else ()))
        expect(resolver, "uses-local-copy", *copies)

        portal, bank = [
            node(f"DN-{n}-{tag}", "service-name", hostname=host + "." + name, ttl_seconds="300")
            for tag, host in (("G", "portal"), ("B", "bank"))]
        for service, kind in zip((portal, bank), ("public-service-portal", "bank")):
            expect(service, "part-of", zone)
            expect(service, "resolved-by", resolver)
            target(service, "used-by", kind, country)

        case = node("DX-" + n, "exercise")
        for key in ("hypothesis", "evidence", "finding", "response", "sharing"):
            if not any(item.strip() for item in metadata[case].get(key, [])):
                raise ValueError(f"DX-{n}: missing {key}")
        focus, = links[case]["examines"]
        service, = links[case]["concerns"]
        relevant = {root, directory, anchor, zone, resolver, *servers, *copies}
        if shared:
            for server in roots:
                relevant.update(links[server]["has-instance"])
        if service not in (portal, bank) or focus not in relevant:
            raise ValueError(f"DX-{n}: unrelated DNS evidence")
        expect(case, "reports-to", cert)
        teams = {connectivity}
        if service == bank:
            teams.add(finance)
        expect(case, "coordinates-with", *teams)
    expect(directory, "delegates-to", *children)
    if len(countries) != 10 or checked != by_code.keys():
        raise ValueError("Unexpected DNS country coverage or unlinked records")


def site_map(sites, geography):
    """Use the host facilities' atlas coordinates, including the shared Delta site."""
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 570" font-family="system-ui,sans-serif" fill="#163448">',
        '<title>Nacre DNS root instances and their hosting facilities</title>',
        '<rect width="1240" height="570" fill="#fff"/>',
        '<rect x="20" y="88" width="730" height="388" rx="12" fill="#eaf4f8"/>',
        '<text x="30" y="40" font-weight="700" font-size="26">Nacre  /  DNS root infrastructure</text>',
        '<text x="30" y="69" font-size="17">Four anycast identities · Eight instances · Seven hosting facilities</text>',
    ]

    def project(lon, lat):
        return round(385 + 2 * float(lon), 1), round(282 - 2 * float(lat), 1)

    for feature in geography["features"]:
        if feature["properties"]["kind"] != "country":
            continue
        geometry = feature["geometry"]
        polygons = geometry["coordinates"]
        if geometry["type"] == "Polygon":
            polygons = [polygons]
        for polygon in polygons:
            path = "".join("M" + " ".join("%s,%s" % project(*p) for p in ring) + "Z" for ring in polygon)
            svg.append(f'<path d="{path}" fill="#bcd7de" stroke="#719da8" fill-rule="evenodd"/>')

    colors = {"RS-01": "#07695d", "RS-02": "#394eaa", "RS-03": "#963661", "RS-04": "#995014"}
    labels = {"DC01": (154, 222), "DC02": (385, 130), "DC03": (200, 305),
              "DC04": (625, 161), "DC05": (635, 329), "DC06": (468, 433), "DC08": (153, 403)}
    facilities = defaultdict(list)
    for index, row in enumerate(sites):
        facilities[row["facility-id"]].append(row)
        y = 93 + 49 * index
        color = colors[row["root"]]
        svg.extend([
            f'<g data-site="{row["code"]}">',
            f'<rect x="770" y="{y}" width="450" height="44" rx="7" fill="#f1f5f8"/>',
            f'<rect x="770" y="{y}" width="76" height="44" rx="7" fill="{color}"/>',
            f'<text x="808" y="{y+28}" text-anchor="middle" fill="white" font-weight="700" font-size="17">{row["code"]}</text>',
            f'<text x="861" y="{y+28}" font-size="16"><tspan font-weight="700">{escape(row["identity"])}</tspan>'
            f' · {escape(row["facility"])} · {escape(row["circuit-id"])}</text></g>',
        ])
    for dc, rows in facilities.items():
        x, y = project(rows[0]["longitude"], rows[0]["latitude"])
        left, top = labels[dc]
        svg.append(f'<path stroke="#163448" stroke-width="2" d="M{x},{y}L{left},{top}"/>')
        svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#163448" stroke="white" stroke-width="2"/>')
        for index, row in enumerate(rows):
            pos = left + 38 * (2 * index + 1 - len(rows))
            svg.append(f'<g data-site="{row["code"]}"><rect x="{pos-37}" y="{top-19}" width="74" height="38"'
                       f' rx="6" fill="{colors[row["root"]]}"/><text x="{pos}" y="{top+6}" text-anchor="middle"'
                       f' font-size="17" font-weight="700" fill="white">{row["code"]}</text></g>')
    svg.extend([
        '<text x="30" y="516" font-weight="700" font-size="18">Routing determines the answering site. The closest facility may be on a different path.</text>',
        '<text x="30" y="545" font-size="17">At Delta, Pearl and Opal use different carriers but share an entrance and normal power feed.</text>',
        '</svg>\n',
    ])
    return "\n".join(svg)


def views(data, here):
    nodes = data["nodes"]
    links = defaultdict(lambda: defaultdict(list))
    for src, role, dst in data["edges"]:
        links[src][role].append(dst)
    ids = {v["code"]: k for k, v in nodes.items() if "dns" in v}

    def one(uid, role):
        dst, = links[uid][role]
        return dst

    def name(uid, role):
        return nodes[one(uid, role)]["value"]

    sites, cases = [], []
    for code, uid in sorted(ids.items()):
        node = nodes[uid]
        if node["kind"] == "dns-root-instance":
            root = one(uid, "instance-of")
            server = nodes[root]
            peer, = set(links[root]["has-instance"]) - {uid}
            sites.append(dict(node["site"], code=code, root=server["code"], identity=server["value"].split(" · ")[1],
                              operator=name(root, "operated-by"), peer=nodes[peer]["value"],
                              facility=name(uid, "hosted-at"), carrier=name(uid, "uses-telecom-provider"),
                              area=name(uid, "draws-power-from"),
                              **{key: server["dns"][key][0] for key in ("hostname", "ipv4", "ipv6")}))
        elif node["kind"] == "dns-exercise":
            service = one(uid, "concerns")
            zone = one(service, "part-of")
            registry = one(zone, "managed-by")
            resolver = one(service, "resolved-by")
            parent = (name(resolver, "uses-local-copy") if links[resolver]["uses-local-copy"]
                      else "Shared transit to four root identities")
            cases.append(dict(code=code, title=node["value"], opening=node["summary"], focus=name(uid, "examines"),
                              country=name(registry, "operates-in"), registry=nodes[registry]["value"],
                              zone=nodes[zone]["dns"]["zone"][0], parent=parent, resolver=nodes[resolver]["value"],
                              carrier=name(resolver, "operated-by"), service=nodes[service]["dns"]["hostname"][0],
                              owner=name(service, "used-by"), cert=name(uid, "reports-to"),
                              authorities=sorted(nodes[k]["dns"]["hostname"][0] for k in links[zone]["served-by"]),
                              teams=sorted(nodes[k]["value"] for k in links[uid]["coordinates-with"]),
                              **{key: node["dns"][key][0] for key in ("hypothesis", "evidence", "finding", "response", "sharing")}))
    chart = site_map(sites, json.loads((here.parent / "geography/nacre.geojson").read_text(encoding="utf-8")))
    payload = json.dumps(dict(sites=sites, cases=cases), ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
    template = (here / "dns-template.html").read_text(encoding="utf-8")
    return {"dns.svg": chart, "dns.html": template.replace("<!-- MAP -->", chart).replace("<!-- DATA -->", payload)}
