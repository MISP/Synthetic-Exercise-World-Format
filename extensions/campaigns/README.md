# Nacre threat actor campaigns

[Open the interactive timeline](../../relationships/campaigns.html) · [Explore campaign relationships](../../relationships/explorer.html?extension=campaigns)

Two reports name Northwind Farms and the codename Obsidian Jackal. The dates overlap and three ATT&CK IDs agree. Should the reports share a case file?

[![Reporting windows for two fictional campaigns per Nacre actor in 2025](../../relationships/campaigns.svg)](../../relationships/campaigns.svg)

This extension assigns **40 fictional campaigns** to the 20 [Nacre actor profiles](../threat-actors/README.md). Each campaign names two target records and four MITRE ATT&CK® techniques or sub-techniques. The dates, names and attributions belong to a fictional 2025 exercise calendar. They have no bearing on the attribution of other Nacre incidents.

## Read the timeline

Each row shows one actor. The first and last reported dates are inclusive. A bar spans the period between those reports. Activity on intervening days is unknown.

1. Select a bar or choose a record under **Matching campaigns**. The panel shows the actor, report summary, targets and technique IDs.
2. Select **Pin for comparison**, then choose another campaign. The comparison checks exact target and technique UUIDs and the overlap between reporting windows. You can change filters while keeping the first campaign pinned.
3. Filter by actor, target, technique, software, date or campaign name. All conditions must match one campaign. **Download CSV** exports one row per match with the source and destination UUIDs. **Reset** clears the filters and pin.

Open the [software matrix](../../relationships/campaigns.html?view=software) to compare [malware families and tools](../malware-tools/README.md) by campaign. Each software record links back to the reporting campaigns and their attributed profiles.

The [actor comparison](../../relationships/compare.html?view=targets) combines clues across an actor’s whole profile. The campaign view keeps separate reports apart. For example, TA-700 has both Northwind Farms and T1114.001 in its profile. NC-01 names the target and NC-21 lists the technique. Filtering for both together returns no campaign.

The [incident register](../../relationships/incidents.html) links [three fictional incidents](../cyber-incidents/README.md) to each campaign. Filter by campaign and compare occurrence and report dates.

Each campaign has a [CTI review](../cti-reports/README.md) covering all three cases. The [report matrix](../../relationships/reports.html) also preserves incorrect campaign assignments in some marketing briefs.

The [attribution assessments](../attribution-assessments/README.md) distinguish campaign disagreements from actor disagreements. Filter the [assessment history](../../relationships/attribution.html) by named campaign to inspect the competing claims.

## Campaign register

NC-01 through NC-20 cover the first half of the exercise year. NC-21 through NC-40 cover the second half. Each actor’s two campaigns together cover all four of its target records and all seven of its technique IDs. One technique recurs across the pair. The two sets of targets are disjoint.

