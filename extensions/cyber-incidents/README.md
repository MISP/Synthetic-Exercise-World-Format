# Nacre cyber incidents

[Open the interactive incident register](../../relationships/incidents.html) · [Explore the relationships](../../relationships/explorer.html?extension=cyber-incidents)

On 22 February the Slate Almanac campaign ended. Its register shows three incidents. The exercise desk had received only two reports by that evening. Which figure belongs in the daily briefing?

The register contains **120 fictional incidents** in 2025, three per campaign. Each of the 20 actor profiles appears in six incidents. Each report identifies a campaign target and a secondary impact in another extension. Together they cover **147 records across 28 extensions**. They describe disruption to records, publications and administrative services. A report about a utility’s accounting desk makes no claim about the availability of its physical infrastructure.

[![Occurrence timeline of 120 fictional incidents grouped by attributed actor with severity markers](../../relationships/incidents.svg)](../../relationships/incidents.svg)

## Read the register

Select a marker or choose **Matching incidents** to inspect the impact, recovery time, reporting delay and assessment. Use **Record role** to choose campaign targets, secondary impacts or DNS evidence. **Extension** and **Record** apply to that same role. Search by incident ID, name or impact text. You can also filter by actor, campaign, software, severity, confidence or investigation status.

**Download CSV** exports one row per incident. The original `affected_record`, `target_uuid` and `extension` columns describe the campaign target. The secondary columns give the downstream record and consequence. The final four columns identify the DNS record, its UUID, status and observation.

Switch **Date basis** between occurrence and report date. **Through date** includes the selected day. The markers move to the chosen date and the list follows that order. The cutoff controls which records appear. Each record retains its final exercise assessment, so the register cannot reconstruct earlier opinions.

| Severity | Recovery time | Incidents |
|---|---|---:|
| L · Low | 1–4 hours | 25 |
| M · Moderate | Over 4 through 24 hours | 66 |
| H · High | Over 24 hours | 29 |

Recovery measures the disruption at the campaign target. The secondary activity can resume at a different time. Reporting delay measures calendar days from occurrence to receipt. A team can restore service before it files a report. Attribution confidence measures the strength of the exercise assessment. A high-severity incident can have low attribution confidence. Investigation status is recorded independently as closed, under review or disputed.

## Exercise · One recall, two desks

Open [INC-2025-0005](../../relationships/incidents.html?incident=INC-2025-0005). A partner says that a telecom incident interrupted payments. Which records support that claim? Compare the [finance desk](../../relationships/finance.html) on 2 and 3 March. Draft one sentence for a member bank.

**Facilitator check.** BlueBridge Networks recalled a coverage map. RidgePay reopened its continuity review to check which revision its clients had used. The 16-hour disruption belongs to BlueBridge. There is no evidence here of a payment outage or a compromise at RidgePay. On 3 March the Financial ISAC can circulate FN-02 asking members to verify the revision.

For a second round, filter for **Government** and compare [INC-2025-0036](../../relationships/incidents.html?incident=INC-2025-0036) with [Neruva’s agreement with Brinax](../../relationships/government.html?review=GA-08-09). The delayed carrier correction left old instructions on the portal. Ask what further evidence the desk would need before announcing a portal outage.

## Exercise · The missing report

**Participant task.** Filter for NC-01 · Slate Almanac and set **Through date** to 2025-02-22. Compare the occurrence and report views. Brief the duty officer on how many incidents the desk had received, which record came in late and whether it belongs to the campaign.

**Facilitator check.** The desk had received INC-2025-0004 and INC-2025-0008. Northhaven Refinery’s fuel audit incident, INC-2025-0018, occurred on 22 February. Its two-hour disruption ended well before the report arrived on 27 February. Keep it in NC-01 and update the cumulative total to three on receipt. Across all 40 campaigns, 20 reports arrive after the associated campaign ends.

