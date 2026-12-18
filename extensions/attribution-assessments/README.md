# Nacre attribution assessments

[Explore the assessment history](../../relationships/attribution.html) · [Inspect the relationships](../../relationships/explorer.html?extension=attribution-assessments)

On 7 February, a publisher named TA-710 in the Northwind Farms case. On 3 March, a second publisher named TA-700. Both used the name Obsidian Jackal and both placed the incident in Slate Almanac. What should the desk withdraw from its briefing while it checks the evidence?

This extension preserves **172 dated assessments for 120 fictional incidents**. Eight CTI providers published the 80 underlying reports. The exercise desk compares their claims about 40 campaigns and 20 actor profiles. It can change its assessment without rewriting a publisher’s report or the incident register.

## Replay a case

1. Open the history and search for `0008`. Set **As of** to 2025-02-07. Select the first assessment and record the actor, campaign, confidence and publisher.
2. Advance to 2025-03-03. Identify which finding changed. Decide whether the shared codename resolves the disagreement.
3. Advance to 2025-03-10. Compare the desk review with both reports and write a one-sentence correction.

The date includes all assessments issued that day. Leave it blank for the whole year. **Latest finding** filters on the last assessment available by the cutoff. **Conflict history** includes earlier disputes even after a decision. Provider, report, actor and campaign filters must match the same publication. Select a dated finding to see only the sources available at that stage.

**Download history CSV** includes all revisions of the matching cases up to the cutoff. Blank actor or campaign fields mean the desk withheld that finding. The interactive page contains the full dataset, and source links lead to full-year registers. For a staged exercise, distribute the dated CSV before sharing the page or the chart below.

The [sharing matrix](../../relationships/sharing.html) shows which findings the [response teams](../response-teams/README.md) kept within the assigned pair and which reached community members.

## Trace a record through the evidence

Each assessment covers the primary and secondary impacts of **one incident**. A campaign review may discuss three cases. The desk keeps the impacts of the other two cases in their own histories. A revision can also include the two other targets named in a campaign review once the desk has cited it.

1. Choose an **Extension** and a **Covered record**. Use **Coverage** to separate the primary impact, the secondary impact, DNS evidence and records named in the campaign only.
2. Select a dated assessment. **Coverage at this stage** lists the report IDs behind each record. A campaign-only reference establishes neither an incident at that organization nor an attribution decision.
3. Combine the record with a **Source report** or provider. The same publication must support both filters. The result count separates matching assessments from earlier revisions kept for comparison.

In the history CSV, read `covered_records`, `covered_uuids`, `extensions`, `coverage_roles` and `coverage_reports` in parallel. A vertical bar separates records and a comma separates reports about the same record. The `matches_evidence_filters` column marks revisions that match the source and coverage filters. Earlier revisions keep only the evidence available on their own dates.

### Assess DNS evidence

[Filter the history by DNS](../../relationships/attribution.html?extension=dns) and select **DNS observation**. Each revision examines the [DNS infrastructure record](../dns/README.md) from its own incident. The incident supplies the observation. The desk adds an interpretation based on the reports available at that date. Repeated citations of one observation count as one observation.

| Observation | Incidents | Assessments | What the desk can establish |
|---|---:|---:|---|
| Normal | 45 | 58 | The observed service behaved as expected at that time. A valid answer cannot authenticate a notice or identify its author. |
| Degraded | 38 | 56 | The observer recorded a delay, a failure or a late update. Check its location and time before widening the finding. |
| Inconclusive | 37 | 58 | The record lacks evidence such as a timestamp, a site identifier or a signed version. Keep the missing fact open. |

Replay [AA-0008-1](../../relationships/attribution.html?assessment=AA-0008-1) through 7 February, 3 March and 10 March 2025. The newsroom reached Union Window while a wind total was missing. The first publication named TA-710. The second disputed that attribution. The desk eventually selected TA-700 from the generation record. Ask which new evidence justified the change and why the same normal lookup appears in all three revisions.

The CSV columns `dns_status`, `dns_observation` and `dns_assessment` separate the service condition, the incident evidence and the dated desk judgement. Find the DNS UUID and the supporting reports at the `dns` position in the coverage columns.

