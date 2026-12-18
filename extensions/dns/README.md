# Nacre DNS root servers and infrastructure

[Explore the map and tabletop exercises](../../relationships/dns.html) · [Browse the relationships](../../relationships/explorer.html?extension=dns)

Two root instances disappear at Delta Cloud Campus. Their carriers both report healthy backbones. Does Neruva need to suspend its public portal? Follow the facility dependencies, check what the resolver can still reach and decide what the national CERT should say.

[![Four Nacre DNS root identities with eight instances at seven facilities](../../relationships/dns.svg)](../../relationships/dns.svg)

This is a fictional Domain Name System (DNS) for closed tabletop exercises. All names below the private root use the reserved `.test` namespace. The anycast addresses use the documentation ranges `192.0.2.0/24` and `2001:db8::/32`. The exercises use supplied observations only. They require no DNS queries, traffic generation, configuration changes or real keys.

## Follow a lookup

Take a resident trying to reach **Mesa Access**, the Caelum public portal.

1. The resident asks the BlueBridge Networks validating resolver (`RC-03`) for `portal.caelum.test.`. A usable cached answer can satisfy the request immediately. The 20 example service names have a 300-second time to live. Delegations and signatures have separate lifetimes.
2. On a cold lookup, the resolver can ask a root identity for a referral. The root zone (`DZ-00`) points it to `test.` (`DZ-11`). The directory authorities at Basin and Tideport point it to `caelum.test.` (`DZ-03`).
3. The Caelum Name Registry and BlueBridge Networks each operate an authority for the domestic zone. Either can supply the portal answer. The registry also maintains the zone containing `bank.caelum.test.` for Plateau Custody Bank.
4. The resolver uses the council’s root trust anchor (`DT-01`), the parents’ delegation signer (DS) records and signed zone data to validate the answer. A valid DNSSEC chain establishes the origin and integrity of the signed data. It cannot tell the analyst whether a change was approved, whether the portal works or whether a payment cleared.

Each country has a registry, two domestic authorities, a validating resolver, a [government portal](../government/README.md) and a [bank](../financial-institutions/README.md). The resolver represents a domestic user’s perspective. A service owner may use other resolvers.

**Soreth and Thyros** have no shared transit in the [telecom model](../telecom/README.md). Their registries import signed copies of both parent zones for domestic lookup. Soreth’s research circuit carries private research traffic. Thyros uses domestic backhaul. The local copies still require authenticated refreshes, an accurate clock and valid signatures. Other countries can use all four root identities.

## Read the site dependencies

The Nacre Names Council approves root changes. Four operators independently serve the same root zone. Each identity advertises one pair of anycast addresses at two facilities. Routing selects the answering site. Geographic distance alone cannot predict it.

| Identity | Instance | Facility | Carrier | Circuit | Normal feed |
|---|---|---|---|---|---|
| Pearl | RI-01 | Basin | BasinLink | C01 | E01 |
| Pearl | RI-02 | Delta | DeltaReach | C09 | E07 |
| Mica | RI-03 | Plateau | BlueBridge Networks | C03 | E03 |
| Mica | RI-04 | Tideport | Tidegrid Fiber | C11 | E08 |
| Reef | RI-05 | Corridor | Corridor Exchange | C05 | E04 |
| Reef | RI-06 | Sound | Pelagic Radio | C07 | E06 |
| Opal | RI-07 | Equator | Equator Air | C14 | E10 |
| Opal | RI-08 | Delta | Tidegrid Fiber | C10 | E07 |

The map uses the [data centers’](../datacenters/README.md) atlas coordinates. At Delta, C09 and C10 share `delta-entry` and the two instances depend on E07. Follow the feed to its [electricity distribution area](../electricity/README.md). A common dependency can explain simultaneous failures. Establish the outage scope separately for the local instances, remote peers, cached answers and applications.

## Trace historical DNS observations