The [vulnerability register](../../relationships/vulnerabilities.html) cites 26 incidents in [software and hardware advisories](../vulnerabilities/README.md). A citation records why the desk reviewed a product. In the [Shoal Recursor review](../../relationships/vulnerabilities.html?gcve=GCVE-65534-2025-00013), both incidents record delays. Only INC-2025-0050 has evidence of the altered release. Its role in the delay remains unconfirmed.

The [intelligence reports](../cti-reports/README.md) cite all 120 cases. Filter the [report matrix](../../relationships/reports.html) by incident to compare different accounts of the same case.

The [attribution history](../../relationships/attribution.html) shows how the exercise desk [reassesses each incident](../attribution-assessments/README.md) as publications arrive.

The [sharing matrix](../../relationships/sharing.html) links each incident to its [assigned CERT and CSIRT](../response-teams/README.md) and shows any community bulletin.

The [media review desk](../../relationships/media.html) follows 16 of these incidents into fictional newsrooms. The [exercise guide](../media/README.md) explains how to check claims about a second, separate event such as a false bulletin.

## Campaign register

Read each entry as the last four digits of `INC-2025-NNNN` followed by its severity letter. The three columns follow occurrence order. Use the full TA number to distinguish actors with a shared codename.

### First half of 2025

| Campaign | Actor | First | Second | Third |
|---|---|---|---|---|
| NC-01 · Slate Almanac | TA-700 | 0004 · H | 0008 · L | 0018 · L |
| NC-02 · Blue Receipt | TA-701 | 0032 · L | 0039 · M | 0047 · M |
| NC-03 · Glass Petition | TA-702 | 0009 · L | 0019 · M | 0026 · M |
| NC-04 · Pale Relay | TA-703 | 0041 · L | 0050 · H | 0057 · M |
| NC-05 · Delta Chorus | TA-704 | 0003 · H | 0010 · H | 0021 · H |
| NC-06 · Winter Ledger | TA-705 | 0022 · H | 0031 · L | 0040 · L |
| NC-07 · Bronze Balance | TA-706 | 0024 · M | 0035 · L | 0045 · M |
| NC-08 · Harbor Lantern | TA-707 | 0051 · M | 0056 · L | 0060 · M |
| NC-09 · Frost Ledger | TA-708 | 0013 · L | 0025 · M | 0034 · H |
| NC-10 · Orchard Echo | TA-709 | 0002 · M | 0007 · M | 0016 · M |
| NC-11 · North Window | TA-710 | 0012 · L | 0020 · M | 0029 · M |
| NC-12 · Basin Ledger | TA-711 | 0042 · M | 0049 · M | 0055 · M |
| NC-13 · Island Banner | TA-712 | 0015 · M | 0027 · M | 0037 · M |
| NC-14 · Cloud Loom | TA-713 | 0005 · M | 0011 · M | 0023 · M |
| NC-15 · April Dispatch | TA-714 | 0028 · M | 0036 · L | 0043 · M |
| NC-16 · Grass Calendar | TA-715 | 0033 · H | 0044 · L | 0054 · H |
| NC-17 · Violet Tally | TA-716 | 0001 · M | 0006 · M | 0014 · M |
| NC-18 · Tidal Ribbon | TA-717 | 0046 · M | 0052 · H | 0059 · H |
| NC-19 · Snow Glass | TA-718 | 0017 · M | 0030 · H | 0038 · M |
| NC-20 · Equator Edition | TA-719 | 0048 · M | 0053 · H | 0058 · H |

### Second half of 2025

