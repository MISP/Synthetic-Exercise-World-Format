# Synthetic Exercise World - A fictional dataset for cyber exercises and standards

[Read online](https://misp.github.io/Synthetic-Exercise-World-Format/) · [Download PDF](https://misp.github.io/Synthetic-Exercise-World-Format/synthetic-exercise-world.pdf) · [Atlas](https://misp.github.io/Synthetic-Exercise-World-Format/geography/atlas.html) · [Pivotick](https://misp.github.io/Synthetic-Exercise-World-Format/relationships/pivotick.html) · [Explorer](https://misp.github.io/Synthetic-Exercise-World-Format/relationships/explorer.html) · [MISP exercises](#run-an-exercise-in-misp) · [World extensions](#world-extensions) · [Who uses Nacre?](#who-uses-the-synthetic-exercise-world-format) · [Acknowledgements](acknowledgements/README.md)

**Nacre** is a fictional planet with 10 countries, 30 companies and 20 threat actors. Use it to run cyber threat intelligence (CTI) exercises, write examples for standards or test how tools exchange data. Teams can work from the same records without naming real victims or attributing incidents to real countries. [Why use a synthetic world?](why-nacre/README.md)

[![Political map of the full planet Nacre with all ten countries labelled](images/planet_nacre_official_map.png)](images/planet_nacre_official_map.png)

For a first exercise, try [Delta Port](misp-exercise/README.md). At 09:05 UTC, the dispatch queue stops moving. What can Neruva’s port team confirm, and what should it share before the next update?

## Run an exercise in MISP

[Tag exercise events and filter sync](misp-exercise/README.md#tag-exercise-events) before exchanging data. The downloadable MISP events in this repository start on hold.

| Exercise | What you’ll practice |
|---|---|
| [NACRE-01 · Delta Port](misp-exercise/README.md) | Load the Galaxies, record the incident and write an assessment. Add a second team to test sharing. |
| [NACRE-02 · Telecom defence](misp-exercise/telecom-defence.md) | Share URL and IP-port objects, test protections against synthetic traffic and retire a withdrawn indicator. |
| [NACRE-03 · Invoice investigation](misp-exercise/invoice-investigation.md) | Investigate an invoice lure, distinguish object references from correlations and share an event extension with one restricted attribute. |
| [NACRE-04 · Who cleared Delta Port?](misp-exercise/media-review.md) | Trace a disputed notice, record dissent and use MISP 3.0.2 Review to check a correction and a disinformation finding. |
| [BJ-17 · Basin Junction (MISP Book)](https://www.circl.lu/doc/misp/intrep/) | Compare dispatch and receipt reports by pump model and decide whether to close the consignment. [BJ-17 event tags](misp-exercise/README.md#bj-17-basin-junction) |

To design your own exercise, start with a [scenario idea](#scenario-ideas), choose the [countries](#country-index) involved and follow their [extension relationships](#extension-relationships). To use the records in another tool, see [Integrating the dataset](#integrating-the-dataset).

## Geography of the Synthetic Exercise World

The [geographic atlas guide](geography/README.md) explains how to search the map, filter layers and download GeoJSON. The atlas places country boundaries, capitals, sites and routes on the same coordinate grid.

[Unlabelled map](images/planet_nacre.png) · [Rotating globe](geography/README.md#rotating-nacre) · [Flag index](extensions/country-flags/README.md)

### Country index

Each country has three companies in the listed sector and two threat actors in the base dataset. For spoken briefings, see [how to pronounce the country names](geography/README.md#country-name-pronunciation). The first column matches the numbered map ([PNG](images/synthetic_exercise_world_clear_map.png) or [SVG](images/synthetic_exercise_world_clear_map.svg)).

| # | Country | Capital | Geography | Sector |
|---:|---|---|---|---|
| 1 | Asterin Union | Asterin Prime | Northern supercontinent | Energy |
| 2 | Soreth Dominion | Soreth Prime | Polar logistics nation | Food |
| 3 | Caelum Protectorate | Caelum Prime | High-altitude plateau state | Telecommunications |
| 4 | Orinthia | Orinthia Prime | Archipelago of research hubs | Healthcare |
| 5 | Velkar Republic | Velkar Prime | Inland industrial basin | Finance |
| 6 | Thyros Commonwealth | Thyros Prime | Resource-rich steppe | Logistics |
| 7 | Ilyndor | Ilyndor Prime | Neutral trade corridor | Manufacturing |
| 8 | Neruva Federation | Neruva Prime | Delta megacities and ports | Aerospace |
| 9 | Brinax Collective | Brinax Prime | Energy-grid cooperative state | Maritime |
| 10 | Quenari League | Quenari Prime | Equatorial agri-tech alliance | Media |

### Synthetic country codes

Nacre uses [ISO 3166-1 user-assigned ranges](https://www.iso.org/glossary-for-iso-3166.html). These codes are local to the exercise. Other projects may reuse them, so give participants the [country code table](geography/country-codes.json).

| Country | Alpha-2 | Alpha-3 | Numeric |
|---|---|---|---|
| Asterin Union | XA | XAS | 901 |
| Soreth Dominion | XS | XSO | 902 |
| Caelum Protectorate | XC | XCA | 903 |
| Orinthia | XO | XOR | 904 |
| Velkar Republic | XV | XVE | 905 |
| Thyros Commonwealth | XT | XTH | 906 |
| Ilyndor | XI | XIL | 907 |
| Neruva Federation | XN | XNE | 908 |
| Brinax Collective | XB | XBR | 909 |
| Quenari League | XQ | XQU | 910 |

The letters after `X` come from the country name. Numeric codes follow the [map index](#country-index) from `901`. Keep all codes as strings and join the table to the base Galaxy by country UUID. For example, search for `XI`, `XIL` or `907` in the [atlas](geography/atlas.html) to find Ilyndor, its capital and its sites.

### Country notes and entities

#### Asterin Union

North-western continental anchor. Energy infrastructure is represented by continental routes toward Brinax and the inland basin.

- **Companies** — NovaCore Systems, NovaMatrix Systems, NovaNimbus Systems
- **Threat actors** — TA-700 Obsidian Jackal, TA-710 Obsidian Jackal

#### Soreth Dominion

Polar and sub-polar logistics state. Dashed northern sea routes connect it to Asterin, Caelum, and Orinthia.

- **Companies** — DeltaHarbor Networks, DeltaNimbus Networks, DeltaBeacon Networks
- **Threat actors** — TA-708 Sable Hydra, TA-718 Sable Hydra

#### Caelum Protectorate

High central plateau and telecommunications relay state. Mountain symbols and river sources show why it matters for routing and connectivity.

- **Companies** — BlueBridge Networks, BluePulse Networks, BlueForge Networks
- **Threat actors** — TA-703 Violet Hydra, TA-713 Violet Hydra

#### Orinthia

North-eastern archipelago of research hubs. Islands are linked by research routes and undersea cables to the continent.

- **Companies** — IronCore Dynamics, IronPulse Dynamics, IronForge Dynamics
- **Threat actors** — TA-702 Crimson Rook, TA-712 Crimson Rook

#### Velkar Republic

Inland industrial/finance basin between Asterin, Caelum, Thyros, and the Ilyndor corridor.

- **Companies** — HelixCore Group, HelixMatrix Group, HelixForge Group
- **Threat actors** — TA-701 Silver Mantis, TA-711 Silver Mantis

#### Thyros Commonwealth

Eastern resource-rich steppe. Resource marks and open space support logistics and supply-chain narratives.

- **Companies** — VertexBridge Systems, VertexFoundry Systems, VertexLattice Systems
- **Threat actors** — TA-705 Cobalt Jackal, TA-715 Cobalt Jackal

#### Ilyndor

Narrow neutral trade corridor joining west, basin, steppe, south, ports, and grid infrastructure.

- **Companies** — CinderHarbor Group, CinderFoundry Group, CinderLattice Group
- **Threat actors** — TA-706 Onyx Mantis, TA-716 Onyx Mantis

#### Neruva Federation

South-eastern river delta with megacity and port concentration, suitable for aerospace, port, and crisis-communication scenarios.

- **Companies** — SkyBridge Labs, SkyPulse Labs, SkyLattice Labs
- **Threat actors** — TA-704 Amber Drift, TA-714 Amber Drift

#### Brinax Collective

South-eastern coastal/grid cooperative linking maritime infrastructure with the southern power grid.

- **Companies** — AuroraHarbor Dynamics, AuroraFoundry Dynamics, AuroraBeacon Dynamics
- **Threat actors** — TA-707 Ivory Rook, TA-717 Ivory Rook

#### Quenari League

Equatorial and sub-equatorial agri-tech belt, shown with field grids and floodplain routes.

- **Companies** — QuantumMatrix Labs, QuantumNimbus Labs, QuantumBeacon Labs
- **Threat actors** — TA-709 Copper Drift, TA-719 Copper Drift

### Neighbours and transport links

| Country | Nearby regions and routes | Exercise themes |
|---|---|---|
| Asterin Union | Soreth Dominion, Caelum Protectorate, Velkar Republic, Ilyndor | Energy, northern continental access, basin dependencies. |
| Soreth Dominion | Asterin Union, Caelum Protectorate, Orinthia sea routes | Polar logistics, cold-chain routing, maritime/satellite exercise narratives. |
| Caelum Protectorate | Asterin Union, Soreth Dominion, Velkar Republic, Thyros Commonwealth, Orinthia sea links | High-altitude telecom relays, river sources, route chokepoints. |
| Orinthia | Caelum Protectorate, Thyros Commonwealth, Soreth sea routes | Research hubs, healthcare dependencies, undersea cable resilience. |
| Velkar Republic | Asterin Union, Caelum Protectorate, Thyros Commonwealth, Ilyndor | Finance/industrial dependencies within a basin bordered by strategic neighbors. |
| Thyros Commonwealth | Caelum Protectorate, Velkar Republic, Ilyndor, Neruva Federation, Orinthia sea lanes | Resource logistics and overland transit between plateau, basin, and delta. |
| Ilyndor | Asterin Union, Velkar Republic, Thyros Commonwealth, Quenari League, Brinax Collective, Neruva Federation | Neutral corridor for road, rail, manufacturing, diplomatic escalation, and incident notification. |
| Neruva Federation | Thyros Commonwealth, Ilyndor, Brinax Collective, Quenari League, southern sea lanes | Delta ports and dense megacities create concentrated impact and recovery planning. |
| Brinax Collective | Ilyndor, Quenari League, Neruva Federation | Energy-grid and maritime interdependency scenarios. |
| Quenari League | Ilyndor, Brinax Collective, Neruva Federation | Agri-tech, media, floodplain logistics, and public communication narratives. |

### Scenario ideas

- **Power outage.** Trace a disruption from Asterin through Ilyndor and Brinax. How would it affect Neruva’s ports and Quenari’s farms?
- **Telecom outage.** Caelum loses a relay. Compare the undersea links through Orinthia with the land routes through Velkar and Thyros.
- **Supply delay.** Follow a shipment from Soreth through Thyros to a factory in Ilyndor. Decide when to warn the receiving port in Neruva.
- **Public communication.** Draft a joint update for Neruva residents with Quenari media and Orinthia healthcare and research teams.
- **Cross-border notification.** Agree on who should notify neighbouring teams when Ilyndor needs to reroute traffic and arrange emergency peering.

## Veyra — the world beneath Nacre

Veyra is an inhabited network of caverns beneath Nacre, with crossings in Ilyndor, Brinax Collective, and on Kestrel Island in Orinthia. Its settlements share a council that allocates water and maintains the light galleries. Lantern Basin is the largest settlement and the main market for goods arriving from the surface.

[![Oblique cutaway of Nacre and Veyra showing the Ilyndor, Brinax, and Kestrel Island crossings and their routes to Threshold Station and Lantern Basin](images/nacre_veyra_cutaway.svg)](images/nacre_veyra_cutaway.svg)

Each crossing's depth is measured from its local surface. Horizontal distances and cavern sizes are schematic.

| Landmark | Depth | Role |
|---|---:|---|
| Ilyndor Gate | Surface to 1.2 km | Jointly operated transfer lift and Veyra's main route for general cargo. |
| Brinax Coastal Lift | Surface to 1.6 km | Heavy-freight lift at a Brinax Collective port. A freight gallery leads to Lantern Basin. |
| Kestrel Island Shaft | Surface to 1.2 km | Restricted crossing for research teams and medical transfers, with a passage to Threshold Station. Kestrel Island is the only Orinthian island with access to Veyra. |
| Threshold Station | 1.2 km | Ilyndor landing, cargo inspection point, and shared communications relay at the end of the Kestrel research passage. |
| Lantern Basin | 1.6 km | Main Veyran settlement and freight market. A haulway connects it to Threshold Station, and the Brinax freight gallery serves its receiving terraces. |
| Glasswater Reservoir | 2.1 km | Freshwater reserve feeding Lantern Basin's lower terraces. |

Ilyndor sends food, medicines, and replacement equipment down the gate lift. Veyra sends optical glass and specialist repair crews up to the corridor. The Ilyndor and Veyran councils must both approve a closure of Ilyndor Gate, and Threshold Station relays manifests and emergency messages in either direction. Brinax moves bulk supplies and grid equipment, while Kestrel handles research and medical transfers.

An Ilyndor Gate outage gives exercise participants a choice about what to reroute through Brinax, which medical transfers qualify for Kestrel, and which supplies to allocate from Veyra's reserves. When the gate reopens, participants can reconcile the manifests recorded at each crossing.

## Integrating the dataset

The base dataset uses the [MISP Galaxy](https://misp-galaxy.org/) format. Start with the [galaxy definition](https://github.com/MISP/misp-galaxy/blob/main/galaxies/exercise-world.json) and the [cluster collection](https://github.com/MISP/misp-galaxy/blob/main/clusters/exercise-world.json). The [data model diagram](images/synthetic_exercise_world_format_diagram.png) shows how the records fit together.

### What the JSON provides

The collection has a name, type, UUID, version, description and a `values[]` array. Each record has a display name (`value`), a stable `uuid`, a `description` and a `meta` object.

| Entity family | Count | Metadata specific to this family |
|---|---:|---|
| Country | 10 | `capital`, `geography` |
| Company | 30 | `headquarters`, `sector` |
| Threat actor | 20 | `origin`, `primary-motivation`, `sophistication` |

All three families include `entity-type`, `planet` and `exercise-use` in `meta`. Metadata fields contain lists. For example, NovaCore Systems has `"headquarters": ["Asterin Union"]`. Match a company’s `headquarters` or an actor’s `origin` to the country’s `value` to group records by country.

### Import checklist

1. Pin both files to the same commit in `MISP/misp-galaxy`. Record the commit alongside the dataset version.
2. Validate the files against the MISP Galaxy schemas. Check that headquarters and origins match countries and that every `planet` list contains `Nacre`.
3. Use UUIDs for stable references and `value` for display.
4. Load the Galaxy before importing events with `misp-galaxy:exercise-world` tags.
5. Keep the [CC BY 4.0 attribution](#license) and indicate whether you changed the data.

### Adding Veyra

Veyra has its own MISP [galaxy definition](galaxies/exercise-world-veyra.json) and
[cluster collection](clusters/exercise-world-veyra.json). Import both alongside
the surface dataset and use the `exercise-world-veyra` galaxy type for Veyran
entities. The three crossing clusters link by UUID to their surface countries
and their destinations within Veyra. The Kestrel Island Shaft cluster uses
`meta.surface-site` to identify the specific island within Orinthia. The surface
references were verified against [MISP Galaxy revision `779b780`](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json).

## Extension relationships

[Browse Nacre in Pivotick](relationships/pivotick.html) · [Open the explorer](relationships/explorer.html) · [View the full graph](relationships/overview.svg) · [Read the relationship guide](relationships/README.md)

The graph shows **6,940 direct references across 44 extensions**. Select a line to inspect its records. Choose an extension to see incoming, outgoing, internal and base-world links.

- [Open social posts in Pivotick](relationships/pivotick.html?extension=social-posts) to follow relationships across collections, simplify the graph and download a view for an exercise.
- [Compare actor targets](relationships/compare.html?view=targets) across 30 extensions, including [DNS](relationships/campaigns.html?extension=dns), [government](relationships/campaigns.html?extension=government) and [financial institutions](relationships/campaigns.html?extension=financial-institutions). The [target matrix](relationships/actor-targets.svg) shows where actors share a target and where they target different records in the same sector.
- [Explore rare materials](relationships/explorer.html?extension=rare-materials) to trace 27 component orders back to the plants, processors and mines that supply them.
- [Explore microelectronics](relationships/explorer.html?extension=microelectronics) to trace 20 sites to utilities, transport and customers. The [site diagram](relationships/microelectronics.svg) shows 58 outgoing links, including six to the tantalum supply chain.

## World extensions

Each guide includes a tabletop case, a Galaxy definition and a cluster collection. Extensions link to base records by UUID. Select a preview to open the full-size SVG.

- [Countries and communities](#countries-and-communities)
- [Threat intelligence and response](#threat-intelligence-and-response)
- [Communications and navigation](#communications-and-navigation)
- [Energy, chemicals and water](#energy-chemicals-and-water)
- [Food, health and relief](#food-health-and-relief)
- [Computing and transport](#computing-and-transport)
- [Defence and emergency planning](#defence-and-emergency-planning)

### Countries and communities

| Map or diagram | Extension guide and coverage |
|---|---|
| <a href="extensions/country-flags/country-flags-map.svg"><img src="extensions/country-flags/country-flags-map.svg" alt="Map and visual index of Nacre’s ten country flags" width="240"></a> | **[Country flags](extensions/country-flags/README.md)**<br>Original flags for all ten countries, with a visual index of countries and capitals. |
| <a href="relationships/government.svg"><img src="relationships/government.svg" alt="Bilateral public service agreements for all ten countries" width="240"></a> | **[Government and public administration](extensions/government/README.md)**<br>[Compare all 45 country pairs](relationships/government.html) for outage notices and residence certificate checks. Find each ministry, municipal office, registry and portal. |
| <a href="extensions/communities/communities-matrix.svg"><img src="extensions/communities/communities-matrix.svg" alt="Matrix of illustrative community associations across Nacre" width="240"></a> | **[Fictional communities](extensions/communities/README.md)**<br>Invented ethnic identities and religions with illustrative associations across all ten countries. |

### Threat intelligence and response

| Map or diagram | Extension guide and coverage |
|---|---|
| <a href="relationships/media.svg"><img src="relationships/media.svg" alt="Sixteen newsroom leads with incidents, source reports and review findings" width="240"></a> | **[Media companies and interference](extensions/media/README.md)**<br>[Open the media desk](relationships/media.html) to check a disputed notice, compare newsroom suppliers and distinguish reporting errors from coordinated disinformation. |
| <a href="relationships/social.svg"><img src="relationships/social.svg" alt="Sixteen social account reviews with separate identity, campaign and actor findings" width="240"></a> | **[Social media, influencers and fake accounts](extensions/social-media/README.md)**<br>[Compare accounts](relationships/social.html) across four platforms. Check a profile against the directory and trace its links to newsroom reviews, campaigns and actors. |
| <a href="relationships/posts.svg"><img src="relationships/posts.svg" alt="Port clearance claim and correction across four platforms" width="240"></a> | **[Social posts and disinformation narratives](extensions/social-posts/README.md)**<br>[Trace 103 posts](relationships/posts.html) across 16 narratives. Follow shares and corrections back to their sources and export the evidence available on a given date. |
| <a href="relationships/intelligence.svg"><img src="relationships/intelligence.svg" alt="Civilian and military cooperation by country pair" width="240"></a> | **[Intelligence organisations](extensions/intelligence-organisations/README.md)**<br>[Compare cooperation](relationships/intelligence.html) between civilian and military services and check whether a warning can cross a border. |
| <a href="relationships/finance.svg"><img src="relationships/finance.svg" alt="Banks grouped by payment processor with the regulator and CERT for each bank" width="240"></a> | **[Financial institutions](extensions/financial-institutions/README.md)**<br>[Open the finance desk](relationships/finance.html) to trace payment dependencies, compare CSIRT and ISAC notices and review laundering referrals. |
| <a href="relationships/criminal-groups.svg"><img src="relationships/criminal-groups.svg" alt="Six criminal groups and the case files and actor partnerships recorded for each" width="240"></a> | **[Criminal groups](extensions/criminal-groups/README.md)**<br>[Trace group relationships](relationships/explorer.html?extension=criminal-groups) across illicit production cases, actor profiles, campaigns and incident reports. |
| <a href="relationships/actor-overlap.svg"><img src="relationships/actor-overlap.svg" alt="Shared technique counts for all 20 Nacre threat actors" width="240"></a> | **[Threat actors, targets and ATT&CK techniques](extensions/threat-actors/README.md)**<br>Compare [target records](relationships/compare.html?view=targets) and [techniques](relationships/compare.html) across all 20 profiles. Combine clues and export a CSV for attribution exercises. |
| <a href="relationships/campaigns.svg"><img src="relationships/campaigns.svg" alt="Timeline of 40 Nacre campaigns across 20 actor profiles" width="240"></a> | **[Threat actor campaigns](extensions/campaigns/README.md)**<br>[Compare reporting windows](relationships/campaigns.html), inspect campaign targets and ATT&CK IDs, and export the matching records. |
| <a href="relationships/software.svg"><img src="relationships/software.svg" alt="Campaign numbers by software and actor profile" width="240"></a> | **[Malware families and tools](extensions/malware-tools/README.md)**<br>[Compare software across campaigns](relationships/campaigns.html?view=software) and [trace the resolver supply-chain evidence](relationships/campaigns.html?view=software&evidence=supply) back to individual incidents. |
| <a href="relationships/incidents.svg"><img src="relationships/incidents.svg" alt="120 fictional cyber incidents by actor and severity" width="240"></a> | **[Cyber incidents](extensions/cyber-incidents/README.md)**<br>[Explore 120 incidents](relationships/incidents.html) with impacts across 28 extensions. Compare primary and secondary impacts with [DNS observations](relationships/incidents.html?extension=dns). |
| <a href="relationships/vulnerabilities.svg"><img src="relationships/vulnerabilities.svg" alt="Thirteen fictional GCVE advisories with incident and DNS references" width="240"></a> | **[Software and hardware vulnerabilities](extensions/vulnerabilities/README.md)**<br>[Check affected versions](relationships/vulnerabilities.html) and compare DNS evidence across incidents and campaigns in the [recursive resolver supply-chain exercise](relationships/vulnerabilities.html?gcve=GCVE-65534-2025-00013). |
| <a href="relationships/reports.svg"><img src="relationships/reports.svg" alt="80 CTI reports by publisher and named actor" width="240"></a> | **[CTI providers and intelligence reports](extensions/cti-reports/README.md)**<br>[Compare 80 reports](relationships/reports.html) across 30 extensions. Trace impacts on [government](relationships/reports.html?extension=government) and [financial institutions](relationships/reports.html?extension=financial-institutions) and check claims against the cited incidents. |
| <a href="relationships/attribution.svg"><img src="relationships/attribution.svg" alt="12 conflicting intelligence cases showing both claims and the desk decision" width="240"></a> | **[Attribution assessments](extensions/attribution-assessments/README.md)**<br>[Replay 172 assessments](relationships/attribution.html) through a chosen date. Compare [DNS observations](relationships/attribution.html?extension=dns) with incident impacts and campaign context for [government](relationships/attribution.html?extension=government) and [financial institutions](relationships/attribution.html?extension=financial-institutions). |
| <a href="relationships/sharing.svg"><img src="relationships/sharing.svg" alt="Case assignments and member bulletins for CERTs and CSIRTs" width="240"></a> | **[CERTs, CSIRTs and information sharing](extensions/response-teams/README.md)**<br>[Trace incident handling](relationships/sharing.html) across 28 affected extensions and [DNS infrastructure](relationships/sharing.html?extension=dns). Compare approved bulletins with [GovCERT and ministry refusals](relationships/sharing.html?audience=refused). |

### Communications and navigation

| Map or diagram | Extension guide and coverage |
|---|---|
| <a href="extensions/telecom/telecom-map.svg"><img src="extensions/telecom/telecom-map.svg" alt="Telecommunications operators and fiber routes across Nacre" width="240"></a> | **[Telecommunications](extensions/telecom/README.md)**<br>Fixed and radio access operators, shared and restricted fiber links, and a two-link outage exercise. |
| <a href="extensions/satellite-communications/satellite-communications-map.svg"><img src="extensions/satellite-communications/satellite-communications-map.svg" alt="GEO, MEO, and LEO satellite communications footprints" width="240"></a> | **[Satellite communications](extensions/satellite-communications/README.md)**<br>GEO VSAT, MEO backhaul, and a low-latency LEO mesh with coverage footprints and links to terrestrial telecom. |
| <a href="extensions/satellite-navigation/satellite-navigation-map.svg"><img src="extensions/satellite-navigation/satellite-navigation-map.svg" alt="Waymark satellite navigation visibility footprints over Nacre" width="240"></a> | **[Satellite navigation](extensions/satellite-navigation/README.md)**<br>Fictional positioning, navigation, and timing broadcasts, visibility footprints, and a defensive exercise on suspected jamming. |

### Energy, chemicals and water

| Map or diagram | Extension guide and coverage |
|---|---|
| <a href="extensions/electricity/electricity-map.svg"><img src="extensions/electricity/electricity-map.svg" alt="Nacre power plants, transmission lines, and distribution hubs" width="240"></a> | **[Electricity](extensions/electricity/README.md)**<br>Renewable, nuclear, and fossil generation, cross-border transmission, local distribution, and an island supply shortfall exercise. |
| <a href="extensions/oil-refining/oil-refining-map.svg"><img src="extensions/oil-refining/oil-refining-map.svg" alt="Oil production sites, pipelines, and refineries across Nacre" width="240"></a> | **[Oil production and refining](extensions/oil-refining/README.md)**<br>Country capabilities, offshore and onshore crude supply, pipelines, refineries, and fuel links to the electricity grid. |
| <a href="extensions/rare-materials/rare-materials-map.svg"><img src="extensions/rare-materials/rare-materials-map.svg" alt="Seven supply chains from mines to component plants across Nacre" width="240"></a> | **[Rare materials](extensions/rare-materials/README.md)**<br>Trace seven minerals from extraction and processing to components used in 15 industries. Decide which customers need a delivery update when a lithium shipment misses its departure. |
| <a href="extensions/chemical-industry/chemical-industry-map.svg"><img src="extensions/chemical-industry/chemical-industry-map.svg" alt="Six chemical plants and their freight routes from Delta Refinery" width="240"></a> | **[Chemical industry](extensions/chemical-industry/README.md)**<br>Follow polymer feedstock and base oil by pipeline and coastal tanker. Trace resin, binder and lubricants by rail, truck, road tanker and cargo boat. |
| <a href="extensions/water-supply/water-supply-map.svg"><img src="extensions/water-supply/water-supply-map.svg" alt="Water sources, treatment plants, and transfer routes across Nacre" width="240"></a> | **[Water supply](extensions/water-supply/README.md)**<br>Water sources, treatment plants, local distribution districts, and treated-water transfers across part of Nacre. |

### Food, health and relief

| Map or diagram | Extension guide and coverage |
|---|---|
| <a href="extensions/agriculture/agriculture-map.svg"><img src="extensions/agriculture/agriculture-map.svg" alt="Four food supply chains across five Nacre countries" width="240"></a> | **[Agriculture and food production](extensions/agriculture/README.md)**<br>Follow apples, wheat, rice and leafy greens from farms to processors and stores. Reconcile a delayed rice shipment for a relief depot. |
| <a href="extensions/civil-humanitarian/civil-humanitarian-map.svg"><img src="extensions/civil-humanitarian/civil-humanitarian-map.svg" alt="Hospitals, schools, shelters, and relief facilities across Nacre" width="240"></a> | **[Civil and humanitarian services](extensions/civil-humanitarian/README.md)**<br>Hospitals, schools, shelters, and relief facilities with links to water, electricity, telecom, and transport. |
| <a href="extensions/licit-drugs/licit-drugs-map.svg"><img src="extensions/licit-drugs/licit-drugs-map.svg" alt="Six registered producers and their medical products" width="240"></a> | **[Licit drug production](extensions/licit-drugs/README.md)**<br>Follow licensed opium and synthetic medicines through six producer records to hospitals and a clinic. Check which products each licence covers. |
| <a href="extensions/illicit-drugs/illicit-drugs-map.svg"><img src="extensions/illicit-drugs/illicit-drugs-map.svg" alt="Four case registries with findings of shared operation or impersonation" width="240"></a> | **[Illicit drug production](extensions/illicit-drugs/README.md)**<br>Compare four fictional opium and synthetic drug cases. Decide when a licensed producer controlled a separate operation and when someone copied its identity. |

### Computing and transport

| Map or diagram | Extension guide and coverage |
|---|---|
| <a href="extensions/microelectronics/microelectronics-map.svg"><img src="extensions/microelectronics/microelectronics-map.svg" alt="Twenty microelectronics sites from silicon production to computer assembly" width="240"></a> | **[Microelectronics and computer manufacturing](extensions/microelectronics/README.md)**<br>Trace 7 nm CPUs, 12 nm GPUs, memory and boards into workstations and servers. Check which orders can ship after final testing. |
| <a href="extensions/datacenters/datacenters-map.svg"><img src="extensions/datacenters/datacenters-map.svg" alt="Nacre data centers and their fiber and power connections" width="240"></a> | **[Data centers](extensions/datacenters/README.md)**<br>Facility ownership and operation, carrier circuits, shared fiber entrances, and electricity grid connections. |
| <a href="relationships/dns.svg"><img src="relationships/dns.svg" alt="Nacre DNS root instances and hosting facilities" width="240"></a> | **[DNS root servers and infrastructure](extensions/dns/README.md)**<br>Follow signed delegations to government portals and banks. [Explore eight anycast instances and ten tabletop exercises](relationships/dns.html). |
| <a href="extensions/transport/transport-map.svg"><img src="extensions/transport/transport-map.svg" alt="Road, rail, ferry, and cargo routes across Nacre" width="240"></a> | **[Transport and logistics](extensions/transport/README.md)**<br>Truck and coach roads, freight and passenger rail, cargo boats, ferries, and rerouting after a berth closure. |
| <a href="extensions/aviation/aviation-map.svg"><img src="extensions/aviation/aviation-map.svg" alt="Civil airports, air traffic control, and flight routes across Nacre" width="240"></a> | **[Civil aviation](extensions/aviation/README.md)**<br>Aircraft, airports, air traffic control, scheduled passenger and cargo routes, and an airport diversion exercise. |

### Defence and emergency planning

| Map or diagram | Extension guide and coverage |
|---|---|
| <a href="extensions/military-aviation/military-aviation-map.svg"><img src="extensions/military-aviation/military-aviation-map.svg" alt="Military airfields, radar, and aviation fuel links across Nacre" width="240"></a> | **[Military aviation](extensions/military-aviation/README.md)**<br>Military transport aircraft, airfields, radar reporting, aviation kerosene pipelines, and relief logistics coordinated with civil aviation. |
| <a href="extensions/army/army-map.svg"><img src="extensions/army/army-map.svg" alt="Nacre army liaison locations by country" width="240"></a> | **[Army](extensions/army/README.md)**<br>Land services and territorial reserves, with links to freight terminals and civil relief. |
| <a href="extensions/navy/navy-map.svg"><img src="extensions/navy/navy-map.svg" alt="Nacre navy liaison locations by country" width="240"></a> | **[Navy](extensions/navy/README.md)**<br>Naval services, port liaison, and maritime relief handoffs across four coastal and island countries. |
| <a href="extensions/air-force/air-force-map.svg"><img src="extensions/air-force/air-force-map.svg" alt="Nacre air force liaison locations by country" width="240"></a> | **[Air force](extensions/air-force/README.md)**<br>Air services and an army air wing, linked to the existing civil and military aviation records. |
| <a href="extensions/space-force/space-force-map.svg"><img src="extensions/space-force/space-force-map.svg" alt="Nacre space force liaison locations by country" width="240"></a> | **[Space force](extensions/space-force/README.md)**<br>Three models for space-service liaison, with links to Waymark timing and navigation monitors. |
| <a href="extensions/marines/marines-map.svg"><img src="extensions/marines/marines-map.svg" alt="Nacre marines liaison locations by country" width="240"></a> | **[Marines](extensions/marines/README.md)**<br>Marine contingents within three navies, with ship-to-shore relief and civil handoff links. |
| <a href="extensions/coast-guard/coast-guard-map.svg"><img src="extensions/coast-guard/coast-guard-map.svg" alt="Nacre coast guard liaison locations by country" width="240"></a> | **[Coast guard](extensions/coast-guard/README.md)**<br>Military and civilian coast guard models, with rescue, safety, and port reception links. |
| <a href="extensions/arms-manufacturers/arms-manufacturers-map.svg"><img src="extensions/arms-manufacturers/arms-manufacturers-map.svg" alt="Nacre directory of nine facilities by operator" width="240"></a> | **[Arms manufacturers](extensions/arms-manufacturers/README.md)**<br>Three fictional manufacturers, nine facilities and an exercise about distinguishing a site’s owner, operator and host. |
| <a href="extensions/nuclear-arsenals/nuclear-arsenals-map.svg"><img src="extensions/nuclear-arsenals/nuclear-arsenals-map.svg" alt="Nacre map of national declaration status and published figures" width="240"></a> | **[Nuclear arsenal declarations](extensions/nuclear-arsenals/README.md)**<br>Ten fictional country records, an almanac index and a reporting exercise about the difference between zero and missing data. |
| <a href="extensions/seismic/seismic-map.svg"><img src="extensions/seismic/seismic-map.svg" alt="Nacre map showing onshore and offshore faults, monitoring sites, Mount Vireth, and a simulated epicenter" width="240"></a> | **[Seismic hazards](extensions/seismic/README.md)**<br>Onshore and offshore faults, seven monitoring sites, Mount Vireth, and a coastal earthquake exercise. |

## Who uses the Synthetic Exercise World Format?

The **MISP Book** adapts the Army extension’s [Supplies at Basin Junction](extensions/army/README.md#exercise-case--supplies-at-basin-junction) scenario in [Working with Intelligence Reports (INTREP)](https://www.circl.lu/doc/misp/intrep/). The chapter includes a downloadable MISP event for consignment BJ-17.

### Community integrations

- [MISP Galaxy](https://github.com/MISP/misp-galaxy/blob/main/clusters/exercise-world.json) publishes Nacre’s countries, companies and threat actors as the `exercise-world` cluster collection.
- [MISP Objects](https://github.com/MISP/misp-objects/blob/main/relationships/README.md#infrastructure-and-exercise-relationships) includes relationship names from Nacre, such as `delivers-to` for a supply route and its destination depot.
- [Range42](https://github.com/range42) is integrating Nacre into its open-source cyber range. The proposed [catalog update](https://github.com/range42/range42-catalog/pull/211) packages the Galaxy for MISP labs, and the [playbook update](https://github.com/range42/range42-playbooks/pull/151) links sample events to Nacre entities.

## HTML and PDF documentation

[Read the searchable Quarto book](https://misp.github.io/Synthetic-Exercise-World-Format/) or [download the PDF](https://misp.github.io/Synthetic-Exercise-World-Format/synthetic-exercise-world.pdf). Both editions explain [why we use a synthetic world](why-nacre/README.md) and include the atlas, exercises, relationship and extension guides, and [acknowledgements](acknowledgements/README.md).

The PDF, web chapters and published interactive tools show the same generation date in their footers. The build records the UTC date once at startup.

### Build locally

To build both formats locally, install Python 3.9 or later and Quarto 1.9.38, then run these commands from the repository root.

```sh
python3 scripts/build_pdf.py --site
python3 -m http.server --directory _site
```

Open `http://localhost:8000/` to browse the HTML book. The site includes a copy of `_book/synthetic-exercise-world.pdf`. To build only the PDF, run `python3 scripts/build_pdf.py`.

### Publish to GitHub Pages

The [documentation workflow](https://github.com/MISP/Synthetic-Exercise-World-Format/actions/workflows/documentation-pdf.yml) builds both formats on pull requests and publishes from `main` to GitHub Pages. Each build uploads the PDF as `synthetic-exercise-world-pdf` and the complete site as `github-pages`.

**Publishing setup.** In [Settings → Pages](https://github.com/MISP/Synthetic-Exercise-World-Format/settings/pages), under **Build and deployment**, set **Source** to **GitHub Actions**. Selecting **Deploy from a branch** also starts GitHub’s built-in `pages build and deployment` workflow. Its Jekyll output can replace the Quarto book and PDF.

If both workflows ran for the same commit, check the Quarto workflow’s `deploy` job. If its live site and PDF checks passed and the book is current, no retry is needed. To restore the book after correcting the source, run **Build Quarto HTML and PDF documentation** on `main` from the Actions tab.

### Templates and credits

Both formats use the MISP logo and templates from the same pinned revision of [MISP Book](https://github.com/MISP/misp-book/tree/b675fdc9e3926490bd104a3280e2344c10269b8f). The HTML book uses its [light and dark themes](https://github.com/MISP/misp-book/blob/b675fdc9e3926490bd104a3280e2344c10269b8f/assets/misp.scss) with a homepage adapted for Synthetic Exercise World. The PDF uses its [Typst layout](https://github.com/MISP/misp-book/tree/b675fdc9e3926490bd104a3280e2344c10269b8f/assets/pdf) with an adapted cover and running text. The templates are credited to the MISP Book contributors under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The fonts use the SIL Open Font License 1.1.

## Contributing

[Open an issue](https://github.com/MISP/Synthetic-Exercise-World-Format/issues) to propose a change or submit a [pull request](https://github.com/MISP/Synthetic-Exercise-World-Format/pulls) with new entities, metadata improvements, maps, diagrams or documentation.

## License

Synthetic Exercise World is licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

You may share and adapt the material for any purpose, including commercial use, provided that you give appropriate credit, link to the license and indicate whether you made changes.

**Suggested attribution**

> Synthetic Exercise World — licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The MISP screenshots reproduced in the exercise guide are licensed under CC BY-SA 4.0. [Screenshot provenance](misp-exercise/README.md#screenshot-provenance)

All countries, companies, sectors, and threat actors described in this project are fictional and intended for neutral CTI exercises, documentation, testing, and training.
