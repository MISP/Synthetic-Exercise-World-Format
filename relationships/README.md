# Nacre extension relationships

[Open the interactive explorer](explorer.html) or [view the full graph](overview.svg). Select a count or line to see the records behind it. The filters also cover links within each extension, references to the base world, and the separate Veyra collection. Search by name, UUID, or relationship type.

[![Directed relationships between Nacre extensions, with counts for each pair and totals for each destination](overview.svg)](overview.svg)

Read left to right. An extension appears on both sides when it both sends and receives references. Line width increases with the number of references. Each color groups lines arriving at the same destination. The graph counts one link per source UUID, relationship type and destination UUID in `values[].related[]`. Shared countries, matching names, map features and indirect paths add no edges.

## Relationship review

The 24 extension galaxy and cluster pairs contain **437 records and 1,651 directed relationships**. Of these, 1,041 stay within their own extension, 306 point to the base world and 304 cross between extensions. Those 304 links cover 66 ordered extension pairs, 297 distinct ordered record pairs and 26 relationship types.

**Publication links.** The [Nacre Almanac](../extensions/nuclear-arsenals/README.md) accounts for 32 cross-extension links. Ten declarations reference their country flags through `illustrated-by`. The edition’s 22 `has-index-entry` references identify other subjects in the publication. Of the other 272 links, 52 originate in [microelectronics](../extensions/microelectronics/README.md) and 28 connect [agriculture and food production](../extensions/agriculture/README.md) to utility districts, freight services and community recipients.