### Exercise · A map recall and a ministry

**Participant task.** Open [AA-0005-1](../../relationships/attribution.html?assessment=AA-0005-1) and identify the consequence for RidgePay. Compare [AA-0005-2](../../relationships/attribution.html?assessment=AA-0005-2). Which source first names a ministry? Decide whether to include a payment outage or a ministry incident in the briefing.

**Facilitator check.** On 26 January, IR-002 records that RidgePay checked which BlueBridge Networks maps its client banks had used. On 3 March, IR-008 adds the Caelum Ministry of Plateau Administration and the Plateau Information Office as campaign context. Both reports cite the same map recall. Neither supports a payment outage or an incident at the ministry.

### Coverage by extension

Across the year the desk discusses **218 records in 30 extensions**. The [government histories](../../relationships/attribution.html?extension=government) include 92 matching assessments for 72 incidents. The [financial histories](../../relationships/attribution.html?extension=financial-institutions) include 76 for 68 incidents. The table below counts the three non-DNS roles. Each column counts distinct assessments. A revision can include both an affected record and a separate campaign-only record in the same extension. The total counts that revision once.

| Extension | Primary | Secondary | Campaign only | Total |
|---|---:|---:|---:|---:|
| [Agriculture](../agriculture/README.md) | 9 | 0 | 0 | 9 |
| [Air force](../air-force/README.md) | 0 | 7 | 7 | 14 |
| [Army](../army/README.md) | 0 | 10 | 10 | 20 |
| [Arms manufacturers](../arms-manufacturers/README.md) | 0 | 12 | 14 | 22 |
| [Aviation](../aviation/README.md) | 15 | 0 | 0 | 15 |
| [Chemical industry](../chemical-industry/README.md) | 3 | 0 | 0 | 3 |
| [Civil and humanitarian](../civil-humanitarian/README.md) | 9 | 5 | 0 | 14 |
| [Coast guard](../coast-guard/README.md) | 2 | 0 | 0 | 2 |
| [Data centers](../datacenters/README.md) | 34 | 0 | 0 | 34 |
| [Electricity](../electricity/README.md) | 5 | 0 | 0 | 5 |
| [Financial institutions](../financial-institutions/README.md) | 0 | 20 | 63 | 76 |
| [Government](../government/README.md) | 0 | 23 | 73 | 92 |
| [Intelligence organisations](../intelligence-organisations/README.md) | 0 | 24 | 15 | 36 |
| [Licit drugs](../licit-drugs/README.md) | 2 | 0 | 0 | 2 |
| [Marines](../marines/README.md) | 0 | 6 | 3 | 9 |
| [Media](../media/README.md) | 0 | 33 | 21 | 48 |
| [Microelectronics](../microelectronics/README.md) | 13 | 0 | 0 | 13 |
| [Military aviation](../military-aviation/README.md) | 0 | 5 | 3 | 8 |
| [Navy](../navy/README.md) | 0 | 6 | 8 | 14 |
| [Oil refining](../oil-refining/README.md) | 6 | 0 | 0 | 6 |
| [Response teams](../response-teams/README.md) | 0 | 0 | 28 | 28 |
| [Satellite communications](../satellite-communications/README.md) | 5 | 0 | 0 | 5 |
| [Satellite navigation](../satellite-navigation/README.md) | 10 | 0 | 0 | 10 |
| [Seismic](../seismic/README.md) | 0 | 5 | 6 | 11 |
| [Social media](../social-media/README.md) | 0 | 6 | 14 | 18 |
| [Space force](../space-force/README.md) | 0 | 9 | 7 | 14 |
| [Telecom](../telecom/README.md) | 20 | 0 | 0 | 20 |
| [Transport](../transport/README.md) | 34 | 1 | 0 | 35 |
| [Water supply](../water-supply/README.md) | 5 | 0 | 0 | 5 |

## How the desk decides

