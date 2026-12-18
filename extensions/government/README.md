# Government and public administration on Nacre

Neruva’s portal for port worker travel passes stops accepting applications. Brinax asks for the next update time and wants to verify a worker’s residence certificate. Can the two offices handle both requests under the same agreement?

[Compare countries](../../relationships/government.html) · [Explore relationships](../../relationships/explorer.html?extension=government) · [Trace service dependencies in Pivotick](../../relationships/pivotick.html?extension=government&extension=response-teams&extension=telecom&scope=inside)

[![Portal outage notices and residence certificate checks for every country pair](../../relationships/government.svg)](../../relationships/government.svg)

## Read the agreements

Each of the 45 country pairs has one bilateral review with two independent decisions. Select a cell in either matrix to see the review, the reason for the decisions and both national directories. The row and column numbers follow the [country index](../../README.md#country-index). The diagonal marks domestic business.

| Decision | Outage notices | Certificate checks | Action |
|---|---:|---:|---|
| A · Agreement | 31 | 21 | Use the agreed channel for the specified purpose. |
| N · No agreement | 11 | 19 | Refer the request to the ministry. No direct channel exists for this purpose. |
| S · Suspended | 3 | 5 | Hold the exchange until the ministries restore the arrangement. |

An outage notice gives the service status and the next update time. A registry can answer a validity check on a presented residence certificate with yes or no. The parties keep application files, personal records and internal incident reports local. Both decisions apply in both directions. A third country cannot pass on a request under its own agreements.

These fictional arrangements cover public administration only. The [intelligence services](../intelligence-organisations/README.md) have separate rules. An agreement says nothing about network availability or the cause of an outage.

## National directory

Each ministry operates one portal and maintains contact with its [national CERT](../response-teams/README.md). Each capital’s municipal office takes applications, consults the national registry and keeps a dated paper queue during outages. Follow the portal’s [telecom provider](../telecom/README.md) to check local dependencies.

| Country | Portal | Civil registry | Municipal service |
|---|---|---|---|
| 01 Asterin Union | Union Window | Northern Civil Register | Heating allowances |
| 02 Soreth Dominion | Polar Counter | Polar Registry Office | Winter food vouchers |
| 03 Caelum Protectorate | Mesa Access | Plateau Civil Register | Mountain relay work permits |
| 04 Orinthia | Island Window | Sound Registry Office | Patient travel grants |
| 05 Velkar Republic | Basin Direct | Basin Civil Register | Household tax rebates |
| 06 Thyros Commonwealth | Steppe Desk | Steppe Registry Office | Seasonal haulage permits |
| 07 Ilyndor | Corridor Connect | Corridor Civil Register | Temporary residence |
| 08 Neruva Federation | Delta Gateway Services | Delta Registry Office | Port worker travel passes |
| 09 Brinax Collective | Tidefront Online | Coastal Civil Register | Ferry fare concessions |
| 10 Quenari League | Orchard Window | Equator Registry Office | Harvest worker allowances |

## Exercise · A delayed crossing

1. At 09:05 UTC Neruva Prime starts its paper queue. A rumour blames the carrier. Use [GA-08-09](../../relationships/government.html?review=GA-08-09) to draft an update for Brinax with a 09:30 follow-up. Identify the domestic team that should investigate.
2. At 09:15 Brinax asks the same desk for a certificate check. Compare [GA-07-08](../../relationships/government.html?review=GA-07-08) and [GA-07-09](../../relationships/government.html?review=GA-07-09). Could Ilyndor relay the request?
3. At 09:30 the municipal office confirms the queue is moving again but has no diagnosis. Update Brinax. Decide whether Quenari can receive the same direct notice under [GA-08-10](../../relationships/government.html?review=GA-08-10).

**Facilitator check.** Neruva can notify Brinax of the interruption and recovery. Its ministry contacts CE-05 Neruva CERT. DeltaReach supplies connectivity, but the dependency alone establishes no fault. Brinax has no agreement for a direct certificate check. Ilyndor can check certificates with Neruva for its own business, and its arrangement with Brinax is suspended. Neither arrangement allows relaying the request. Quenari and Neruva have no agreement for either service.

## MISP Galaxy

[Galaxy definition](galaxies/exercise-world-government.json) · [Cluster collection](clusters/exercise-world-government.json) · [Relationship guide](../../relationships/README.md#government-and-public-administration)

Load the base world, response teams and telecom collections with their dependencies, then import the matching `exercise-world-government` pair. Join records by UUID. Use `government-id` for exercise labels. These records do not change MISP sharing permissions.

- GM ministries, MO municipal offices, CR civil registries and GP portals use `operates-in` and the existing atlas country UUID for jurisdiction. The polygon identifies the country, without specifying a building location.
- Municipal offices and registries use `reports-to` for their ministry. The office `uses` its portal and `consults` its registry. The portal records `operated-by` and `uses-telecom-provider`. The ministry `liaises-with` its CERT.
- GA reviews link both countries through `references` and both ministries through `documents`. Read `outage-notices` and `certificate-checks` to distinguish a suspension from a missing agreement. Only active decisions create reciprocal `cooperates-with` links between the relevant portals or registries.
