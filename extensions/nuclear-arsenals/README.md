# Nuclear arsenal declarations of Nacre

The first *Nacre Almanac* asked each of the ten fictional countries for the total number of nuclear weapons it declared. Eight supplied a number, including five that reported zero. Soreth withheld its figure and Quenari sent no return. The eight published figures add up to **180**. The worldwide total is unknown.

[![Nacre country map and directory showing eight published figures, one withheld figure and one missing return](nuclear-arsenals-map.svg)](nuclear-arsenals-map.svg)

## National declarations

Each row describes what the editors could publish when the edition closed. The figures are fictional statements by the countries. The editors have no independent inventory.

| ID | Country | Reporting status | Declared total |
|---|---|---|---:|
| 01 | Asterin Union | Published | 120 |
| 02 | Brinax Collective | Published | 0 |
| 03 | Caelum Protectorate | Published | 0 |
| 04 | Ilyndor | Published | 0 |
| 05 | Neruva Federation | Published | 0 |
| 06 | Orinthia | Published | 0 |
| 07 | Quenari League | No return | — |
| 08 | Soreth Dominion | Withheld | — |
| 09 | Thyros Commonwealth | Published | 15 |
| 10 | Velkar Republic | Published | 45 |

The map uses the ten [atlas country boundaries](../../geography/README.md). Numbers identify directory rows. Each row uses the corresponding [country flag](../country-flags/README.md#misp-galaxy). The [Veyra collection](../../README.md#veyra--the-world-beneath-nacre) describes a separate underground society outside this ten-country survey.

## Exercise case · Correct the almanac

A partner republishes the table under the headline “Nacre reports 180 across ten countries”. Their spreadsheet filled both empty cells with zero. Their indexer also tagged every subject in the almanac as part of the survey.

**Participant task.** Rebuild the table from the edition’s `lists-declaration` links. Match the countries by UUID, identify which rows lost information and send a corrected caption to the partner. Check whether the Nethavell Cycle entry belongs in the survey.

**Facilitator check.** Keep five explicit zeroes. Restore row 08 to `withheld` and row 07 to `no-return`. Neither supplies a number. A corrected caption can read “Eight of ten countries published figures totalling 180.” Nethavell Cycle appears in the general index only.

## MISP Galaxy

Load the base Galaxy and its [pinned country records](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json), country flags and the collections in the index below. Import the [Galaxy definition](galaxies/exercise-world-nuclear-arsenals.json) and [cluster collection](clusters/exercise-world-nuclear-arsenals.json) under type `exercise-world-nuclear-arsenals`.

Each `nuclear-arsenal-declaration` records a country and edition. Only records with `meta.reporting-status = ["published"]` carry `meta.declared-total`, a single nonnegative integer stored as a string in an array. An explicit zero is `["0"]`. Omit the field for both other statuses. Each `geographic-feature-id` reuses a country polygon in `nacre-atlas-v2`.

| Relationship | Source | Destination |
|---|---|---|
| `profiles-country` | Declaration | Base country UUID |
| `illustrated-by` | Declaration | Flag for the same country |
| `lists-declaration` | Almanac edition | Country row in the survey |
| `has-index-entry` | Almanac edition | Subject from another section of the book |

## General index

The `almanac-edition` record lists one example from each remaining extension. These editorial links mean only that two subjects appear in the same publication. They imply no affiliation, supply relationship or responsibility for a declaration. Filter the [relationship explorer](../../relationships/explorer.html) by role to keep the index separate from the survey.

| Section | Indexed subject |
|---|---|
| [Agriculture and food production](../agriculture/README.md#misp-galaxy) | Sunbend Orchards |
| [Air force](../air-force/README.md#misp-galaxy) | Orinthia Air Rescue Service |
| [Army](../army/README.md#misp-galaxy) | Ilyndor Territorial Reserve |
| [Arms manufacturers](../arms-manufacturers/README.md#misp-galaxy) | Copperleaf Archive |
| [Attribution assessments](../attribution-assessments/README.md#misp-galaxy) | AA-0001-1 · Provisional · Computer order reconciliation paused |
| [Civil aviation](../aviation/README.md#misp-galaxy) | Delta Gateway |
| [Campaigns](../campaigns/README.md#misp-galaxy) | NC-01 · Slate Almanac |
| [Chemical industry](../chemical-industry/README.md#misp-galaxy) | Delta Polymer Works |
| [Civil and humanitarian services](../civil-humanitarian/README.md#misp-galaxy) | Orchard Learning Center |
| [Coast guard](../coast-guard/README.md#misp-galaxy) | Soreth Polar Coast Guard |
| [Communities](../communities/README.md#misp-galaxy) | Nethavell Cycle |
| [Criminal groups](../criminal-groups/README.md#misp-galaxy) | CG-01 · Copper Loom Circle |
| [Cryptocurrencies](../cryptocurrencies/README.md#misp-galaxy) | CC-01 · Shoreglass |
| [CTI providers and intelligence reports](../cti-reports/README.md#misp-galaxy) | CP-01 · Harborlight Desk |
| [Cyber incidents](../cyber-incidents/README.md#misp-galaxy) | INC-2025-0001 · Computer order reconciliation paused |
| [Data centers](../datacenters/README.md#misp-galaxy) | NeutralGrid Colocation |
| [Electricity](../electricity/README.md#misp-galaxy) | Northwind Farms |
| [Financial institutions](../financial-institutions/README.md#misp-galaxy) | BK-05 · HelixCore Bank |
| [Illicit drug production](../illicit-drugs/README.md#misp-galaxy) | Ilyndor case IP02 |
| [Judicial proceedings](../judicial-proceedings/README.md#misp-galaxy) | JP-01 · Glass Ledger |
| [Law enforcement and FIUs](../law-enforcement/README.md#misp-galaxy) | FIU-10 · Quenari Financial Intelligence Unit |
| [Licit drug production](../licit-drugs/README.md#misp-galaxy) | Tidewell Medicines |
| [Malware families and tools](../malware-tools/README.md#misp-galaxy) | MF01 · Vellum Tide |
| [Marines](../marines/README.md#misp-galaxy) | Delta Marines Detachment |
| [Media](../media/README.md#misp-galaxy) | MO-01 · Equator Wire |
| [Microelectronics and computer manufacturing](../microelectronics/README.md#misp-galaxy) | Lantern W4 workstation |
| [Military aviation](../military-aviation/README.md#misp-galaxy) | Sound Stores Service |
| [Navy](../navy/README.md#misp-galaxy) | Orinthia Sound Navy |
| [Oil refining](../oil-refining/README.md#misp-galaxy) | Brinax Collective petroleum profile |
| [Response teams and sharing communities](../response-teams/README.md#misp-galaxy) | CE-01 · Asterin CERT |
| [Satellite communications](../satellite-communications/README.md#misp-galaxy) | Arc MEO Backhaul |
| [Satellite navigation](../satellite-navigation/README.md#misp-galaxy) | Waymark Navigation Service |
| [Seismic hazards](../seismic/README.md#misp-galaxy) | Mount Vireth |
| [Social media](../social-media/README.md#misp-galaxy) | SP-01 · Tidefolio |
| [Social posts](../social-posts/README.md#misp-galaxy) | PN-01 · Missing interview |
| [Space force](../space-force/README.md#misp-galaxy) | Velkar Orbital Liaison Office |
| [Telecommunications](../telecom/README.md#misp-galaxy) | BlueBridge Networks |
| [Threat actors](../threat-actors/README.md#misp-galaxy) | TA-700 Obsidian Jackal · exercise profile |
| [Transport](../transport/README.md#misp-galaxy) | Brinax Island Ferry |
| [Vulnerabilities](../vulnerabilities/README.md#misp-galaxy) | GCVE-65534-2025-00001 · Reedcut Archive |
| [Water supply](../water-supply/README.md#misp-galaxy) | Quenari Water District |

The map adapts the Nacre atlas and the flag artwork under [CC BY 4.0](../../LICENSE).
