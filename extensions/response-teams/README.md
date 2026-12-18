# Nacre CERTs, CSIRTs and information sharing

[Explore the sharing matrix](../../relationships/sharing.html) · [Inspect the relationships](../../relationships/explorer.html?extension=response-teams)

Northwind Farms reported a disruption on 3 February. Two publishers later disagreed about the actor. Who should see each assessment, and when can the Grid and Water ISAC issue a bulletin?

In this exercise a **computer emergency response team (CERT)** coordinates intake and follows the attribution history. A **computer security incident response team (CSIRT)** reviews the sector evidence and the publishers behind it. Each of the 120 incidents has one team of each kind. These roles are conventions for Nacre. The terms overlap in practice.

[![CERT and sector CSIRT matrix showing incident and member bulletin counts for 37 team pairs](../../relationships/sharing.svg)](../../relationships/sharing.svg)

## Read the matrix

Read across a row to see a CERT’s partners. Each cell gives the number of incidents assigned to that pair followed by the number with a member bulletin. A dash means no assignment. A zero on the right means the pair worked on a case without circulating its assessment.

Select a cell and choose a matching incident. Expand **members** to see the community roster. Follow a source report or an assessment to inspect the evidence. **Clear teams** removes the team and community selections. **Reset** clears all filters.

The **As of** date includes the selected day. A case enters the matrix on its incident reporting date. Assessment revisions and their sources appear as they become available. Source filters must match the same publication. The matrix keeps the other teams visible for comparison when a pair is selected. Use **Extension**, **Record role** and **Record** together to match the same record.

- **Facilitator CSV** exports one row per matching incident with both impacts, DNS evidence and its UUID, sources, bulletin status and any refusal visible by the cutoff. Keep this file with the exercise desk.
- **Member CSV** requires one selected community and at least one approved bulletin. It contains the community, issue date, incident ID, affected records, DNS subject and status, finding, assessed identifiers and confidence. It omits detailed observations, team notes, refusal reasons and source citations. The active date and case filters still apply.

## Coordination desks

Each of the ten national CERTs also acts as the government response desk (**GovCERT**) for its country. These are functions of the existing desks. National CERTs follow the country of the primary campaign target, regardless of the attributed actor’s origin. A named satellite ground facility stays with its country. The Orbital CERT coordinates the three services without a single national location, Swift LEO Mesh, Anchor GEO VSAT and Waymark Navigation Service.

| ID | CERT | Constituency | Incidents |
|---|---|---|---:|
| CE-01 | Asterin CERT | Asterin Union | 11 |
| CE-02 | Velkar CERT | Velkar Republic | 12 |
| CE-03 | Orinthia CERT | Orinthia | 12 |
| CE-04 | Caelum CERT | Caelum Protectorate | 10 |
| CE-05 | Neruva CERT | Neruva Federation | 12 |
| CE-06 | Thyros CERT | Thyros Commonwealth | 8 |
| CE-07 | Ilyndor CERT | Ilyndor | 12 |
| CE-08 | Brinax CERT | Brinax Collective | 10 |
| CE-09 | Soreth CERT | Soreth Dominion | 12 |
| CE-10 | Quenari CERT | Quenari League | 12 |
| CE-11 | Orbital CERT | Cross-border satellite services | 9 |

## Sector teams and communities

Six CSIRTs cover the 15 extensions containing the primary targets. Both assigned teams track secondary impacts in the [incident register](../cyber-incidents/README.md) without reassigning the case. Each operates one community. Three are information sharing and analysis centers (ISACs). The other three represent fictional MISP sharing groups. Each roster includes its sector CSIRT and every CERT that works with it during the exercise year.

| CSIRT | Constituency | Community | Cases | Bulletins |
|---|---|---|---:|---:|
| SC-01 · Utilities | Electricity and water | IX-01 · Grid and Water ISAC | 6 | 3 |
| SC-02 · Connectivity | Telecom, satellite communications and navigation | IX-02 · Signal Exchange | 27 | 4 |
| SC-03 · Transport | Aviation, transport and coast guard | IX-03 · Transit ISAC | 38 | 9 |
| SC-04 · Computing | Data centers and microelectronics | IX-04 · Compute Exchange | 27 | 13 |
| SC-05 · Industry | Agriculture, chemicals and oil refining | IX-05 · Supply ISAC | 13 | 3 |
| SC-06 · Care | Civil and humanitarian services and licit drugs | IX-06 · Civic Exchange | 9 | 0 |