| Campaign | Actor | First | Second | Third |
|---|---|---|---|---|
| NC-21 · Quiet Turnstile | TA-700 | 0077 · M | 0085 · M | 0092 · H |
| NC-22 · Copper Fare | TA-701 | 0096 · M | 0106 · M | 0115 · M |
| NC-23 · Amber Passage | TA-702 | 0064 · M | 0068 · M | 0072 · M |
| NC-24 · Folded Silicon | TA-703 | 0087 · L | 0095 · H | 0101 · M |
| NC-25 · Paper Kite | TA-704 | 0067 · M | 0078 · L | 0084 · L |
| NC-26 · Far Meridian | TA-705 | 0100 · H | 0109 · L | 0117 · M |
| NC-27 · Linen Mark | TA-706 | 0073 · H | 0081 · L | 0093 · H |
| NC-28 · Salt Print | TA-707 | 0108 · M | 0116 · M | 0120 · H |
| NC-29 · White Parcel | TA-708 | 0074 · M | 0083 · H | 0090 · L |
| NC-30 · Green Poster | TA-709 | 0089 · M | 0098 · L | 0107 · M |
| NC-31 · Still Orbit | TA-710 | 0097 · M | 0105 · M | 0113 · L |
| NC-32 · Apron Stamp | TA-711 | 0063 · L | 0070 · M | 0080 · L |
| NC-33 · Rain Signal | TA-712 | 0091 · H | 0099 · M | 0110 · M |
| NC-34 · Mesa Folio | TA-713 | 0061 · M | 0065 · M | 0075 · L |
| NC-35 · Silver Rain | TA-714 | 0102 · H | 0114 · M | 0119 · M |
| NC-36 · Twin Manifest | TA-715 | 0069 · M | 0079 · H | 0088 · H |
| NC-37 · Blue Meter | TA-716 | 0062 · M | 0071 · M | 0082 · H |
| NC-38 · Round Compass | TA-717 | 0094 · L | 0103 · H | 0112 · M |
| NC-39 · Polar Margin | TA-718 | 0104 · M | 0111 · M | 0118 · M |
| NC-40 · Citrus Press | TA-719 | 0066 · H | 0076 · H | 0086 · M |

## DNS evidence

[Filter the incident register](../../relationships/incidents.html?extension=dns) by **DNS observation**. The 120 cases examine 34 [DNS infrastructure records](../dns/README.md), including all eight root instances. The desk recorded normal service in 45 observations, degradation in 38 and inconclusive evidence in 37. Degradation can include a late registry confirmation or a delayed signed copy. It need not imply loss of resolution.

Compare [Violet Tally’s three observations](../../relationships/incidents.html?campaign=NC-17) of `portal.ilyndor.test.`. The training centre saw a timeout in INC-2025-0001. The reserve received the approved address in INC-2025-0006. INC-2025-0014 supplies an invoice with a portal link but no lookup history. Which case supports a statement about availability, and for which audience and time?

The DNS exercises DX-01 through DX-10 are separate scenarios. Their findings do not establish the cause of these historical incidents.

## MISP Galaxy

