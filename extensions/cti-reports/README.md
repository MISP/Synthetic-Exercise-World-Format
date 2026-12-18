# Nacre CTI providers and intelligence reports

[Open the report matrix](../../relationships/reports.html) · [Explore publication relationships](../../relationships/explorer.html?extension=cti-reports)

A commercial brief puts the disruption at Northwind Farms at 20 hours and names Obsidian Jackal. A second publisher cites the same incident in a review of three cases. Which actor number and recovery figure should an analyst put in a briefing?

Eight fictional cyber threat intelligence (CTI) providers publish **80 reports** about Nacre’s 120 incidents, 40 campaigns and 20 actor profiles. Some marketing briefs misidentify an actor, place a case in the wrong campaign or inflate the recovery time. Other briefs agree with the register. Check the evidence for each claim before using it.

[![Reports by provider and named actor. Letters identify reviews, case notes and marketing briefs.](../../relationships/reports.svg)](../../relationships/reports.svg)

## Read the publications

- **R · Campaign review** groups the three incidents in one campaign. The 40 reviews cover the entire incident register.
- **N · Case note** gives an early account of one incident. The 20 notes include the confidence recorded by the incident desk.
- **M · Marketing brief** promotes a commercial service using a single case. The 20 briefs include both accurate and misleading examples.

Each column represents a publisher. Each row follows the actor **named by the publisher**, including incorrect claims. Select a numbered report to read it, expand the provider name for background or follow a citation to the incident register. Filter by **Cited incident** to find publications about the same case even when they name different actors or campaigns.

The [assessment history](../../relationships/attribution.html) tracks how the exercise desk [compares reports about the same incident](../attribution-assessments/README.md) and revises its findings.

The [response teams](../response-teams/README.md) cite publishers and source reports. Use the [sharing matrix](../../relationships/sharing.html) to trace a report to the team that reviewed it.

The [media review desk](../../relationships/media.html?case=MR-03) uses IR-003 in a newsroom exercise. Check [the clipping](../media/README.md) and the publisher’s claims separately.

## Provider directory

Every provider issued five campaign reviews and five shorter publications. The public, member, academic and news desks wrote case notes. The commercial publishers wrote marketing briefs. Each cited incident with two publications has two different publishers.

| Provider | Type | Editorial focus |
|---|---|---|
| CP-01 · Harborlight Desk | Public advisory service | Publishes signed case notes for public service operators and reconciles reports from partner desks. |
| CP-02 · Kestrel Forum | Member exchange | Circulates member submissions and retrospective reviews to regional service providers. |
| CP-03 · Aster Archive | University observatory | Studies how reporting delays affect confidence in incident assessments. |
| CP-04 · Quill Collective | Independent newsroom | Checks incident timelines against statements from the affected organizations. |
| CP-05 · Signal Loom | Commercial intelligence vendor | Produces quarterly briefings and promotes a subscription for industry analysts. |
| CP-06 · Prism Watch | Risk consultancy | Packages incident estimates for executive audiences and sells tailored impact reviews. |
| CP-07 · Northglass Labs | Commercial research lab | Publishes research summaries alongside promotional material for its monitoring service. |
| CP-08 · Coral Index | Industry publisher | Sells sector comparisons and produces sponsored research for trade associations. |

## Exercise · A missing zero or an extra one?

**Participant task.** Find IR-003, read its citation and use **Cited incident** to find another account of the same case. Compare the full actor IDs, the campaign and the scope of each recovery figure. Write a correction that preserves any supported claims. Then review IR-023 and decide whether its promotional language changes your assessment of the underlying figures.

To distribute a worksheet without the answers, leave checks hidden and use **Download CSV**. The report matrix is a self-study tool. Its source contains the reference data and anyone can enable checks.

### Facilitator notes

Select **Check claims** to see published values alongside the incident register. **Only discrepancies** narrows the list to the 12 marketing briefs with errors. The checked CSV includes reference values for all matching reports. Eight other briefs agree on all three fields. This check covers the actor, campaign and recovery time only. It does not evaluate promotional promises or settle uncertainty in the incident desk’s attribution.

IR-003 links INC-2025-0008 to NC-01 correctly. The case records **TA-700** and **two hours**. The brief names TA-710 and claims 20 hours. Both actors use the codename Obsidian Jackal. IR-007’s 76 hours cover three separate incidents, including the two hours at Northwind Farms. The sum does not measure continuous downtime. IR-023 agrees with its cited case.

The table shows only disputed values. Each entry reads from published claim to register value. The report numbers and source UUIDs stay unchanged when an analyst records a correction.

| Report | Cited incident | Actor | Campaign | Hours |
|---|---|---|---|---:|
| IR-003 | INC-2025-0008 | TA-710 → TA-700 | — | 20 → 2 |
| IR-006 | INC-2025-0019 | — | NC-13 → NC-03 | — |
| IR-012 | INC-2025-0006 | TA-706 → TA-716 | NC-07 → NC-17 | — |
| IR-014 | INC-2025-0027 | — | NC-03 → NC-13 | 240 → 24 |
| IR-015 | INC-2025-0010 | TA-714 → TA-704 | NC-15 → NC-05 | 480 → 48 |
| IR-016 | INC-2025-0025 | TA-718 → TA-708 | — | — |
| IR-047 | INC-2025-0070 | TA-701 → TA-711 | — | — |
| IR-055 | INC-2025-0076 | TA-709 → TA-719 | NC-30 → NC-40 | — |
| IR-063 | INC-2025-0079 | — | NC-26 → NC-36 | 600 → 60 |
| IR-064 | INC-2025-0098 | TA-719 → TA-709 | NC-40 → NC-30 | 30 → 3 |
| IR-069 | INC-2025-0106 | TA-711 → TA-701 | — | 120 → 12 |
| IR-071 | INC-2025-0109 | — | NC-36 → NC-26 | — |

## MISP Galaxy

Load the [actor profiles](../threat-actors/README.md#misp-galaxy), [campaigns](../campaigns/README.md#misp-galaxy), [cyber incidents](../cyber-incidents/README.md#misp-galaxy) and their dependencies. Import the [Galaxy definition](galaxies/exercise-world-cti-reports.json) and [cluster collection](clusters/exercise-world-cti-reports.json) under `exercise-world-cti-reports`.

| Source | Relationship | Destination and interpretation |
|---|---|---|
| Provider | `publishes` | Each of its ten reports |
| Report | `published-by` | Exactly one provider |
| Report | `documents` | One or three cited incident UUIDs |
| Report | `mentions` | One campaign and one actor profile as claimed by the publisher |

A `mentions` link preserves the publication’s claim even if it is false. Use the incident’s `part-of` and `attributed-to` relationships for the exercise reference. Keep those links separate when importing reports or calculating attribution statistics.

Each report includes `report-id`, `provider-id`, `publication-date`, `report-type`, `incident-id`, `claimed-actor-id`, `claimed-campaign-id` and `claimed-recovery-hours`. The latter sums the reported hours across the cited cases. All providers and publications carry `mapping-status` set to `synthetic`.

The [relationship generator](../../relationships/README.md#cti-providers-and-intelligence-reports) checks publication dates, citations and reciprocal publisher links. It compares every claim with the cited incidents and checks the exact differences against the [facilitator key](../../relationships/report-discrepancies.json).