Each community has a ministry contact and a finance contact for preparedness exercises. Expand **Exercise contacts** to see the partners. For example, Civic Exchange rehearses reimbursement and patient travel scenarios with the Orinthia Ministry of Island Affairs and the Orinthia Financial Authority. These contacts receive no membership or case access through that relationship.

The [financial institutions](../financial-institutions/README.md) extension adds Finance CSIRT and the Nacre Financial ISAC. Use the [finance desk](../../relationships/finance.html) to see their downstream service notices. The original matrix retains the team assigned to each incident.

The [intelligence organisations](../intelligence-organisations/README.md) add 24 memberships across these six communities. Their liaison contacts can coordinate with a team. Only members receive its approved bulletins. The assigned teams retain their original cases and working notes.

## DNS checks and community exercises

[Trace the DNS evidence](../../relationships/sharing.html?extension=dns) for any case from its reporting date. The assigned pair checks the [DNS component](../dns/README.md) named by the incident. Open **DNS checks for the assigned pair** to compare the CERT’s local questions with the sector team’s checks. DNS evidence leaves the original case ownership and release policy intact.

| DNS observation | Cases | Member bulletins | Explicit refusals |
|---|---:|---:|---:|
| Normal | 45 | 6 | 3 |
| Degraded | 38 | 13 | 3 |
| Inconclusive | 37 | 13 | 0 |

Compare [the BlueBridge map recall](../../relationships/sharing.html?incident=INC-2025-0005) and [the DeltaReach correction](../../relationships/sharing.html?incident=INC-2025-0036). Both involve degraded DNS service. Signal Exchange can summarize the carrier authority delay in the first case. Neruva’s ministry refused circulation in the second. A technical symptom alone cannot determine what a community may receive.

Select a community and expand **Community DNS exercise** to open its independent tabletop. The six exercises are available for preparedness regardless of bulletin eligibility. Civic Exchange has no approved incident bulletin and can still practise the bank example.