Load the [campaigns](../campaigns/README.md#misp-galaxy), [threat actor profiles](../threat-actors/README.md#misp-galaxy), [malware families and tools](../malware-tools/README.md#misp-galaxy) and their dependencies. Include the [affected collections](#affected-collections) when resolving links. Some collections, including finance and media, also cite incidents. Importers can index all record UUIDs first and resolve relationships in a second pass. Import the [Galaxy definition](galaxies/exercise-world-cyber-incidents.json) and [cluster collection](clusters/exercise-world-cyber-incidents.json) under `exercise-world-cyber-incidents`.

| Relationship | Count | Meaning |
|---|---:|---|
| `part-of` | 120 | One campaign whose inclusive reporting window contains the occurrence date |
| `attributed-to` | 120 | The campaign’s actor profile, subject to the incident’s confidence and investigation status |
| `affects` | 240 | One campaign target and one record with a secondary impact per incident |
| `examines` | 120 | One DNS record per incident with `meta.dns-status` and `meta.dns-observation` |
| `associated-with` | 160 | A family, a tool or both from the campaign’s software register |

Version 3 retains all 120 incident UUIDs and both `affects` links per case. Match `meta.secondary-record-uuid` to the destination UUID and read `meta.secondary-impact` for the operational consequence. The other destination is the sole affected record in the campaign’s `targets`. Link order has no meaning. Together, the three incidents for a campaign identify two of its five targets as primary impacts and examine a third for DNS evidence. The [other two targets](../campaigns/README.md#reported-targets-without-incidents) appear only in campaign reporting for that window.

The original target determines the assigned CERT and sector CSIRT. A secondary impact alone gives no basis to assign a second team, attribute a second compromise or infer access to a sharing community. Count incident UUIDs when grouping results by sector.

The incident UUID identifies a case even when reports share an actor, target or software. The `incident-id`, `campaign-id` and `actor-id` fields supply display labels. Dates use `incident-date` and `reported-date`. The remaining fields describe `operational-impact`, `recovery-hours`, `severity`, `attribution-confidence` and `investigation-status`. Every record carries `mapping-status` set to `synthetic`.

Select a reported family or tool to open its campaign in the [software matrix](../../relationships/campaigns.html?view=software). Software associations record what the report mentions. They do not establish cause. Follow the campaign or software links for ATT&CK context. Assigning every campaign technique to each affected record would overstate the evidence.

### Affected collections

The 57 primary records span the following 15 collections.

- **Production** · [agriculture](../agriculture/README.md#misp-galaxy), [chemical industry](../chemical-industry/README.md#misp-galaxy), [licit drug production](../licit-drugs/README.md#misp-galaxy), [microelectronics](../microelectronics/README.md#misp-galaxy) and [oil refining](../oil-refining/README.md#misp-galaxy).
- **Utilities and communications** · [electricity](../electricity/README.md#misp-galaxy), [water supply](../water-supply/README.md#misp-galaxy), [telecom](../telecom/README.md#misp-galaxy), [satellite communications](../satellite-communications/README.md#misp-galaxy) and [satellite navigation](../satellite-navigation/README.md#misp-galaxy).
- **Services and transport** · [aviation](../aviation/README.md#misp-galaxy), [civil and humanitarian services](../civil-humanitarian/README.md#misp-galaxy), [coast guard](../coast-guard/README.md#misp-galaxy), [data centers](../datacenters/README.md#misp-galaxy) and [transport](../transport/README.md#misp-galaxy).

Secondary impacts reach 92 records across 15 collections. Sound Community Hospital and Coast Terminal appear in both roles in different cases. The counts below are incidents with a secondary impact in each collection.

| Collection | Cases | Example consequence |
|---|---:|---|
| [Intelligence organisations](../intelligence-organisations/README.md#misp-galaxy) | 18 | A supply estimate loses a source figure |
| [Media](../media/README.md#misp-galaxy) | 18 | Editors hold a quotation for verification |
| [Government](../government/README.md#misp-galaxy) | 16 | A portal retains old contact instructions |
| [Financial institutions](../financial-institutions/README.md#misp-galaxy) | 15 | A bank checks for duplicate invoices |
| [Arms manufacturers](../arms-manufacturers/README.md#misp-galaxy) | 8 | A training centre defers workstation assignments |
| [Army](../army/README.md#misp-galaxy) | 8 | The relief desk reconciles waybills by hand |
| [Air force](../air-force/README.md#misp-galaxy) | 6 | A liaison office checks arrivals by telephone |
| [Civil and humanitarian services](../civil-humanitarian/README.md#misp-galaxy) | 5 | A clinic withdraws a collection time |
| [Navy](../navy/README.md#misp-galaxy) | 5 | The port liaison awaits a replacement manifest |
| [Space force](../space-force/README.md#misp-galaxy) | 5 | A timing desk withdraws its local digest |
| [Marines](../marines/README.md#misp-galaxy) | 4 | A receiving team reopens a handoff file |
| [Military aviation](../military-aviation/README.md#misp-galaxy) | 4 | Staff delay closing a fuel account |
| [Social media](../social-media/README.md#misp-galaxy) | 4 | A neighbourhood desk removes disputed dates |
| [Seismic monitoring](../seismic/README.md#misp-galaxy) | 3 | An observatory postpones an archive booking |
| [Transport](../transport/README.md#misp-galaxy) | 1 | A terminal delays updated passenger guidance |

The [relationship guide](../../relationships/README.md#cyber-incidents) explains how to verify the register and regenerate the timeline.