**One pattern needs a decision.** In [Space Force](../extensions/space-force/clusters/exercise-world-space-force.json#L57-L64), Asterin Orbital Service has outgoing `coordinates-with` links to Caelum Space Coordination Wing and Velkar Orbital Liaison Office. Neither has a return link. The other 14 within-collection pairs using this role are recorded in both directions. An outgoing-only lookup from Caelum or Velkar will miss Asterin. If the desks are peers, add both return links and bump the galaxy and cluster versions together. If Asterin is the designated reporting lead, document the direction in the [guide](../extensions/space-force/README.md#misp-galaxy). The graph preserves the two original links.

**The distinction between records and names matters.** The electricity and telecom collections each have a different “Delta Trunk”. The telecom operator “BlueBridge Networks” points to a separate base company of the same name through `models-role-of`. Merging by text would produce false links or a self-link. Conversely, Basin Compute Campus has three valid links to BasinLink for ownership, operation and local handoff. Deduplicating on the two UUIDs alone would lose two roles.

**A reference does not guarantee available service.** Telecom receives 76 references, including 42 from data centers. For example, Tideport Colocation circuit C12 points to the unlit F08 reserve. Check service state and access policy before interpreting a path as usable. The [data center guide](../extensions/datacenters/README.md#telecom-and-fiber-access) describes the distinction.

**Coverage.** All 24 extensions form one connected group when ignoring direction. Communities and Country flags receive links from the almanac extension and still point only to the base world. The root [Veyra collection](../clusters/exercise-world-veyra.json) adds seven records, 11 internal links and three surface country links. It sits outside `extensions/` and is counted separately. The explorer therefore contains 1,665 links originating in this repository. It omits relationships originating in the upstream world.

### Inventory

“Out” and “In” count only direct links between distinct extensions. Each appears once in each total. “Base” includes 288 country references and 18 company references.

| Extension | Records | Internal | Base | Out | In |
|---|---:|---:|---:|---:|---:|
| Agriculture | 12 | 16 | 15 | 28 | 1 |
| Air force | 5 | 2 | 5 | 11 | 2 |
| Army | 5 | 2 | 5 | 7 | 2 |
| Arms manufacturers | 12 | 18 | 12 | 5 | 1 |
| Aviation | 37 | 147 | 10 | 0 | 23 |
| Civil and humanitarian | 13 | 2 | 12 | 41 | 16 |
| Coast guard | 4 | 2 | 4 | 8 | 2 |
| Communities | 11 | 0 | 50 | 0 | 1 |
| Country flags | 10 | 0 | 10 | 0 | 10 |
| Data centers | 34 | 51 | 19 | 52 | 3 |
| Electricity | 40 | 80 | 10 | 0 | 68 |
| Marines | 3 | 0 | 3 | 9 | 1 |
| Microelectronics | 51 | 203 | 31 | 52 | 1 |
| Military aviation | 19 | 48 | 10 | 12 | 5 |
| Navy | 4 | 2 | 4 | 4 | 5 |
| Nuclear arsenals | 11 | 10 | 10 | 32 | 0 |
| Oil refining | 34 | 68 | 23 | 7 | 1 |
| Satellite communications | 31 | 121 | 7 | 9 | 1 |
| Satellite navigation | 19 | 120 | 10 | 10 | 7 |
| Seismic | 14 | 15 | 14 | 4 | 1 |
| Space force | 3 | 2 | 3 | 7 | 1 |
| Telecom | 20 | 40 | 11 | 0 | 76 |
| Transport | 24 | 56 | 10 | 0 | 52 |
| Water supply | 21 | 36 | 18 | 6 | 24 |
| **Total** | **437** | **1041** | **306** | **304** | **304** |

### Checks performed

- All 24 extension pairs and Veyra passed the pinned MISP galaxy and cluster schemas. Each local pair agrees on type, name, description and version. Galaxy, collection and record UUIDs are distinct. All local relationship destinations resolve to records. No self-links or repeated source/type/destination triples were found.
- Each of the 66 cross-extension pairs has a link to the destination guide in the source README. The reviewed inverse roles, including route endpoints, satellite visibility, facility feeds and seismic observations, match in both directions. Cross-extension references are directional. No reverse references were inferred.
- All 13 data center circuits with backbone routes match the linked carrier endpoints and service states. C13 uses local fiber. The 10 power feeds resolve to distribution areas in the corresponding facility countries. The humanitarian supply arrangement uses a route connecting its two staging terminals. The [geography validator](../geography/validate.py) passed with the pinned base cluster.

## Regenerate and verify

Run from the repository root with Python 3.9 or later. The generator uses only the standard library and runs offline.

```sh
python3 relationships/generate.py
python3 relationships/generate.py --check
python3 -B -m unittest relationships.test_generate
```

The first command writes `overview.svg`, `explorer.html` and the referenced UUID/name subset in `base.json` beside the script. Edit `template.html` for explorer changes. Use `--output-dir DIR` to write the three files elsewhere. The review and inventory above are a snapshot. Revisit them when the data changes.

The generator discovers both halves of each local pair, indexes records by UUID, and checks destinations after loading all collections. Missing pairs, inconsistent metadata, duplicate or invalid UUIDs, malformed links, unresolved targets, self-links, duplicate triples and missing inverses for the roles listed in `INVERSES` fail the run. One-way internal `coordinates-with` links produce review notes. `--check` also fails on stale generated files without writing. Schema validation, guide comparisons, the geography validator and the scenario-specific checks above were separate review steps.

To verify against the complete base world, supply the pinned upstream cluster. To reference a new upstream record, run the first command below without `--check` to refresh the subset. Keep the revision and attribution here current.

```sh
python3 relationships/generate.py --base-cluster /path/to/misp-galaxy/clusters/exercise-world.json --check
python3 relationships/generate.py --json /tmp/nacre-relationships.json
```

The optional JSON export contains `groups` keyed by collection type, `nodes` keyed by record UUID, and directed `edges` as `[source UUID, type, destination UUID]`. It includes all local records and only referenced base records.

[Base cluster and schemas at MISP Galaxy revision 779b780](https://github.com/MISP/misp-galaxy/tree/779b780a13f67288d9b1a031b064fb140cdacaae) · [Synthetic Exercise World, CC BY 4.0](../LICENSE). The base subset extracts UUIDs and names from the MISP Project’s [exercise-world cluster](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json). The graph and explorer summarize the original relationships.