The IDs in each row form an unordered set. A campaign record makes no assertion about which technique applies to which individual target. See the [technique index](../threat-actors/README.md#technique-index) for names.

### January to June

| Campaign | Actor | Dates (MM-DD) | Targets | ATT&CK IDs |
|---|---|---|---|---|
| NC-01 · Slate Almanac | TA-700 | 01-14 to 02-22 | Northwind Farms and Northhaven Refinery | T1005, T1039, T1560.001, T1656 |
| NC-02 · Blue Receipt | TA-701 | 03-20 to 05-04 | Basin Compute Campus and BasinLink | T1489, T1531, T1565.001, T1656 |
| NC-03 · Glass Petition | TA-702 | 02-02 to 03-10 | Sound Research Vault and Sound Community Hospital | T1113, T1491.001, T1491.002, T1656 |
| NC-04 · Pale Relay | TA-703 | 04-11 to 06-07 | BlueBridge Networks and Caelum MEO Gateway | T1005, T1119, T1530, T1566.002 |
| NC-05 · Delta Chorus | TA-704 | 01-10 to 02-28 | Delta Gateway and Delta Port | T1113, T1565.001, T1566.003, T1656 |
| NC-06 · Winter Ledger | TA-705 | 02-24 to 04-14 | Steppe Edge Room and Steppe Yard | T1005, T1113, T1530, T1566.001 |
| NC-07 · Bronze Balance | TA-706 | 03-03 to 04-28 | Corridor Exchange Hall and Lantern Systems | T1489, T1491.001, T1565.001, T1656 |
| NC-08 · Harbor Lantern | TA-707 | 05-08 to 06-22 | Coast Terminal and Brinax Maritime Safety Guard | T1489, T1491.002, T1566.002, T1656 |
| NC-09 · Frost Ledger | TA-708 | 02-10 to 03-26 | Frostleaf Packing Hall and Aurora Cold Store | T1005, T1113, T1119, T1566.001 |
| NC-10 · Orchard Echo | TA-709 | 01-07 to 02-17 | Equator Media Vault and Equator Air | T1491.001, T1530, T1566.003, T1656 |
| NC-11 · North Window | TA-710 | 02-06 to 03-18 | Northwind Farms and Northreach Airport | T1039, T1119, T1560.001, T1656 |
| NC-12 · Basin Ledger | TA-711 | 04-14 to 05-31 | Basin Compute Campus and BasinLink | T1119, T1530, T1531, T1566.001 |
| NC-13 · Island Banner | TA-712 | 02-14 to 04-06 | Sound Research Vault and Sound Community Hospital | T1491.001, T1491.002, T1565.001, T1656 |
| NC-14 · Cloud Loom | TA-713 | 01-19 to 03-01 | BlueBridge Networks and Swift LEO Mesh | T1039, T1119, T1530, T1566.001 |
| NC-15 · April Dispatch | TA-714 | 03-12 to 04-20 | Delta Gateway and DeltaReach | T1113, T1531, T1566.003, T1656 |
| NC-16 · Grass Calendar | TA-715 | 03-21 to 05-26 | Steppe Edge Room and Steppe Yard | T1005, T1113, T1530, T1656 |
| NC-17 · Violet Tally | TA-716 | 01-04 to 02-12 | Corridor Exchange Hall and Beacon Systems | T1489, T1530, T1565.001, T1566.002 |
| NC-18 · Tidal Ribbon | TA-717 | 04-26 to 06-16 | Tideport Colocation and Coast Terminal | T1113, T1489, T1491.002, T1566.003 |
| NC-19 · Snow Glass | TA-718 | 02-20 to 04-12 | Aurora Cold Store and Longlight Glasshouses | T1005, T1119, T1530, T1566.003 |
| NC-20 · Equator Edition | TA-719 | 05-01 to 06-13 | Equator Media Vault and Equator Air | T1119, T1565.001, T1566.003, T1656 |

### July to December

| Campaign | Actor | Dates (MM-DD) | Targets | ATT&CK IDs |
|---|---|---|---|---|
| NC-21 · Quiet Turnstile | TA-700 | 08-12 to 09-25 | Northspan Fiber and North Gate Terminal | T1039, T1113, T1114.001, T1566.001 |
| NC-22 · Copper Fare | TA-701 | 10-03 to 11-22 | Basin Junction and Arbor Power Works | T1491.002, T1531, T1566.002, T1657 |
| NC-23 · Amber Passage | TA-702 | 07-15 to 08-09 | Aster Bay Therapeutics and Sound Airport | T1489, T1491.002, T1498, T1566.003 |
| NC-24 · Folded Silicon | TA-703 | 09-08 to 10-22 | Plateau Colocation and Mesa Semiconductor | T1039, T1119, T1213.003, T1560.001 |
| NC-25 · Paper Kite | TA-704 | 07-25 to 09-05 | Delta Cloud Campus and DeltaReach | T1213.005, T1491.002, T1566.002, T1656 |
| NC-26 · Far Meridian | TA-705 | 10-14 to 12-02 | SteppeWave and Waymark Navigation Service | T1005, T1119, T1123, T1560.001 |
| NC-27 · Linen Mark | TA-706 | 08-04 to 09-26 | Corridor Interchange and Corridor Film Works | T1489, T1529, T1531, T1566.001 |
| NC-28 · Salt Print | TA-707 | 11-06 to 12-18 | Tideport Colocation and Brinax Coatings | T1491.002, T1499, T1531, T1566.003 |
| NC-29 · White Parcel | TA-708 | 08-09 to 09-19 | North Quay and Polar Service Oils | T1025, T1039, T1119, T1560.001 |
| NC-30 · Green Poster | TA-709 | 09-13 to 11-04 | Orchard Learning Center and Orchard Market Terminal | T1491.002, T1565.001, T1565.002, T1656 |
| NC-31 · Still Orbit | TA-710 | 10-05 to 11-18 | North Gate Terminal and Anchor GEO VSAT | T1039, T1114.002, T1530, T1566.001 |
| NC-32 · Apron Stamp | TA-711 | 07-12 to 08-28 | Basin Airport and Basin Refinery | T1489, T1496.001, T1531, T1565.001 |
| NC-33 · Rain Signal | TA-712 | 09-21 to 11-11 | Sound Harbor and Orinthia Water District | T1491.001, T1531, T1566.003, T1667 |
| NC-34 · Mesa Folio | TA-713 | 07-04 to 08-12 | Plateau Colocation and Crest Wafer Works | T1113, T1213.001, T1530, T1560.001 |
| NC-35 · Silver Rain | TA-714 | 10-19 to 12-08 | Waymark Navigation Service and Neruva Water District | T1491.002, T1565.001, T1566.003, T1566.004 |
| NC-36 · Twin Manifest | TA-715 | 08-02 to 09-15 | Steppe Airport and Delta Port | T1113, T1119, T1125, T1566.002 |
| NC-37 · Blue Meter | TA-716 | 07-10 to 08-29 | Corridor Interchange and Ilyndor Water District | T1491.001, T1496.002, T1531, T1565.001 |
| NC-38 · Round Compass | TA-717 | 09-24 to 11-16 | Tidewell Medicines and Waymark Navigation Service | T1489, T1491.001, T1565.003, T1566.002 |
| NC-39 · Polar Margin | TA-718 | 10-22 to 12-05 | North Quay and Polar Relay | T1039, T1119, T1213.006, T1560.001 |
| NC-40 · Citrus Press | TA-719 | 07-21 to 09-06 | Equator Airport and Quenari Relief Store | T1213.004, T1491.002, T1566.002, T1656 |

## Exercise case · Two reports from Northwind

An analyst proposes merging Slate Almanac and North Window. The reports share the same codename, mention Northwind Farms and include T1039. A partner later supplies a report dated 23 February.

**Participant task.** Pin NC-01 and compare NC-11. List the shared clues and the differences. Filter by Northwind Farms on 22 February and again on 23 February. Write a short assessment of what the date change establishes.

**Facilitator check.** The reports overlap from 6 to 22 February inclusive. Both list Northwind Farms, T1039, T1560.001 and T1656. NC-01 attributes the report to TA-700 and also names Northhaven Refinery. NC-11 names TA-710 and Northreach Airport. Both windows include 22 February. Only NC-11 includes 23 February. Keep separate case files and record the overlap. The date alone cannot attribute a new report to TA-710.

## MISP Galaxy

Load the [threat actor extension](../threat-actors/README.md#misp-galaxy) version 2 and its [base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) and [MITRE ATT&CK pattern collection](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/mitre-attack-pattern.json). Import the [Galaxy definition](galaxies/exercise-world-campaigns.json) and [cluster collection](clusters/exercise-world-campaigns.json) under type `exercise-world-campaigns`.

| Relationship | Destination | Meaning |
|---|---|---|
| `attributed-to` | One threat actor profile | Follow the profile’s `models-role-of` link to the original actor. The full TA number distinguishes identical codenames. |
| `targets` | Two extension records | Each UUID belongs to the actor’s target register. |
| `uses` | Four ATT&CK patterns | Each UUID belongs to the actor’s technique set. The external IDs appear in `meta.technique-id`. |

Each campaign carries a stable UUID, `campaign-id`, `actor-id`, `primary-motivation`, `first-seen` and `last-seen`. The `mapping-status` field marks every campaign as synthetic. Campaigns have no single geographic position.

### Target collections

The following collections resolve the target UUIDs. The [actor target register](../threat-actors/README.md#target-register) lists each record and its matching profiles.

- **Production** · [agriculture](../agriculture/README.md#misp-galaxy), [chemical industry](../chemical-industry/README.md#misp-galaxy), [licit drug production](../licit-drugs/README.md#misp-galaxy), [microelectronics](../microelectronics/README.md#misp-galaxy) and [oil refining](../oil-refining/README.md#misp-galaxy).
- **Utilities and communications** · [electricity](../electricity/README.md#misp-galaxy), [water supply](../water-supply/README.md#misp-galaxy), [telecom](../telecom/README.md#misp-galaxy), [satellite communications](../satellite-communications/README.md#misp-galaxy) and [satellite navigation](../satellite-navigation/README.md#misp-galaxy).
- **Services and transport** · [aviation](../aviation/README.md#misp-galaxy), [civil and humanitarian services](../civil-humanitarian/README.md#misp-galaxy), [coast guard](../coast-guard/README.md#misp-galaxy), [data centers](../datacenters/README.md#misp-galaxy) and [transport](../transport/README.md#misp-galaxy).

The [relationship guide](../../relationships/README.md#campaigns) explains how to rebuild and verify the timeline. Technique names and IDs come from [MITRE ATT&CK](https://attack.mitre.org/) via MISP Galaxy revision `779b780`. MITRE ATT&CK and ATT&CK are registered trademarks of The MITRE Corporation. See [MITRE’s terms of use](https://attack.mitre.org/resources/terms-of-use/).
