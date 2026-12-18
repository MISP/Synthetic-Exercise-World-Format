# Nacre threat actors, targets and ATT&CK techniques

[Compare actors and export a CSV](../../relationships/compare.html) · [Compare targets](../../relationships/compare.html?view=targets) · [Explore Galaxy links](../../relationships/explorer.html?extension=threat-actors)

Two actors share the name **Obsidian Jackal**. TA-700 and TA-710 share four technique IDs, but TA-700 shares five with TA-708 Sable Hydra. An analyst who starts with the codename may overlook a closer match.

[![Pairwise counts of exact ATT&CK IDs shared by the 20 Nacre actors](../../relationships/actor-overlap.svg)](../../relationships/actor-overlap.svg)

The base world supplies the 20 identities, origins, motivations and sophistication levels. It records targets and countries of operation without assigning ATT&CK techniques. This extension adds **140 fictional assignments** drawn from 35 MITRE ATT&CK® Enterprise techniques and sub-techniques. The selections give every actor six shared IDs and one unique ID. They describe the complete exercise roster for this edition. They make no claims about real groups or the attribution of existing Nacre incidents.

The [campaign timeline](../../relationships/campaigns.html) splits each actor’s assignments into two fictional reporting windows. Use the [campaign register](../campaigns/README.md#campaign-register) to check which clues belong to the same report.

The [software matrix](../../relationships/campaigns.html?view=software) shows which campaigns report the same [malware families and tools](../malware-tools/README.md) across actor profiles.

Each profile has six [incident assessments](../cyber-incidents/README.md). Filter the [incident timeline](../../relationships/incidents.html) by actor to compare impact severity with attribution confidence.

The [vulnerability register](../../relationships/vulnerabilities.html) lets you compare the actor profiles named in the incidents behind each [GCVE advisory](../vulnerabilities/README.md). Keep the confidence and investigation status of each report with its attribution.

The [CTI report matrix](../../relationships/reports.html) groups [published claims](../cti-reports/README.md) by named actor. Verify the actor UUID against the cited incident before treating a mention as an attribution.

Use the [attribution history](../../relationships/attribution.html) to compare [competing actor assessments](../attribution-assessments/README.md) that cite the same incident.

## Targeted extensions

[Open the interactive target matrix](../../relationships/compare.html?view=targets). Each profile names ten records across its two campaigns, including one government record, one financial institution and two DNS records. Across 30 extensions, **114 records are unique to one actor** and **42 are shared**. The 200 assignments are fictional. They describe the subject of an exercise report. They establish neither an incident nor the use of a particular technique against a target.

[![Target matrix for TA-700 through TA-719 showing unique and shared records in 30 extensions](../../relationships/actor-targets.svg)](../../relationships/actor-targets.svg)

A column represents one actor. Each letter represents one record in the extension named on that row. **U** means only this actor names that record. **S** means at least two actors name the same UUID. For example, TA-706 and TA-716 both name microelectronics records, but they name different manufacturers. Both name the same data center, Corridor Exchange Hall. Blank cells mean the roster makes no assignment.

The pinned base world already gives each actor three company targets. Those relationships remain on the original actor. The extension adds independent `targets` links to specific exercise records. Ownership, operation and proximity never create a link automatically. For example, the telecom record for BlueBridge Networks has its own UUID, distinct from the base company with that name.

The [social media exercise](../social-media/README.md) adds four incoming account attributions. Compare TA-709 and TA-719 in the [account review](../../relationships/social.html?case=SR-09) to see why a shared codename cannot identify a profile. These findings leave the existing target assignments unchanged.

**DNS exercise.** Select the DNS row for TA-701 and TA-711. Both profiles name RI-01, the Pearl instance at Basin. The second campaign for TA-701 names the HelixCore Bank service, while TA-711 names its parent zone. A shared facility and a shared DNS dependency can explain overlapping evidence. What would distinguish the two reporting windows?

### Target register

The numbers in parentheses are TA numbers. Follow an extension name to load its Galaxy records. This register covers all extension targets. Each link count applies to the records on that row.

| Extension | Links | Record and actor numbers |
|---|---:|---|
| [Agriculture](../agriculture/README.md#misp-galaxy) | 4 | Aurora Cold Store (708, 718) · Frostleaf Packing Hall (708) · Longlight Glasshouses (718) |
| [Air force](../air-force/README.md#misp-galaxy) | 2 | Caelum Air Service (711) · Copper Coast Air Service (717) |
| [Arms manufacturers](../arms-manufacturers/README.md#misp-galaxy) | 4 | Cindrel Industries (707) · Glassfold Works (713) · Tavren Manufacturing (705, 716) |
| [Army](../army/README.md#misp-galaxy) | 3 | Ilyndor Territorial Reserve (706) · Thyros Field Service (715) · Velkar Land Service (701) |
| [Aviation](../aviation/README.md#misp-galaxy) | 7 | Basin Airport (711) · Delta Gateway (704, 714) · Equator Airport (719) · Northreach Airport (710) · Sound Airport (702) · Steppe Airport (715) |
| [Chemical industry](../chemical-industry/README.md#misp-galaxy) | 3 | Brinax Coatings (707) · Corridor Film Works (706) · Polar Service Oils (708) |
| [Civil and humanitarian](../civil-humanitarian/README.md#misp-galaxy) | 4 | Orchard Learning Center (709) · Quenari Relief Store (719) · Sound Community Hospital (702, 712) |
| [Coast guard](../coast-guard/README.md#misp-galaxy) | 1 | Brinax Maritime Safety Guard (707) |
| [Data centers](../datacenters/README.md#misp-galaxy) | 15 | Basin Compute Campus (701, 711) · Corridor Exchange Hall (706, 716) · Delta Cloud Campus (704) · Equator Media Vault (709, 719) · Plateau Colocation (703, 713) · Sound Research Vault (702, 712) · Steppe Edge Room (705, 715) · Tideport Colocation (707, 717) |
| [DNS](../dns/README.md) | 12 | DN-01-B (700) · DN-01-G (700) · DN-04-G (702, 712) · DN-05-B (701) · DN-06-B (715) · DN-07-B (706) · DN-07-G (716) · DN-08-G (714) · DN-09-B (717) · DN-09-G (707) · DN-10-G (709) |
| [DNS](../dns/README.md) | 1 | DT-01 (710) |
| [DNS](../dns/README.md) | 3 | DZ-02 (718) · DZ-03 (713) · DZ-05 (711) |
| [DNS](../dns/README.md) | 3 | LM-02 (708) · LM-06 (705, 715) |
| [DNS](../dns/README.md) | 2 | NR-01 (710) · NR-02 (718) |
| [DNS](../dns/README.md) | 2 | NS-03-B (713) · NS-09-B (707) |
| [DNS](../dns/README.md) | 5 | RC-02 (708) · RC-03 (703) · RC-06 (705) · RC-08 (714) · RC-10 (719) |
| [DNS](../dns/README.md) | 12 | RI-01 (701, 711) · RI-02 (704) · RI-03 (703) · RI-04 (717) · RI-05 (706, 716) · RI-06 (702, 712) · RI-07 (709, 719) · RI-08 (704) |
| [Electricity](../electricity/README.md#misp-galaxy) | 2 | Northwind Farms (700, 710) |
| [Financial institutions](../financial-institutions/README.md#misp-galaxy) | 6 | Asterin Financial Authority (700) · Brinax Financial Authority (707) · Caelum Financial Authority (703) · Estuary Switch (714) · HelixForge Settlement (711) · Neruva Financial Authority (704) |
| [Financial institutions](../financial-institutions/README.md#misp-galaxy) | 9 | North Gate Bank (710) · Orchard Bank (709, 719) · Orinthia Financial Authority (702) · Plateau Custody Bank (713) · RidgePay (706, 708, 716) · Soreth Financial Authority (718) |
| [Financial institutions](../financial-institutions/README.md#misp-galaxy) | 5 | Sound Bank (712) · Steppe Credit Bank (715) · Thyros Financial Authority (705) · Tideport Savings (717) · Velkar Financial Authority (701) |
| [Government](../government/README.md#misp-galaxy) | 8 | Asterin Ministry of Union Services (700, 710) · Brinax Ministry of Cooperative Services (717) · Caelum Ministry of Plateau Administration (703, 713) · Corridor Connect (716) · Delta Gateway Services (704) · Ilyndor Ministry of Municipal Affairs (706) |
| [Government](../government/README.md#misp-galaxy) | 7 | Neruva Federal Ministry of Public Administration (714) · Orinthia Ministry of Island Affairs (702, 712) · Quenari League Ministry of Civic Administration (719) · Quenari Prime Municipal Office (709) · Soreth Dominion Ministry of Local Affairs (708) · Soreth Prime Municipal Office (718) |
| [Government](../government/README.md#misp-galaxy) | 5 | Thyros Commonwealth Ministry of Public Services (705, 715) · Tidefront Online (707) · Velkar Ministry of Civic Affairs (701, 711) |
| [Intelligence organisations](../intelligence-organisations/README.md#misp-galaxy) | 5 | Northern Defence Analysis Office (710) · Northern Fleet Intelligence Desk (708) · Plateau Information Office (703, 713) · Polar Civil Assessment Service (718) |
| [Licit drug production](../licit-drugs/README.md#misp-galaxy) | 2 | Aster Bay Therapeutics (702) · Tidewell Medicines (717) |
| [Marines](../marines/README.md#misp-galaxy) | 1 | Sound Marines Group (702) |
| [Media](../media/README.md#misp-galaxy) | 6 | Breakwater Studios (707, 717) · Delta Dispatch (714) · Island Record (702) · Sound House Media (712) · Southlight TV (709) |
| [Microelectronics](../microelectronics/README.md#misp-galaxy) | 5 | Arbor Power Works (701) · Beacon Systems (716) · Crest Wafer Works (713) · Lantern Systems (706) · Mesa Semiconductor (703) |
| [Military aviation](../military-aviation/README.md#misp-galaxy) | 1 | High Mesa Air Base (703) |
| [Navy](../navy/README.md#misp-galaxy) | 2 | Neruva Delta Navy (704) · Soreth Northern Fleet (718) |
| [Oil refining](../oil-refining/README.md#misp-galaxy) | 2 | Basin Refinery (711) · Northhaven Refinery (700) |
| [Response teams](../response-teams/README.md#misp-galaxy) | 8 | Computing CSIRT (701, 706) · Connectivity CSIRT (711) · Supply ISAC (708) · Transit ISAC (700, 715) · Utilities CSIRT (700, 716) |
| [Satellite communications](../satellite-communications/README.md#misp-galaxy) | 3 | Anchor GEO VSAT (710) · Caelum MEO Gateway (703) · Swift LEO Mesh (713) |
| [Satellite navigation](../satellite-navigation/README.md#misp-galaxy) | 3 | Waymark Navigation Service (705, 714, 717) |
| [Seismic monitoring](../seismic/README.md#misp-galaxy) | 2 | Delta Shelf Seismometer (714) · Sound Harbor Tide Gauge (712) |
| [Social media](../social-media/README.md#misp-galaxy) | 4 | Inkrelay (704) · LumaLoop (709) · Reedcast (719) · Tidefolio (719) |
| [Space force](../space-force/README.md#misp-galaxy) | 2 | Asterin Orbital Service (705, 710) |
| [Telecommunications](../telecom/README.md#misp-galaxy) | 11 | BasinLink (701, 711) · BlueBridge Networks (703, 713) · DeltaReach (704, 714) · Equator Air (709, 719) · Northspan Fiber (700) · Polar Relay (718) · SteppeWave (705) |
| [Transport](../transport/README.md#misp-galaxy) | 15 | Basin Junction (701) · Coast Terminal (707, 717) · Corridor Interchange (706, 716) · Delta Port (704, 715) · North Gate Terminal (700, 710) · North Quay (708, 718) · Orchard Market Terminal (709) · Sound Harbor (712) · Steppe Yard (705, 715) |
| [Water supply](../water-supply/README.md#misp-galaxy) | 3 | Ilyndor Water District (716) · Neruva Water District (714) · Orinthia Water District (712) |

### Exercise case · A shared name at the cold store

An exercise report names Aurora Cold Store and “Sable Hydra”. A second report assigns T1025 to the same case. A third names Longlight Glasshouses.

**Participant task.** Open **Targets** and tick Aurora Cold Store. Switch to **Techniques** and tick T1025. Return to **Targets** and add Longlight Glasshouses. Record the candidates at each stage. Decide whether the reports belong together.

**Facilitator check.** Aurora Cold Store matches TA-708 and TA-718. T1025 leaves TA-708. Only TA-718 names Longlight Glasshouses, so no profile fits all three clues. Ask for corroboration before combining the reports. The shared codename and common sector cannot establish attribution.

## Choose clues for an exercise

1. Open the [comparison tool](../../relationships/compare.html). Choose **Clear**, then select two or more actors by TA number. Use **Every selected actor** to find common clues.
2. Switch to **Unique in Nacre** for clues assigned to exactly one of the 20 profiles. **Shared in Nacre** finds clues with at least two profiles worldwide, even when only one matching actor is selected.
3. Tick technique IDs. The candidate list shows every actor matching **all** ticked clues. Changing filters keeps the clues. Use **Clear clues** to start a new case.
4. Choose **Download CSV** for a facilitator key. It contains every actor assignment for the visible techniques, including unselected actors. The selected actor and clue flags identify your choices. With all actors and techniques visible the file contains 140 data rows.

In **Targets**, select a filled matrix cell to filter by actor and extension. Choose **All** to restore the full actor roster and extension list. The filters apply to exact target records. **Every selected actor** lists records common to all selected profiles. The clues stay active when you switch views. The target CSV includes the extension type, record UUID and actor name for each assignment. The unfiltered target export contains 200 rows.

The comparison uses exact IDs. Sibling sub-techniques count separately. A parent ID is never inferred. Missing assignments mean only that the exercise profile omits the technique.

## Complete actor register

Each ID in the last column appears once across the whole roster. The middle column lists all other IDs assigned to that actor.

| Base actor | Shared technique IDs | Unique ID |
|---|---|---|
| TA-700 Obsidian Jackal | T1005, T1039, T1113, T1560.001, T1566.001, T1656 | T1114.001 |
| TA-701 Silver Mantis | T1489, T1491.002, T1531, T1565.001, T1566.002, T1656 | T1657 |
| TA-702 Crimson Rook | T1113, T1489, T1491.001, T1491.002, T1566.003, T1656 | T1498 |
| TA-703 Violet Hydra | T1005, T1039, T1119, T1530, T1560.001, T1566.002 | T1213.003 |
| TA-704 Amber Drift | T1113, T1491.002, T1565.001, T1566.002, T1566.003, T1656 | T1213.005 |
| TA-705 Cobalt Jackal | T1005, T1113, T1119, T1530, T1560.001, T1566.001 | T1123 |
| TA-706 Onyx Mantis | T1489, T1491.001, T1531, T1565.001, T1566.001, T1656 | T1529 |
| TA-707 Ivory Rook | T1489, T1491.002, T1531, T1566.002, T1566.003, T1656 | T1499 |
| TA-708 Sable Hydra | T1005, T1039, T1113, T1119, T1560.001, T1566.001 | T1025 |
| TA-709 Copper Drift | T1491.001, T1491.002, T1530, T1565.001, T1566.003, T1656 | T1565.002 |
| TA-710 Obsidian Jackal | T1039, T1119, T1530, T1560.001, T1566.001, T1656 | T1114.002 |
| TA-711 Silver Mantis | T1119, T1489, T1530, T1531, T1565.001, T1566.001 | T1496.001 |
| TA-712 Crimson Rook | T1491.001, T1491.002, T1531, T1565.001, T1566.003, T1656 | T1667 |
| TA-713 Violet Hydra | T1039, T1113, T1119, T1530, T1560.001, T1566.001 | T1213.001 |
| TA-714 Amber Drift | T1113, T1491.002, T1531, T1565.001, T1566.003, T1656 | T1566.004 |
| TA-715 Cobalt Jackal | T1005, T1113, T1119, T1530, T1566.002, T1656 | T1125 |
| TA-716 Onyx Mantis | T1489, T1491.001, T1530, T1531, T1565.001, T1566.002 | T1496.002 |
| TA-717 Ivory Rook | T1113, T1489, T1491.001, T1491.002, T1566.002, T1566.003 | T1565.003 |
| TA-718 Sable Hydra | T1005, T1039, T1119, T1530, T1560.001, T1566.003 | T1213.006 |
| TA-719 Copper Drift | T1119, T1491.002, T1565.001, T1566.002, T1566.003, T1656 | T1213.004 |

## Technique index

Use the numbers in the last column with the TA prefix. For instance, 700 means TA-700.

| ATT&CK ID | Catalogue name | Actor numbers |
|---|---|---|
| T1005 | Data from Local System | 700, 703, 705, 708, 715, 718 |
| T1025 | Data from Removable Media | 708 |
| T1039 | Data from Network Shared Drive | 700, 703, 708, 710, 713, 718 |
| T1113 | Screen Capture | 700, 702, 704, 705, 708, 713, 714, 715, 717 |
| T1114.001 | Local Email Collection | 700 |
| T1114.002 | Remote Email Collection | 710 |
| T1119 | Automated Collection | 703, 705, 708, 710, 711, 713, 715, 718, 719 |
| T1123 | Audio Capture | 705 |
| T1125 | Video Capture | 715 |
| T1213.001 | Confluence | 713 |
| T1213.003 | Code Repositories | 703 |
| T1213.004 | Customer Relationship Management Software | 719 |
| T1213.005 | Messaging Applications | 704 |
| T1213.006 | Databases | 718 |
| T1489 | Service Stop | 701, 702, 706, 707, 711, 716, 717 |
| T1491.001 | Internal Defacement | 702, 706, 709, 712, 716, 717 |
| T1491.002 | External Defacement | 701, 702, 704, 707, 709, 712, 714, 717, 719 |
| T1496.001 | Compute Hijacking | 711 |
| T1496.002 | Bandwidth Hijacking | 716 |
| T1498 | Network Denial of Service | 702 |
| T1499 | Endpoint Denial of Service | 707 |
| T1529 | System Shutdown/Reboot | 706 |
| T1530 | Data from Cloud Storage | 703, 705, 709, 710, 711, 713, 715, 716, 718 |
| T1531 | Account Access Removal | 701, 706, 707, 711, 712, 714, 716 |
| T1560.001 | Archive via Utility | 700, 703, 705, 708, 710, 713, 718 |
| T1565.001 | Stored Data Manipulation | 701, 704, 706, 709, 711, 712, 714, 716, 719 |
| T1565.002 | Transmitted Data Manipulation | 709 |
| T1565.003 | Runtime Data Manipulation | 717 |
| T1566.001 | Spearphishing Attachment | 700, 705, 706, 708, 710, 711, 713 |
| T1566.002 | Spearphishing Link | 701, 703, 704, 707, 715, 716, 717, 719 |
| T1566.003 | Spearphishing via Service | 702, 704, 707, 709, 712, 714, 717, 718, 719 |
| T1566.004 | Spearphishing Voice | 714 |
| T1656 | Impersonation | 700, 701, 702, 704, 706, 707, 709, 710, 712, 714, 715, 719 |
| T1657 | Financial Theft | 701 |
| T1667 | Email Bombing | 712 |

## Exercise case · Two Jackals

A partner asks whether the two observations **T1566.001** and **T1560.001** in the [invoice exercise](../../misp-exercise/invoice-investigation.md) confirm TA-700. Treat the next two rounds as new fictional reports for this exercise. Keep the original incident assessment separate.

**Participant task.** Record every matching profile. A second report adds T1039 and T1656. Revise the candidate list and explain why the codename alone cannot distinguish the remaining actors. A third report adds T1114.002. Write a one-sentence assessment that states what is still uncertain.

**Facilitator check.** The first pair matches TA-700, TA-705, TA-708, TA-710 and TA-713. The second report narrows the set to TA-700 and TA-710. Only TA-710 matches the third report in this edition. The analyst still needs independent evidence linking the reports to each other and to the actor. For a conflicting report, add T1114.001 as well. No profile matches all six IDs. Ask participants to review the grouping of reports before naming an actor.

The [criminal group register](../criminal-groups/README.md#group-register) distinguishes the two Silver Mantis, Onyx Mantis and Copper Drift profiles by their documented partners.

## MISP Galaxy

Load the [base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) and the [MITRE ATT&CK pattern collection](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/mitre-attack-pattern.json) from the same pinned MISP Galaxy revision. Import the [Galaxy definition](galaxies/exercise-world-threat-actors.json) and [cluster collection](clusters/exercise-world-threat-actors.json) under type `exercise-world-threat-actors`.

Version 4 keeps the 20 profile UUIDs, 140 technique links and 160 previous target links. It adds the 40 DNS assignments from [campaigns version 3](../campaigns/README.md#dns-observations). Load the collections in the [target register](#target-register) to resolve the new `targets` links. Each destination is a cluster value UUID in the named extension.

Each profile has a distinct UUID. Follow `models-role-of` to the original actor UUID for its existing `targets` and `operates-from` relationships. Each `uses` link points directly to a `mitre-attack-pattern` UUID. The profile’s `meta.technique-id` list mirrors those destinations by external ID. The `mapping-status` field marks every assignment as synthetic.

The [relationship guide](../../relationships/README.md#threat-actors) explains how to verify the two source collections and rebuild the comparison. Profiles have no physical coordinates. The matrix replaces a geographic map for this extension.

Technique names and identifiers come from [MITRE ATT&CK](https://attack.mitre.org/) via MISP Galaxy revision `779b780`. MITRE ATT&CK and ATT&CK are registered trademarks of The MITRE Corporation. See [MITRE’s terms of use](https://attack.mitre.org/resources/terms-of-use/).
