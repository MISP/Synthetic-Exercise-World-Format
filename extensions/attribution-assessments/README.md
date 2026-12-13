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

Load the [CTI providers and intelligence reports](../cti-reports/README.md#misp-galaxy), [cyber incidents](../cyber-incidents/README.md#misp-galaxy), [campaigns](../campaigns/README.md#misp-galaxy) and [threat actor profiles](../threat-actors/README.md#misp-galaxy) with their dependencies. Import the [Galaxy definition](galaxies/exercise-world-attribution-assessments.json) and [cluster collection](clusters/exercise-world-attribution-assessments.json).

| Relationship | Links | Destination |
|---|---:|---|
| `documents` | 172 | The incident under assessment |
| `based-on` | 224 | Reports available to the desk for this incident at this revision |
| `references` | 224 | CTI providers that published those reports |
| `mentions` | 376 | All actor and campaign candidates in the cited reports, including disputed alternatives |
| `supersedes` | 52 | The immediately preceding assessment of the same incident |

Use UUIDs to join records. The label `AA-0008-3` means the third assessment of INC-2025-0008. The fields `assessment-id`, `incident-id`, `assessment-date` and `revision` identify the record in its history. Each revision has a distinct UUID and carries `mapping-status` set to `synthetic`.

Read `assessment-status`, `confidence`, `assessed-actor-id` and `assessed-campaign-id` for the desk’s judgement. An omitted identifier means the field is open. The `conflict-fields` list preserves the scope of any disagreement after review. A `mentions` link alone never indicates endorsement. To recover each original actor and campaign pairing, follow `based-on` to the report and inspect its own mentions.

The [relationship guide](../../relationships/README.md#attribution-assessments) describes the checks and generated views.