The [actor profiles](../threat-actors/README.md) and [campaigns](../campaigns/README.md#dns-observations) identify reported targets. The [incident register](../cyber-incidents/README.md#dns-evidence) records observations separately from the two impact links. The [CTI reports](../cti-reports/README.md#trace-coverage-across-extensions) preserve the source of each observation.

For example, compare [Blue Receipt](../../relationships/incidents.html?campaign=NC-02) with [Basin Ledger](../../relationships/incidents.html?campaign=NC-12). Both examine Pearl at Basin. Compare the desk, timing and peer observations before inferring a common cause. The four collections contribute 280 incoming links to 34 DNS records.

The [assessment desk](../attribution-assessments/README.md#assess-dns-evidence) adds an interpretation for each of the 172 dated revisions. The [sharing matrix](../../relationships/sharing.html?extension=dns) shows the observation at intake and the later decision about circulation. The 23 response and community records add 136 links to DNS subjects and six links to independent exercises. Follow the [community exercise guide](../response-teams/README.md#dns-checks-and-community-exercises) to practise a refusal without distributing a case file.

The [software and hardware advisories](../vulnerabilities/README.md) add 25 review links to 22 DNS records. One additional link records confirmed deployment of the affected [Shoal Recursor release](../../relationships/vulnerabilities.html?gcve=GCVE-65534-2025-00013) at RC-03. Compare the inventory at RC-08 before grouping the two delays.

The [malware and tool catalogue](../malware-tools/README.md) adds 74 links to the 34 DNS records examined in those software reports. Compare the [two resolver inventories](../../relationships/campaigns.html?view=software&evidence=supply) with the software named in each incident before assessing responsibility for the altered release.

## Run a tabletop exercise

Select an exercise and download the **player brief**. Give players the CSV, which contains the report, hypothesis, evidence and contacts. Keep the interactive page with the facilitator because the complete notes are embedded in it. The cases are independent of Nacre’s historical incident timeline.

| Case | Service | Question for the team |
|---|---|---|
| [DX-01](../../relationships/dns.html?case=DX-01#exercise) | Union Window | Does a traffic surge establish denial of service across the root? |
| [DX-02](../../relationships/dns.html?case=DX-02#exercise) | Tundra Mutual | What distinguishes stale signed data from tampering? |
| [DX-03](../../relationships/dns.html?case=DX-03#exercise) | Mesa Access | Can a signed delegation be unauthorized? What can GovCERT release? |
| [DX-04](../../relationships/dns.html?case=DX-04#exercise) | Sound Bank | Is a different answer evidence of cache poisoning? |
| [DX-05](../../relationships/dns.html?case=DX-05#exercise) | HelixCore Bank | Does a missing anchor establish substitution? |
| [DX-06](../../relationships/dns.html?case=DX-06#exercise) | Steppe Desk | Which time reference should the resolver trust? |
| [DX-07](../../relationships/dns.html?case=DX-07#exercise) | Corridor Trust | Does an anycast site change establish route diversion? |
| [DX-08](../../relationships/dns.html?case=DX-08#exercise) | Delta Gateway Services | Why might two carriers lose service together? |
| [DX-09](../../relationships/dns.html?case=DX-09#exercise) | Tideport Savings | What does an altered DNS record tell us about payment integrity? |
| [DX-10](../../relationships/dns.html?case=DX-10#exercise) | Orchard Window | Who can authenticate a shutdown notice? |

Ask for a short situation report identifying the affected layer, evidence for and against the proposed cause, remaining uncertainty, a recovery check and an authorized audience. Reveal the facilitator notes after the team commits to a decision. Award one point for each of those five elements. An unresolved cause can earn full credit.

Use the [response teams](../response-teams/README.md) to assign roles. Each case goes to the national CERT, which also acts as GovCERT, and involves Connectivity CSIRT. Bank cases also involve Finance CSIRT. In DX-03 GovCERT withholds the change log pending registry clearance. Ask the team to draft a useful availability notice without disclosing the restricted evidence.

## MISP Galaxy

Load the [base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) and the six linked extensions for the external references. Import the [galaxy definition](galaxies/exercise-world-dns.json) and [cluster collection](clusters/exercise-world-dns.json) as `exercise-world-dns`. Use UUIDs for joins. The short `meta.dns-id` values are exercise labels.

The 104 records contain 243 internal links, ten country links and 122 references to other extensions. Follow `delegates-to` and `served-by` from zones, `has-instance` from root identities, and `hosted-at`, `connected-via` and `powered-via` from instances. A resolver `trusts` the anchor and either `uses-root` or `uses-local-copy`. An exercise `examines` a DNS component and `concerns` a service name. Its `reports-to` and `coordinates-with` links identify the response desks. Hypotheses are claims for players to assess. Findings and sharing decisions apply only to that case.

[Nacre atlas v2](../../geography/README.md#coordinate-reference) · [CC BY 4.0](../../LICENSE)
