# Nacre CERTs, CSIRTs and information sharing

[Explore the sharing matrix](../../relationships/sharing.html) · [Inspect the relationships](../../relationships/explorer.html?extension=response-teams)

Northwind Farms reported a disruption on 3 February. Two publishers later disagreed about the actor. Who should see each assessment, and when can the Grid and Water ISAC issue a bulletin?

In this exercise a **computer emergency response team (CERT)** coordinates intake and follows the attribution history. A **computer security incident response team (CSIRT)** reviews the sector evidence and the publishers behind it. Each of the 120 incidents has one team of each kind. These roles are conventions for Nacre. The terms overlap in practice.

[![CERT and sector CSIRT matrix showing incident and member bulletin counts for 37 team pairs](../../relationships/sharing.svg)](../../relationships/sharing.svg)

## Read the matrix

Read across a row to see a CERT’s partners. Each cell gives the number of incidents assigned to that pair followed by the number with a member bulletin. A dash means no assignment. A zero on the right means the pair worked on a case without circulating its assessment.

Select a cell and choose a matching incident. Expand **members** to see the community roster. Follow a source report or an assessment to inspect the evidence. **Clear teams** removes the team and community selections. **Reset** clears all filters.

The **As of** date includes the selected day. A case enters the matrix on its incident reporting date. Assessment revisions and their sources appear as they become available. Source filters must match the same publication. The matrix keeps the other teams visible for comparison when a pair is selected. **Download CSV** exports one row per matching incident with the team, community, evidence and bulletin identifiers available by the cutoff.

## Coordination desks

National CERTs follow the country of the primary campaign target, regardless of the attributed actor’s origin. A named satellite ground facility stays with its country. The Orbital CERT coordinates the three services without a single national location, Swift LEO Mesh, Anchor GEO VSAT and Waymark Navigation Service.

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

Six CSIRTs cover the 15 extensions containing the primary targets. Secondary impacts in the [incident register](../cyber-incidents/README.md) leave the original assignments and bulletin audiences unchanged. Each operates one community. Three are information sharing and analysis centers (ISACs). The other three represent fictional MISP sharing groups. Each roster includes its sector CSIRT and every CERT that works with it during the exercise year.

| CSIRT | Constituency | Community | Cases | Bulletins |
|---|---|---|---:|---:|
| SC-01 · Utilities | Electricity and water | IX-01 · Grid and Water ISAC | 6 | 3 |
| SC-02 · Connectivity | Telecom, satellite communications and navigation | IX-02 · Signal Exchange | 27 | 6 |
| SC-03 · Transport | Aviation, transport and coast guard | IX-03 · Transit ISAC | 38 | 10 |
| SC-04 · Computing | Data centers and microelectronics | IX-04 · Compute Exchange | 27 | 16 |
| SC-05 · Industry | Agriculture, chemicals and oil refining | IX-05 · Supply ISAC | 13 | 3 |
| SC-06 · Care | Civil and humanitarian services and licit drugs | IX-06 · Civic Exchange | 9 | 0 |

The [financial institutions](../financial-institutions/README.md) extension adds Finance CSIRT and the Nacre Financial ISAC. Use the [finance desk](../../relationships/finance.html) to see their downstream service notices. The original matrix retains the team assigned to each incident.

The [intelligence organisations](../intelligence-organisations/README.md) add 24 memberships across these six communities. Their liaison contacts can coordinate with a team. Only members receive its approved bulletins. The assigned teams retain their original cases and working notes.

## Circulation rules

- **Awaiting assessment.** The assigned teams have the incident and no assessment yet.
- **Team pair only.** Provisional, contested and unresolved findings stay with the two assigned teams.
- **Member bulletin.** The community circulates a summary of an aligned, revised or retained finding on its assessment date. The bulletin cites its sources. Original reports and working notes stay with the pair.

The year ends with **38 member bulletins** and **82 cases held by the assigned teams**. Membership alone never triggers a bulletin. A reference records provenance and does not imply distribution or agreement with a publisher. These synthetic handling rules do not configure MISP permissions or send data. The view and CSV are facilitator resources containing case-level information, including material withheld from community members. Linked registers and the page source contain the full exercise year.

## Exercise · When can we share?

**Participant task.** Search for `0008` and set **As of** to 2025-02-03, 2025-02-07, 2025-03-03 and 2025-03-10 in turn. Identify the assigned teams, the publications available at each stage and the first assessment suitable for a bulletin. Compare the result with INC-2025-0098 at year end.

**Facilitator check.** Asterin CERT and Utilities CSIRT receive INC-2025-0008 on 3 February. Signal Loom’s IR-003 supports a provisional finding on 7 February. Northglass Labs’ IR-007 introduces a conflicting actor on 3 March. The Grid and Water ISAC can circulate the revised assessment AA-0008-3 on 10 March. The earlier claims remain in the history. In contrast, the desk leaves both identifiers open for INC-2025-0098. Quenari CERT and Care CSIRT retain the case and Civic Exchange issues no bulletin.

## MISP Galaxy

Load the [base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json), [cyber incidents](../cyber-incidents/README.md#misp-galaxy), [CTI providers and intelligence reports](../cti-reports/README.md#misp-galaxy), [attribution assessments](../attribution-assessments/README.md#misp-galaxy) and their dependencies. Import the [Galaxy definition](galaxies/exercise-world-response-teams.json) and [cluster collection](clusters/exercise-world-response-teams.json).

| Source | Relationship | Destination |
|---|---|---|
| National CERT | `operates-in` | Base country and matching atlas polygon |
| CERT and CSIRT | `assigned` | Incident handled by the pair |
| CERT and CSIRT | `coordinates-with` | Partner team in both directions |
| CERT and CSIRT | `member-of` | Sector community |
| CSIRT and community | `operator-of`, `operated-by` | Reciprocal governance links |
| CERT | `uses` | Every assessment revision of its assigned cases |
| CSIRT | `uses`, `references` | Reports used and providers cited |
| Community | `shares` | Assessment summarized for members |
| Community | `references` | Incident, reports and providers behind a member bulletin |

Join records by UUID. The `response-id` labels identify the teams and communities. The `sector-extension` list defines a CSIRT’s remit. Community records specify `community-type`, `audience` and `sharing-status`. To reconstruct a single bulletin, follow `shares` to the assessment and use its incident and source links. The community’s references combine all its bulletins and count a shared source only once.

The [relationship guide](../../relationships/README.md#response-teams-and-information-sharing) explains the checks and generated views.
