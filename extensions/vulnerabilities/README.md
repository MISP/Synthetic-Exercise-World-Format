# Nacre software and hardware vulnerabilities

[Open the vulnerability register](../../relationships/vulnerabilities.html) · [Explore the relationships](../../relationships/explorer.html?extension=vulnerabilities)

Two reports from Equator Media Vault name Copper Drift. A new advisory cites both reports. Should the desk combine the actor records or change its advice to the archive team?

The register contains **seven software and six hardware advisories** for the fictional 2025 exercise. The [GCVE directory](https://gcve.eu/gna/65534/) assigns GNA 65534 to Synthetic Exercise World. Each identifier follows the [GCVE convention](https://gcve.eu/about/) with the exercise year and a five-digit local number, for example `GCVE-65534-2025-00001`. The dates belong to the scenario. The advisories describe fictional products and make no claims about real vulnerabilities.

[![Thirteen Nacre advisories with versions, impact, severity, incidents and DNS subjects](../../relationships/vulnerabilities.svg)](../../relationships/vulnerabilities.svg)

## Read the register

Select a row or choose **Matching advisories** for the recommended action and two reports that prompted a product review. The advisory lists the original campaign target for each case. Follow an incident ID to see the secondary impact, campaign, attribution confidence and investigation status. The chart abbreviates each incident to the last four digits of `INC-2025-NNNN`.

- **Affected** and **Fixed** identify specific software releases or hardware revisions. Check the installed version before recommending an update or replacement. The list makes no assumptions about intermediate versions.
- **Impact** identifies the primary security concern. **Severity** is a qualitative exercise rating. Incident severity measures recovery time separately.
- **Published through** includes the selected day. Actor, campaign, DNS subject and DNS observation filters must all match the same incident. **Download CSV** keeps both cases, with UUIDs and a `matches_case_filters` flag for each row.
- **DNS subjects** appear in incident order. Select a row to compare each observation with the product review and follow the campaign link. For example, [Lumen L4 CPU](../../relationships/vulnerabilities.html?gcve=GCVE-65534-2025-00009) shows Pearl at Basin twice. The first incident recorded slow referrals and the second recorded a current answer. Both concern one instance. Neither measures the accuracy of the processor’s calculations.

## Exercise · Two reports, one codename

**Participant task.** Equator Media Vault runs Reedcut Archive 3.2.0. Search for `Reedcut` and compare the register on 5 and 6 May 2025. Identify the first day the desk can recommend a correction. Compare the actor IDs in the two reports and explain what the citations establish.

**Facilitator check.** The advisory appears on 6 May. Recommend version 3.2.1 and review access to withdrawn recordings. INC-2025-0002 names TA-709 with low confidence and remains disputed. INC-2025-0048 names TA-719 with medium confidence and is closed. Both use the codename Copper Drift. Keep the two UUIDs separate. Neither report establishes exploitation of the archive flaw.

## Exercise · A compromised resolver release

**Participant task.** Two operators report slow DNS validation. Compare [April Dispatch](../../relationships/campaigns.html?campaign=NC-15) with [Pale Relay](../../relationships/campaigns.html?campaign=NC-04). What can you tell each operator on 15 May? On 16 May, open the [Shoal Recursor advisory](../../relationships/vulnerabilities.html?gcve=GCVE-65534-2025-00013). Decide which operator needs a replacement release and what evidence you need before closing the review.

| Incident | Resolver | Inventory at the time of the incident |
|---|---|---|
| [INC-2025-0036](../../relationships/incidents.html?incident=INC-2025-0036) · 2 April | RC-08 · Neruva | DeltaReach verified the previous approved release, 4.7.0. |
| [INC-2025-0050](../../relationships/incidents.html?incident=INC-2025-0050) · 8 May | RC-03 · Caelum | BlueBridge Networks matched its installed library to the withdrawn 4.7.1 distribution. |

**Facilitator check.** Until 16 May the incident records establish delays only. That day Lagoon Packet Works confirms that its distributed package contains an unauthorized change to the bundled validation library. BlueBridge should preserve the package records, replace 4.7.1 with the verified 4.7.2 rebuild and check DNSSEC validation and expected answers against a trusted reference. DeltaReach should investigate the April timeout separately. The inventories establish exposure at one resolver. The cause of the delays and responsibility for the software supply-chain compromise remain open.

Follow the [software evidence](../../relationships/campaigns.html?view=software&evidence=supply) to see which incidents mention Lilac Folio and Ochre Bell. The [catalogue exercise](../malware-tools/README.md#exercise--who-altered-the-resolver-package) asks whether either family can be linked to the alteration.

## MISP Galaxy

Load [cyber incidents](../cyber-incidents/README.md#misp-galaxy) and their dependencies, including [DNS infrastructure](../dns/README.md#misp-galaxy), [threat actor profiles](../threat-actors/README.md#misp-galaxy), [campaigns](../campaigns/README.md#misp-galaxy) and [microelectronics products](../microelectronics/README.md#misp-galaxy). Import the [Galaxy definition](galaxies/exercise-world-vulnerabilities.json) and [cluster collection](clusters/exercise-world-vulnerabilities.json) under `exercise-world-vulnerabilities`.

| Relationship | Count | Destination |
|---|---:|---|
| `references` | 26 | Incidents that prompted the review |
| `mentions` | 26 | Actor profiles named by the cited incidents |
| `associated-with` | 26 | Campaigns containing the cited incidents |
| `examines` | 25 | Distinct DNS subjects per advisory, spanning 22 DNS records |
| `observed-at` | 1 | Resolver with confirmed deployment of the affected release |
| `affects` | 6 | Hardware products identified by their microelectronics UUIDs |

Join records by UUID. Use `gcve-id` for the public exercise label and `entity-type` to distinguish `software-vulnerability` from `hardware-vulnerability`. Each advisory records `product`, `affected-version`, `fixed-version`, `published-date`, `security-impact`, `severity` and synthetic mapping status. Software product names belong to this register. The tools mentioned in incident reports have a separate role.

Each `dns-review` explains what the cited observations establish. The Shoal advisory adds a supplier notice, component, deployment and comparison evidence, comparison version and recovery check. Match `deployment-incident` to the cited incident ID to identify the affected resolver. The CSV includes its UUID in `observed_at_uuid`. Blank inventory fields mean no deployment evidence is recorded.

Follow each incident’s `attributed-to` and `part-of` links to pair an actor with a campaign. The advisory groups these references by role. Their order carries no meaning. The [relationship guide](../../relationships/README.md#software-and-hardware-vulnerabilities) describes the checks.
