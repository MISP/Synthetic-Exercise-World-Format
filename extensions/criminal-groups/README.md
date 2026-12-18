# Criminal groups of Nacre

Two case files mention Silver Mantis and the same malware family, Mint Quarry. One names a confirmed operator of an illicit business. The other names a licence holder whose identity was stolen. How many groups, actors and operators should appear in the final briefing?

[Explore the relationships](../../relationships/explorer.html?extension=criminal-groups) · [Open the groups in Pivotick](../../relationships/pivotick.html?extension=criminal-groups) · [View the full chart](../../relationships/criminal-groups.svg)

[![Six fictional criminal groups paired by shared actor names, with separate producer, campaign, incident and report references](../../relationships/criminal-groups.svg)](../../relationships/criminal-groups.svg)

## Group register

Each group has a documented partnership with one [threat actor](../threat-actors/README.md). The group and the actor have separate UUIDs. The partnership evidence comes from fictional proceedings introduced in this extension. The other collections retain their original findings.

| Group | Activity | Partner | Evidence of cooperation |
|---|---|---|---|
| CG-01 · Copper Loom Circle | Proceeds concealment | TA-701 · Silver Mantis | An arbitration award identifies both claimants. |
| CG-02 · Fenmark Ring | Document fraud | TA-711 · Silver Mantis | A settlement and two interviews establish a joint venture. |
| CG-03 · Lacquer Finch | Commercial bribery | TA-706 · Onyx Mantis | Two witnesses describe a separate extortion case. |
| CG-04 · Basalt Choir | Identity fraud | TA-716 · Onyx Mantis | An appeals ruling confirms a joint collection contract. |
| CG-05 · Mirror Wharf | Media fraud | TA-709 · Copper Drift | A correspondence register links both parties to an endorsement dispute. |
| CG-06 · Saffron Bench | Rights fraud | TA-719 · Copper Drift | An adjudicator identifies both parties in a false rights claim. |

## Registry reviews

Follow a group’s `involved-in` link to an [illicit production case](../illicit-drugs/README.md#case-register). Compare the producer’s `operated-by` or `impersonates` link with the named [licence holder](../licit-drugs/README.md#active-licences). The original registry determines who operated the unauthorized unit. Its coordinates locate the case file.

| Review | Group and case | Producer and reported product | Role of the licence holder |
|---|---|---|---|
| GR-01 | CG-01 · IP01 | Hollow Reed Unit · opium | Linden Vale Cooperative operated the unit. |
| GR-02 | CG-02 · IP02 | Slate Ford Group · opium | Slate Ford copied the name of Fairbank Growers. |
| GR-03 | CG-03 · IP03 | Nightglass Unit · synthetic analgesic | Aster Bay Therapeutics operated the unit. |
| GR-04 | CG-04 · IP04 | Ember Row Group · synthetic sedative | Ember Row copied the name of Mesa Vale Pharma. |

The groups have different roles. Copper Loom Circle received proceeds. Fenmark Ring supplied false declarations. Lacquer Finch made improper payments. Basalt Choir assisted a false identity claim. Neither Mirror Wharf nor Saffron Bench has a recorded drug case.

## Intelligence reviews

Each review cites a [CTI report](../cti-reports/README.md), the [incident](../cyber-incidents/README.md) it documents and the corresponding [campaign](../campaigns/README.md). The [malware family](../malware-tools/README.md#cybercriminal-activity) is associated with that campaign. The incident record carries its own attribution confidence. A review of these sources leaves responsibility for the incident open at group level.

| Review | Partner | Campaign and family | Incident and confidence | Report |
|---|---|---|---|---|
| GI-01 | TA-701 | NC-02 · MF12 | INC-2025-0032 · medium | IR-021 |
| GI-02 | TA-711 | NC-12 · MF12 | INC-2025-0042 · low | IR-027 |
| GI-03 | TA-706 | NC-27 · MF13 | INC-2025-0073 · low | IR-045 |
| GI-04 | TA-716 | NC-37 · MF13 | INC-2025-0062 · low | IR-041 |
| GI-05 | TA-709 | NC-10 · MF14 | INC-2025-0002 · low | IR-001 |
| GI-06 | TA-719 | NC-20 · MF14 | INC-2025-0048 · medium | IR-032 |

GI-05 also cites [social account](../social-media/README.md) SR-09, which impersonates Ena Quill. GI-06 cites SR-11, which displays the name Equator Wire. Check the original account findings before drawing conclusions about the people or organizations named on the pages.

## Exercise · Split the Silver Mantis file

A draft alert merges both Silver Mantis profiles, lists Fairbank Growers as an illicit producer and assigns both campus incidents to Copper Loom Circle.

**Participant task.** Open [the groups and both drug registers](../../relationships/pivotick.html?extension=criminal-groups&extension=illicit-drugs&extension=licit-drugs&scope=inside). Trace IP01 and IP02 to the licence holders. Then compare GI-01 and GI-02 in the [explorer](../../relationships/explorer.html?extension=criminal-groups). Rewrite the alert with the correct identifiers and state what remains unproven.

**Facilitator check.** Retain two groups and two actor profiles. CG-01 worked with TA-701. CG-02 worked with TA-711. Linden Vale operated Hollow Reed, while Slate Ford used Fairbank’s name. The two campaign records share MF12. Neither the family match nor a partnership establishes that either group caused the campus incidents. Repeat the check with GR-03 and GR-04 for synthetic drugs.

The [financial reviews](../financial-institutions/README.md#review-a-laundering-referral) examine all six groups. Compare the bank findings with the registry cases. A finding of identity fraud can coexist with an exclusion from a money laundering inquiry.

The [cryptocurrency casebook](../cryptocurrencies/README.md) compares these partnerships with demand attribution and bank findings. In the Loom Studio case, check which wallet the bank actually reviewed.

Compare these partnerships with the [financial intelligence decisions](../law-enforcement/README.md#decisions-and-briefs). Only two groups appear in briefs sent to police.

Only the two released FIU briefs supply group references to the [judicial proceedings](../judicial-proceedings/README.md). The property orders leave the source of individual payments open.

## MISP Galaxy

Load the [Galaxy definition](galaxies/exercise-world-criminal-groups.json) and [cluster collection](clusters/exercise-world-criminal-groups.json) under `exercise-world-criminal-groups` alongside the eight collections linked above. The 16 records use `meta.group-record-id` for the printed identifier and `meta.entity-type` for the record type. Resolve relationships by destination UUID.

| Source | Relationship | Destination |
|---|---|---|
| Criminal group (CG) | `cooperates-with` | Confirmed actor partner |
| Criminal group (CG) | `involved-in`, `associated-with` | Registry case and unauthorized producer, respectively |
| Either review (GR or GI) | `documents` | Group under review |
| Registry review (GR) | `references` | Case, unauthorized product and licence holder |
| Intelligence review (GI) | `references` | Report, incident, campaign, family and any relevant account |

The [Nacre Almanac](../nuclear-arsenals/README.md#misp-galaxy) indexes CG-01 as an editorial example. See the [relationship guide](../../relationships/README.md#criminal-groups) for counts and interpretation.