| Finding | Assessments | Exercise rule |
|---|---:|---|
| Provisional | 120 | Record the first publisher’s pairing with low confidence on publication day. |
| Aligned | 28 | A second publisher gives the same actor and campaign. Confidence rises to medium. Both may rely on the same underlying evidence. |
| Contested | 12 | A second publisher disagrees. Keep any shared identifier and withhold each disputed one. Confidence is low. |
| Revised | 6 | The desk checks the incident record and changes at least one initial identifier. |
| Retained | 4 | The desk checks the incident record and restores the original pairing. |
| Unresolved | 2 | The case remains disputed or the incident desk has low confidence. Leave the contested fields open. |

Eighty incidents have only one publication. The other 40 have two. In the 12 contested cases, four pairs of reports disagree on the actor alone, four on the campaign alone and four on both. The review takes place seven days after the second publication. This schedule and the confidence rules are exercise assumptions. A review uses the incident register’s confidence. It does not treat the later publisher as more reliable by default.

[![Twelve contested cases with the two published claims and the desk’s subsequent decision](../../relationships/attribution.svg)](../../relationships/attribution.svg)

The chart compares actor and campaign identifiers. Use the [CTI report matrix](../../relationships/reports.html) to review recovery figures separately. A campaign review can sum several incidents, while a brief may refer to a single case.

### Facilitator notes

- **Revised finding.** For INC-2025-0008, Signal Loom’s IR-003 names TA-710. Northglass Labs’ IR-007 names TA-700. On 3 March the desk keeps NC-01 and withholds the actor. On 10 March it revises the actor to TA-700 after checking the generation record. The survey mentioned in North Window is a different case.
- **Retained finding.** In INC-2025-0006, IR-012 challenges both identifiers in IR-004. The review restores TA-716 and NC-17. This case tests whether a team gives too much weight to the newest publication.
- **Unresolved findings.** For INC-2025-0098 the desk leaves both identifiers open. For INC-2025-0109 it keeps TA-705 and withholds the campaign. Ask participants to explain the difference between uncertainty about a campaign and uncertainty about an actor.

## MISP Galaxy

Version 3 preserves the 172 assessment UUIDs, dates, source citations, decisions and confidence levels. Load the [CTI providers and intelligence reports](../cti-reports/README.md#misp-galaxy) version 3, [cyber incidents](../cyber-incidents/README.md#misp-galaxy), [campaigns](../campaigns/README.md#misp-galaxy) and [threat actor profiles](../threat-actors/README.md#misp-galaxy) with their dependencies and the [covered collections](#coverage-by-extension). Import the [Galaxy definition](galaxies/exercise-world-attribution-assessments.json) and [cluster collection](clusters/exercise-world-attribution-assessments.json).

| Relationship | Links | Destination |
|---|---:|---|
| `documents` | 172 | The incident under assessment |
| `based-on` | 224 | Reports available to the desk for this incident at this revision |
| `references` | 224 | CTI providers that published those reports |
| `mentions` | 376 | All actor and campaign candidates in the cited reports, including disputed alternatives |
| `examines` | 172 | The DNS record examined by the documented incident and every cited publication |
| `covers` | 344 | Both records affected in this assessment’s incident |
| `related-to` | 272 | Additional targets from campaign reviews cited by this revision |
| `supersedes` | 52 | The immediately preceding assessment of the same incident |

For `examines`, match `meta.dns-status` to the incident and read `meta.dns-assessment` for the revision’s interpretation. DNS status has no effect on confidence or the attribution rules.

Match `covers` to the documented incident’s `affects` links and use the incident’s `secondary-record-uuid` to identify the secondary impact. For `related-to`, follow `based-on` to the review and check that review’s `references` links. At the assessment level, `references` remains reserved for providers.

Use UUIDs to join records. The label `AA-0008-3` means the third assessment of INC-2025-0008. The fields `assessment-id`, `incident-id`, `assessment-date` and `revision` identify the record in its history. Each revision has a distinct UUID and carries `mapping-status` set to `synthetic`.

Read `assessment-status`, `confidence`, `assessed-actor-id` and `assessed-campaign-id` for the desk’s judgement. An omitted identifier means the field is open. The `conflict-fields` list preserves the scope of any disagreement after review. A `mentions` link alone never indicates endorsement. To recover each original actor and campaign pairing, follow `based-on` to the report and inspect its own mentions.

The [relationship guide](../../relationships/README.md#attribution-assessments) describes the checks and generated views.
