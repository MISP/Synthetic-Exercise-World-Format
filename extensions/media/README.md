# Nacre media companies and interference

[Open the media review desk](../../relationships/media.html) · [Explore relationships](../../relationships/explorer.html?extension=media)

Two newsrooms receive clearance notices. Both carry receipt H17. One appears under a wire service masthead and the other looks like a radio transcript. A single intelligence report covers both incidents. What would let an editor connect the notices and issue a correction?

The 2025 exercise includes **12 companies operating 12 outlets across all ten countries**. Sixteen newsroom leads connect to existing cyber incidents. Some reviews uncover coordinated disinformation, others find an honest mistake or an unsupported allegation. A correct story can also come under pressure.

The [social media exercise](../social-media/README.md) pairs each lead with an account on a fictional platform. [Compare the H17 accounts](../../relationships/social.html?case=SR-04) to see when the investigators can link a profile to a campaign and when they can name an operator.

Each review also has a [post trail](../social-posts/README.md). Compare when the newsroom reached its finding with when a correction appeared on each platform.

## Work the desk

Start with **Show facilitator findings** cleared. Search for a case, phrase, receipt or incident. Select a lead to inspect the newsroom observation, original incident, available CTI report and company relationships. The supply contracts and cultural features are background shared throughout the exercise.

**As of** includes the selected day. A lead appears on its first sighting. A report appears on its publication date. With findings enabled, a decision appears on its review date. The CSV follows the same filters and includes UUIDs for joining records. A blank date includes the full year.

For a blind exercise, give participants a CSV with findings hidden. The standalone page contains the complete dataset. Its linked registers, source JSON, relationship graph and printable chart can reveal later evidence.

## Newsroom directory

| Outlet | Operator | Country | Format |
|---|---|---|---|
| Equator Wire | QuantumMatrix Labs | Quenari League | News agency |
| Orchard FM | QuantumNimbus Labs | Quenari League | Radio |
| Southlight TV | QuantumBeacon Labs | Quenari League | Television |
| Northline Daily | Northline Press | Asterin Union | Newspaper |
| Ledger Review | Basin Ledger Group | Velkar Republic | Business journal |
| Cairn Radio | Cairn Public Media | Caelum Protectorate | Public radio |
| Island Record | Sound House Media | Orinthia | Digital news |
| Steppe Post | Longmile Publishing | Thyros Commonwealth | Newspaper |
| Junction FM | Crossway Audio | Ilyndor | Radio |
| Delta Dispatch | Estuary Bulletin Co | Neruva Federation | News agency |
| Quay TV | Breakwater Studios | Brinax Collective | Television |
| Polar Journal | Icebridge Cooperative | Soreth Dominion | Cooperative press |

Company locations reuse the home country polygons in the [geographic atlas](../../geography/README.md). The three Quenari operators reuse the base companies through `models-role-of`. QuantumMatrix Labs also operates the [Equator Media Vault](../datacenters/README.md). The company’s newsroom role and the facility have distinct UUIDs.

Each outlet has one cultural feature. For example, Delta Dispatch publishes personal essays by port workers mentioning the Talmurevi Accord. The feature describes a topic. It says nothing about the identity or beliefs of the staff, audience or people responsible for interference. The [Communities of Nacre](../communities/README.md) are invented examples.

## Exercises

Run the H17 case in MISP 3.0.2 with [NACRE-04 · Who cleared Delta Port?](../../misp-exercise/media-review.md) The starter event and three updates let a reviewer challenge the draft before seeing the newsroom findings.

**Two clearances.** Search for `H17` on 6 February, 28 February, 4 March and 6 March 2025. Record what changed at each step. Which incidents are involved? Count independent reports. Request a check against the outlets’ publication records before deciding whether the notices belong together.

**Follow the money.** Select Estuary Memory as commercial partner. Compare the wire, radio and port desks. Check their purchases and cultural features. Which observations establish a common supplier? What further evidence would justify a claim of interference?

**A marketing claim.** In [MR-03](../../relationships/media.html?case=MR-03), compare IR-003 with the incident register. Decide whether a discrepancy in a publisher’s recovery figure identifies the author of an unsigned clipping.

## Facilitator key

[![Media reviews by date, outlet, incident, source report, finding and disinformation campaign](../../relationships/media.svg)](../../relationships/media.svg)

- **H17.** MR-04 appears first, followed by MR-07. INC-2025-0010 and INC-2025-0021 share IR-009 from 4 March. On 6 March the order and newsroom logs establish MD-01, *Borrowed Seal*. The two affected outlets are Delta Dispatch and Junction FM. Neither authorised the notices.
- **Supplier.** Equator Wire, Cairn Radio and Delta Dispatch purchase storage from Estuary Memory. MR-01 records an error, MR-02 documents editorial pressure and MR-04 belongs to MD-01. No review identifies the supplier as responsible.
- **Clipping.** IR-003 overstates the recovery time for INC-2025-0008. The missing publication details leave MR-03 unresolved. Preserve both the source claim and the register value.
- **Other campaigns.** Pair the two R42 permissions in MD-02, *Open Reel*. For MD-03, *False Calendar*, match C08 across MR-14 and MR-16. MR-15 also concerns scheduling but lacks the placement evidence. It stays unresolved.

The desk found six cases of disinformation, three attempts at editorial pressure, two errors, two verified reports and three unresolved leads. A finding concerns the newsroom lead only. The underlying incident’s actor, campaign and confidence remain separate.

## MISP Galaxy

Load the base world and the linked extensions below with their dependencies. Import the [Galaxy definition](galaxies/exercise-world-media.json) and [cluster collection](clusters/exercise-world-media.json) under `exercise-world-media`. Join records by UUID. The `media-id` labels identify companies (MC), outlets (MO), reviews (MR) and disinformation campaigns (MD).

| Source | Relationship | Destination |
|---|---|---|
| Company | `operates-from`, `models-role-of` | 12 headquarters across ten countries and three existing base company identities |
| Company | `uses-telecom-provider` | 12 access contracts with [telecom operators](../telecom/README.md) |
| Company | `business-relations` | Six contracts with [data center companies](../datacenters/README.md) and six with [electronics companies](../microelectronics/README.md). The `contract` field names the purchase. |
| Outlet | `operated-by`, `mentions` | One operator and one [community](../communities/README.md) per outlet. See `feature` for the context. |
| Review | `affects`, `documents`, `references` | One outlet, one [incident](../cyber-incidents/README.md) and one [CTI report](../cti-reports/README.md) citing that incident |
| Review | `part-of` | Six reviews linked to the three disinformation campaigns |
| Campaign | `targets` | Two affected outlets per campaign |

The [Nacre Almanac](../nuclear-arsenals/README.md) indexes Equator Wire. Its index entry records an editorial reference.