| Community | Tabletop | Decision to practise |
|---|---|---|
| Grid and Water ISAC | [DX-01](../../relationships/dns.html?case=DX-01#exercise) | Limit a service notice to the observed region. |
| Signal Exchange | [DX-03](../../relationships/dns.html?case=DX-03#exercise) | Explain a delegation problem while GovCERT withholds the change log. |
| Transit ISAC | [DX-07](../../relationships/dns.html?case=DX-07#exercise) | Distinguish an anycast site change from a freight delay. |
| Compute Exchange | [DX-08](../../relationships/dns.html?case=DX-08#exercise) | Check common facilities before attributing simultaneous failures. |
| Supply ISAC | [DX-02](../../relationships/dns.html?case=DX-02#exercise) | Separate an expired local copy from a payment dispute. |
| Civic Exchange | [DX-04](../../relationships/dns.html?case=DX-04#exercise) | Discuss cached answers without disclosing patient details. |

## Circulation rules

- **Awaiting assessment.** The assigned teams have the incident and no assessment yet.
- **Team pair only.** Provisional, contested and unresolved findings stay with the two assigned teams.
- **Sharing refused.** A GovCERT or ministry explicitly declines to release an otherwise eligible assessment. Only the assigned pair retains the finding. A request to reconsider requires a fresh decision.
- **Member bulletin.** The community circulates a summary of an aligned, revised or retained finding on its assessment date if the responsible authority permits release. The bulletin cites its sources. Original reports and working notes stay with the pair.

Of 38 eligible findings, **32 became member bulletins** and **six were refused**. The other 82 cases never met the eligibility rule. In total 88 cases stayed with their assigned teams. Membership alone never triggers a bulletin. A reference records provenance and does not imply distribution or agreement with a publisher. These synthetic handling rules do not configure MISP permissions or send data. The interactive page and facilitator export contain material withheld from members. Linked registers and the page source contain the full exercise year.

## When the government declines to share

Select [GovCERT refusals](../../relationships/sharing.html?audience=GovCERT) or [ministry refusals](../../relationships/sharing.html?audience=Ministry) under **Circulation**. These six fictional decisions apply to the requested sector bulletin. The assessment stays on record with its original confidence and findings. An agreement for exchanging a particular public service notice does not automatically authorize distribution of an attribution assessment.

| Decision date | Case | Decision maker | Reason for refusal |
|---|---|---|---|
| 15 March | [0006](../../relationships/sharing.html?incident=INC-2025-0006) | Ilyndor GovCERT | The server order could identify a unit in a confidential procurement review. |
| 30 April | [0036](../../relationships/sharing.html?incident=INC-2025-0036) | Neruva ministry (GM-08) | Publishing disputed contact instructions could misdirect travel pass applicants. |
| 5 June | [0042](../../relationships/sharing.html?incident=INC-2025-0042) | Velkar GovCERT | Dates and rebate calculations could identify applicants even after names were removed. |
| 22 June | [0046](../../relationships/sharing.html?incident=INC-2025-0046) | Brinax ministry (GM-09) | A hearing summary may contain protected testimony. |
| 25 September | [0076](../../relationships/sharing.html?incident=INC-2025-0076) | Quenari GovCERT | A withdrawn arrival date could reveal a small group’s travel plans. |
| 30 September | [0077](../../relationships/sharing.html?incident=INC-2025-0077) | Asterin GovCERT | North Gate Bank supplied invoice details for bilateral reconciliation only. |

**Participant task.** Open [the bank case](../../relationships/sharing.html?incident=INC-2025-0077). Compare 29 and 30 September 2025. Decide whether Signal Exchange may distribute an aligned finding. Draft a request for permission that specifies which details the bank can exclude.

**Facilitator check.** The first assessment remains provisional on 29 September. The next day, two publishers agree, but Asterin GovCERT refuses wider distribution. Only written permission for a reduced summary would allow reconsideration. No later approval appears in the exercise. Compare [case 0005](../../relationships/sharing.html?incident=INC-2025-0005), where an aligned finding about a map recall and RidgePay did reach Signal Exchange.

## Coverage by extension

The assigned desks cover **147 affected records across 28 extensions**. The [government filter](../../relationships/sharing.html?extension=government) returns 16 incidents and the [finance filter](../../relationships/sharing.html?extension=financial-institutions) returns 15. The last two columns count bulletins and explicit refusals for cases involving each extension. Each incident appears in two rows, once per impact.

| Extension | Primary | Secondary | Bulletins | Refusals |
|---|---:|---:|---:|---:|
| [Agriculture](../agriculture/README.md) | 6 | 0 | 2 | 0 |
| [Air force](../air-force/README.md) | 0 | 6 | 1 | 0 |
| [Army](../army/README.md) | 0 | 8 | 0 | 1 |
| [Arms manufacturers](../arms-manufacturers/README.md) | 0 | 8 | 3 | 0 |
| [Aviation](../aviation/README.md) | 12 | 0 | 1 | 1 |
| [Chemical industry](../chemical-industry/README.md) | 3 | 0 | 0 | 0 |
| [Civil and humanitarian](../civil-humanitarian/README.md) | 7 | 5 | 0 | 0 |
| [Coast guard](../coast-guard/README.md) | 1 | 0 | 1 | 0 |
| [Data centers](../datacenters/README.md) | 19 | 0 | 11 | 2 |
| [Electricity](../electricity/README.md) | 2 | 0 | 2 | 0 |
| [Financial institutions](../financial-institutions/README.md) | 0 | 15 | 4 | 1 |
| [Government](../government/README.md) | 0 | 16 | 2 | 4 |
| [Intelligence organisations](../intelligence-organisations/README.md) | 0 | 18 | 6 | 0 |
| [Licit drugs](../licit-drugs/README.md) | 2 | 0 | 0 | 0 |
| [Marines](../marines/README.md) | 0 | 4 | 1 | 0 |
| [Media](../media/README.md) | 0 | 18 | 9 | 0 |
| [Microelectronics](../microelectronics/README.md) | 8 | 0 | 2 | 1 |
| [Military aviation](../military-aviation/README.md) | 0 | 4 | 1 | 0 |
| [Navy](../navy/README.md) | 0 | 5 | 1 | 0 |
| [Oil refining](../oil-refining/README.md) | 4 | 0 | 1 | 0 |
| [Satellite communications](../satellite-communications/README.md) | 5 | 0 | 0 | 0 |
| [Satellite navigation](../satellite-navigation/README.md) | 6 | 0 | 2 | 0 |
| [Seismic](../seismic/README.md) | 0 | 3 | 1 | 0 |
| [Social media](../social-media/README.md) | 0 | 4 | 1 | 0 |
| [Space force](../space-force/README.md) | 0 | 5 | 2 | 0 |
| [Telecom](../telecom/README.md) | 16 | 0 | 2 | 2 |
| [Transport](../transport/README.md) | 25 | 1 | 7 | 0 |
| [Water supply](../water-supply/README.md) | 4 | 0 | 1 | 0 |

## Exercise · When can we share?

**Participant task.** Search for `0008` and set **As of** to 2025-02-03, 2025-02-07, 2025-03-03 and 2025-03-10 in turn. Identify the assigned teams, the publications available at each stage and the first assessment suitable for a bulletin. Compare the result with INC-2025-0098 at year end.

**Facilitator check.** Asterin CERT and Utilities CSIRT receive INC-2025-0008 on 3 February. Signal Loom’s IR-003 supports a provisional finding on 7 February. Northglass Labs’ IR-007 introduces a conflicting actor on 3 March. The Grid and Water ISAC can circulate the revised assessment AA-0008-3 on 10 March. The earlier claims remain in the history. In contrast, the desk leaves both identifiers open for INC-2025-0098. Quenari CERT and Care CSIRT retain the case and Civic Exchange issues no bulletin.

## MISP Galaxy

Version 4 preserves all 23 record UUIDs, assignments and memberships. Load the [covered collections](#coverage-by-extension), the [base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json), [cyber incidents](../cyber-incidents/README.md#misp-galaxy), [CTI providers and intelligence reports](../cti-reports/README.md#misp-galaxy), [attribution assessments](../attribution-assessments/README.md#misp-galaxy) and their dependencies. Import the [Galaxy definition](galaxies/exercise-world-response-teams.json) and [cluster collection](clusters/exercise-world-response-teams.json).

| Source | Relationship | Destination |
|---|---|---|
| National CERT | `operates-in` | Base country and matching atlas polygon |
| CERT and CSIRT | `assigned` | Incident handled by the pair |
| CERT, CSIRT and community | `covers` | Distinct affected records in assigned cases for teams or approved bulletins for communities |
| CERT, CSIRT and community | `examines` | Distinct DNS subjects in assigned cases for teams or approved bulletins for communities |
| Community | `uses` | One independent DNS tabletop exercise |
| National CERT | `withholds` | Eligible assessment refused on its assessment date |
| National CERT | `consults` | Ministry responsible for the affected portal or municipal office when the ministry decides |
| Community | `liaises-with` | One government and one finance exercise contact |
| CERT and CSIRT | `coordinates-with` | Partner team in both directions |
| CERT and CSIRT | `member-of` | Sector community |
| CSIRT and community | `operator-of`, `operated-by` | Reciprocal governance links |
| CERT | `uses` | Every assessment revision of its assigned cases |
| CSIRT | `uses`, `references` | Reports used and providers cited |
| Community | `shares` | Assessment summarized for members |
| Community | `references` | Incident, reports and providers behind a member bulletin |

Read `meta.dns-duty` for each desk’s remit or the community’s exercise prompt. The 136 `examines` links comprise 40 CERT links, 64 CSIRT links and 32 community links. The six tabletop links grant no access to the underlying cases.

The six desks with a refusal each identify one assessment through `withheld-assessment-id` and `withholds`. The `refusal-authority` names the GovCERT role or the ministry ID. Read `refusal-reason` and `reconsideration` for the decision and the conditions for review. The community receives no `shares` link or citations from a refused case. An organization can appear in another approved bulletin, so check the exact assessment UUID.

Join records by UUID. The `response-id` labels identify the teams and communities. The `sector-extension` list defines a CSIRT’s remit. Community records specify `community-type`, `audience` and `sharing-status`. To reconstruct a single bulletin, follow `shares` to the assessment and use its incident and source links. The community’s references combine all its bulletins and count a shared source only once.

The [relationship guide](../../relationships/README.md#response-teams-and-information-sharing) explains the checks and generated views.
