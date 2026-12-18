# Intelligence organisations of Nacre

A refrigeration failure threatens deliveries to Soreth. Asterin can send a civilian warning. Can its military desk send the same warning? Can Soreth reply with an estimate of delayed consignments?

[Open the cooperation matrix](../../relationships/intelligence.html) · [Explore relationships](../../relationships/explorer.html?extension=intelligence-organisations) · [Compare seven collections in Pivotick](../../relationships/pivotick.html?extension=intelligence-organisations&extension=response-teams&extension=financial-institutions&extension=army&extension=navy&extension=air-force&extension=space-force&scope=inside)

[![Civilian and military cooperation between the ten countries of Nacre](../../relationships/intelligence.svg)](../../relationships/intelligence.svg)

## Read the two matrices

Read from the sender’s row to the recipient’s column. The diagonal marks the home country. Each of the 24 bilateral reviews covers both directions between civilian services and separately between military services. Cross-service transfers fall outside these reviews.

| Mark | Direct cooperation | What the sender may release |
|---|---|---|
| I | Impact summaries | A service alert or an aggregate estimate of the disruption |
| A | Alerts only | A warning that a service is disrupted |
| S | Suspended | Hold direct exchanges while the arrangement is paused |
| N | No agreement | Neither product has an agreed channel |
| ? | Unassessed | Seek a decision. The register gives no authority for either product |

The 21 unassessed pairs have no recorded review. Keep them separate from a documented refusal or suspension. An eligible decision gives permission for a service to share its own product. It records no transmission.

## National services

Each country has one civilian and one military service. The military desks coordinate with a formation in the [army](../army/README.md), [navy](../navy/README.md), [air force](../air-force/README.md) or [space force](../space-force/README.md). Their atlas references identify the country of operation.

| Country | Civilian service | Military service |
|---|---|---|
| Asterin Union | CI-01 · Northern Continuity Bureau | MI-01 · Northern Defence Analysis Office |
| Soreth Dominion | CI-02 · Polar Civil Assessment Service | MI-02 · Northern Fleet Intelligence Desk |
| Caelum Protectorate | CI-03 · Plateau Information Office | MI-03 · Mesa Air Intelligence Branch |
| Orinthia | CI-04 · Sound Research Intelligence Bureau | MI-04 · Sound Maritime Analysis Office |
| Velkar Republic | CI-05 · Basin Economic Intelligence Service | MI-05 · Basin Defence Assessment Staff |
| Thyros Commonwealth | CI-06 · Steppe Civil Intelligence Bureau | MI-06 · Steppe Field Assessment Office |
| Ilyndor | CI-07 · Corridor Assessment Secretariat | MI-07 · Territorial Reserve Intelligence Desk |
| Neruva Federation | CI-08 · Delta Civil Intelligence Office | MI-08 · Delta Naval Intelligence Staff |
| Brinax Collective | CI-09 · Coastal Infrastructure Bureau | MI-09 · Cooperative Fleet Analysis Desk |
| Quenari League | CI-10 · Equatorial Analysis Service | MI-10 · Land Reserve Intelligence Office |

## Community bulletins

Every service has a national CERT contact and at least one sector CSIRT contact. Follow the [response teams](../response-teams/README.md) for SC-01 through SC-06 and [financial institutions](../financial-institutions/README.md) for Finance CSIRT (SC-07). MI-07 and MI-10 have contacts only. The other 18 services hold 26 memberships across seven communities.

Check the [sector rosters](../../relationships/sharing.html) and the [Financial ISAC](../../relationships/finance.html?view=members) for approved member bulletins. A liaison can coordinate a response. Membership permits receipt of the community’s published notices. Neither grants access to working notes, onward distribution rights or a separate bilateral channel.

## Exercise for two desks

1. Open ID-01. Give the sender a disruption warning and ask the recipient to propose a reply with the expected impact. Compare ID-02 and ID-03 before revealing the decision.
2. Open ID-06 and ID-08. Find a shared community in each pair. Ask whether the sender can deliver a separate alert directly to the other member.
3. Open ID-07 and switch from military to civilian. Explain which part of the review changed.

**Facilitator check.** IC-01 allows the Asterin civilian alert. The Soreth estimate exceeds the civilian limit and military exchanges are suspended. The Compute Exchange members in ID-06 have a suspension. The Grid and Water ISAC members in ID-08 have no direct agreement. In ID-07, Brinax can issue a military warning to Orinthia even though their civilian services have no agreement.

## MISP Galaxy

[Galaxy definition](galaxies/exercise-world-intelligence-organisations.json) · [Cluster records](clusters/exercise-world-intelligence-organisations.json) · [Relationship guide](../../relationships/README.md#intelligence-organisations)

Install the matching galaxy and cluster together. Join by UUID and use `intelligence-id` for exercise labels. These fictional decisions do not configure MISP permissions.

- CI and MI records use `operates-in`, `coordinates-with`, `liaises-with` and `member-of` for country, defence, contact and membership links. Only active pairs have reciprocal `cooperates-with` links.
- IC reviews use `references` for the two countries and `documents` for the four services. Read the scope for each branch before selecting a product.
- ID decisions identify the sender with `authored-by`, the proposed recipient with `references` and the review with `based-on`. Only eligible decisions carry `releasable-to`.
