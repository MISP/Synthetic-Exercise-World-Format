# Nacre software and hardware vulnerabilities

[Open the vulnerability register](../../relationships/vulnerabilities.html) · [Explore the relationships](../../relationships/explorer.html?extension=vulnerabilities)

Two reports from Equator Media Vault name Copper Drift. A new advisory cites both reports. Should the desk combine the actor records or change its advice to the archive team?

The register contains **six software and six hardware advisories** for the fictional 2025 exercise. The [GCVE directory](https://gcve.eu/gna/65534/) assigns GNA 65534 to Synthetic Exercise World. Each identifier follows the [GCVE convention](https://gcve.eu/about/) with the exercise year and a five-digit local number, for example `GCVE-65534-2025-00001`. The dates belong to the scenario. The advisories describe fictional products and make no claims about real vulnerabilities.

[![Twelve Nacre advisories with affected and fixed versions, security impact, severity and incident references](../../relationships/vulnerabilities.svg)](../../relationships/vulnerabilities.svg)

## Read the register

Select a row or choose **Matching advisories** for the recommended action and two reports that prompted a product review. The advisory lists the original campaign target for each case. Follow an incident ID to see the secondary impact, campaign, attribution confidence and investigation status. The chart abbreviates each incident to the last four digits of `INC-2025-NNNN`.

- **Affected** and **Fixed** identify specific software releases or hardware revisions. Check the installed version before recommending an update or replacement. The list makes no assumptions about intermediate versions.
- **Impact** identifies the primary security concern. **Severity** is a qualitative exercise rating. Incident severity measures recovery time separately.
- **Published through** includes the selected day. The actor filter keeps both cases for each matching advisory so a reviewer can check the other attribution. **Download CSV** exports one row per advisory and cited incident with the corresponding UUIDs.

## Exercise · Two reports, one codename

**Participant task.** Equator Media Vault runs Reedcut Archive 3.2.0. Search for `Reedcut` and compare the register on 5 and 6 May 2025. Identify the first day the desk can recommend a correction. Compare the actor IDs in the two reports and explain what the citations establish.

**Facilitator check.** The advisory appears on 6 May. Recommend version 3.2.1 and review access to withdrawn recordings. INC-2025-0002 names TA-709 with low confidence and remains disputed. INC-2025-0048 names TA-719 with medium confidence and is closed. Both use the codename Copper Drift. Keep the two UUIDs separate. Neither report establishes exploitation of the archive flaw.

## MISP Galaxy

Load [cyber incidents](../cyber-incidents/README.md#misp-galaxy) and their dependencies, including the [threat actor profiles](../threat-actors/README.md#misp-galaxy), [campaigns](../campaigns/README.md#misp-galaxy) and [microelectronics products](../microelectronics/README.md#misp-galaxy). Import the [Galaxy definition](galaxies/exercise-world-vulnerabilities.json) and [cluster collection](clusters/exercise-world-vulnerabilities.json) under `exercise-world-vulnerabilities`.

| Relationship | Count | Destination |
|---|---:|---|
| `references` | 24 | Incidents that prompted the review |
| `mentions` | 24 | Actor profiles named by the cited incidents |
| `associated-with` | 24 | Campaigns containing the cited incidents |
| `affects` | 6 | Hardware products identified by their microelectronics UUIDs |

Join records by UUID. Use `gcve-id` for the public exercise label and `entity-type` to distinguish `software-vulnerability` from `hardware-vulnerability`. Each advisory records `product`, `affected-version`, `fixed-version`, `published-date`, `security-impact`, `severity` and synthetic mapping status. Software product names belong to this register. The tools mentioned in incident reports have a separate role.

Follow each incident’s `attributed-to` and `part-of` links to pair an actor with a campaign. The advisory groups these references by role. Their order carries no meaning. The [relationship guide](../../relationships/README.md#software-and-hardware-vulnerabilities) describes the checks.
