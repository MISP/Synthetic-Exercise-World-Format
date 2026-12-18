# Nacre social media, influencers and fake accounts

[Compare accounts](../../relationships/social.html) · [Explore relationships](../../relationships/explorer.html?extension=social-media)

Delta Dispatch has a registered channel on LumaLoop. A second account uses the same name on Inkrelay. A clearance notice from that account carries receipt H17. Is the channel genuine? Was it part of a campaign? Who ran it? Each question needs its own evidence.

The fictional 2025 register covers **four platforms, 12 influencers and 40 accounts**. The directory contains 12 official newsroom accounts and 12 creator accounts. Investigators compare another 16 profiles with those entries. Each review connects to a [media desk case](../media/README.md) and, through it, to a cyber incident and a CTI report.

## Platform directory

| Platform | Format | Directory | Under review |
|---|---|---:|---:|
| SP-01 · Tidefolio | Local forums | 6 | 6 |
| SP-02 · LumaLoop | Short video | 6 | 3 |
| SP-03 · Reedcast | Audio | 6 | 3 |
| SP-04 · Inkrelay | News feeds | 6 | 4 |

Choose **Registered accounts** to check a platform and operator. Each newsroom account identifies the company operating it and the outlet it represents. Each creator account points to an influencer. The influencer’s record names a commissioning company and a cultural topic covered for that company.

For example, Crossway Audio commissioned Fenn Ori to cover rail journeys. The feature mentions Dresquelli. The mention describes the subject of the work. It tells us nothing about the identity or beliefs of the contributor, the audience or the operator of another account.

The [social posts and narratives exercise](../social-posts/README.md) follows all 40 accounts across the four platforms. Trace a claim through a creator’s share and compare the path of a newsroom correction.

## Run a comparison

In **Account reviews**, select a case to compare the platform, display name and account IDs. Open the linked newsroom review to follow the evidence back to the original incident. A directory match gives investigators a point of comparison. The same person can operate two legitimate channels.

**As of** includes the selected day. Leave it blank for the whole year. **Show facilitator findings** reveals each decision when its supporting evidence becomes available. Search and CSV export respect both settings. The pre-exercise directory stays available throughout the year.

For a blind exercise, distribute the filtered CSV with findings hidden. The standalone page embeds the complete register. The source data, linked registers, graph and printable key can reveal later findings.

## Exercises

1. **Two clearances.** Search for `H17` on 9 February, 3 March, 7 March and 11 March 2025. Compare the Inkrelay and Tidefolio profiles. When can you connect the accounts to each other? Which one has an actor assignment?
2. **One codename.** Search for `R42` on 20 June and again on 24 June. Check the names and UUIDs on both records before counting the actors.
3. **A calendar coincidence.** Compare SR-14, SR-15 and SR-16 on 12 November. Which two listings share a placement order? What evidence would you need before assigning the third account?
4. **Second channels.** Compare the registered Cairn Radio account with SR-02. How does the channel inventory affect the account decision? Does the finding settle the editorial pressure case?

## Facilitator key

[![Comparison of 16 accounts with directory entries, newsroom reviews, disinformation campaigns and actor findings](../../relationships/social.svg)](../../relationships/social.svg)

- **H17.** SR-04 impersonates Delta Dispatch. SR-07 impersonates Fenn Ori. The platform decisions establish the two fakes by 3 March. Placement records connect both to MD-01, *Borrowed Seal*, on 7 March. Only SR-04 receives an attribution to TA-704 on 11 March.
- **R42.** SR-09 and SR-11 join MD-02, *Open Reel*, on 20 June. On 24 June separate decisions identify TA-709 and TA-719. Both use the name Copper Drift. Keep the two profile UUIDs distinct.
- **C08.** Only SR-14 and SR-16 join MD-03, *False Calendar*. Neither has an actor assignment. SR-15 stays unresolved because both the placement receipt and ownership decision are missing.
- **Cairn Radio.** The broadcaster confirms SR-02 as its weekend service. The attempt to delay a correction remains a separate newsroom finding.

Ten reviewed profiles are fake, three are verified secondary accounts and three remain unresolved. Six fakes belong to disinformation campaigns. Four have actor attributions, including SR-08, which has no campaign assignment. These findings apply to individual social accounts. The actor named in a linked cyber incident may be different.

## MISP Galaxy

Load the base world, [media](../media/README.md#misp-galaxy), [Communities of Nacre](../communities/README.md#misp-galaxy) and [threat actor profiles](../threat-actors/README.md#misp-galaxy) with their dependencies. Import the [Galaxy definition](galaxies/exercise-world-social-media.json) and [cluster collection](clusters/exercise-world-social-media.json) as `exercise-world-social-media`.

| Source | Relationship | Meaning |
|---|---|---|
| Account | `hosted-by` | Platform (SP) hosting the profile |
| Registered account | `operated-by`, `represents` | Creator accounts (SC) identify the influencer (SI). Newsroom accounts (SN) identify the operator and outlet. |
| Influencer | `business-relations`, `mentions` | Commissioning media company and community topic |
| Reviewed account (SR) | `related-to`, `references` | Directory comparison and newsroom review (MR) |
| Verified secondary account | `operated-by`, `represents` | Same operator as the original and the same outlet for a newsroom |
| Fake account | `impersonates` | Influencer or outlet whose identity was copied |
| Fake account | `part-of`, `attributed-to` | Independently supported campaign (MD) and actor (TA) assignments, when available |

Join by UUID. Use `social-id` for display. Review metadata records `first-seen`, `decision-date`, `authenticity` and `evidence`. Optional campaign and attribution dates each accompany separate evidence. Missing links mean the desk has made no assignment. The [Nacre Almanac](../nuclear-arsenals/README.md) indexes Tidefolio.
