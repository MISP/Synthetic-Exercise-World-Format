# Social posts and disinformation narratives

[Trace a post](../../relationships/posts.html) · [Explore relationships](../../relationships/explorer.html?extension=social-posts)

Three accounts on three platforms say Delta Port has reopened. How many independent sources do you have? Start with Ena Quill’s post on Tidefolio and work backwards. Then find out whether the correction reached the same accounts.

The collection follows 16 fictional narratives through 103 posts on four Nacre platforms in 2025. Each trail begins with the first observed claim. A narrative groups posts about the same claim, including posts that dispute it. The newsroom linked six narratives to three disinformation campaigns. The other ten let participants compare those findings with errors, editorial pressure, verified reports and open questions.

## Run the port exercise

For a MISP version with a starter event and a Review queue, see [NACRE-04 · Who cleared Delta Port?](../../misp-exercise/media-review.md)

1. Open **PN-04 · Port clearance** in the [timeline](../../relationships/posts.html). Leave **Show findings** off. Set **Through date** to 8 February 2025. Export the CSV and ask participants to list the evidence for reopening. Which post asks for verification?
2. Advance to 10 February. Who challenged the notice? Who shared both versions? Compare the paths taken by the claim and the correction. Identify a platform where the record still shows only the original wording.
3. Advance to 6 March. Compare the desk’s evidence with **PN-07 · Freight clearance**. Ask participants to date the earliest supported campaign finding and explain which accounts they can identify with confidence.

The cutoff includes the whole UTC day. Use **All dates** to restore the trail. The page, linked registers and Galaxy files contain the answers. For a blind round distribute only the filtered CSV with findings off. With findings on, the CSV includes each decision once its date has passed.

[![Port clearance across four platforms. Solid arrows follow shares and dashed arrows follow citations.](../../relationships/posts.svg)](../../relationships/posts.svg)

Read left to right in publication order. Columns are equally spaced even when several weeks pass. Select any post to see the account, text, direct sources and subsequent responses. The arrows show the path from source to response. The stored relationships point back to the source. Of 107 source links, 90 cross platforms and 17 stay on the same platform. They record observed publications. Audience size and private readership are unknown.

## Facilitator key

On 7 February, SR-04 used the name Delta Dispatch on Inkrelay. Fenn Ori shared that post on Reedcast. Kiri Vale asked for a bulletin number. The next day Ena Quill copied Fenn’s share. Following PS-04-4 to PS-04-2 to PS-04-1 yields a single source.

On 9 February the platform classified SR-04 as fake. Estuary Bulletin Co published the correction on LumaLoop through SN-10. PS-04-5 cites both the claim and Kiri’s question. Fenn shared the correction on 10 February. Tidefolio still showed only the copied claim in this sample. On 6 March PS-04-7 cited the Tidefolio copy and the correction together. Sharing either version alone cannot establish intent.

| Compare | Evidence to look for |
|---|---|
| PN-04 and PN-07 | The newsroom tied both H17 notices to MD-01, *Borrowed Seal*, on 6 March. The account register dates its own campaign links to 7 March. |
| PN-09 and PN-11 | Two separate claims about permission connect to MD-02, *Open Reel*, on 19 June. Check the original account UUIDs before combining evidence. |
| PN-14, PN-15 and PN-16 | Only PN-14 and PN-16 join MD-03, *False Calendar*, on 11 November. A similar date dispute leaves PN-15 unresolved. |
| PN-12 and PN-10 | A fake profile repeated verified information. A verified account circulated an error. Decide separately who posted and whether the claim holds up. |

## MISP Galaxy

Load the base world, [media](../media/README.md#misp-galaxy) and [social media](../social-media/README.md#misp-galaxy) with their dependencies. Import the [Galaxy definition](galaxies/exercise-world-social-posts.json) and [cluster collection](clusters/exercise-world-social-posts.json) as `exercise-world-social-posts`.

Join by UUID. Use `record-id` for display. A `social-narrative` (PN) describes the opening claim. Each `social-post` (PS) stores the text in `description`, UTC time in `published-at` and form in `post-type`. There are 16 claims, 48 shares, 17 questions, 14 context posts and eight corrections.

| Source | Relationship | Destination |
|---|---|---|
| Narrative | `references`, optional `part-of` | Newsroom review (MR) and its confirmed campaign (MD), if any |
| Post | `mentions`, `published-by`, `hosted-by` | Narrative, publishing account and platform (SP) |
| Share | `shares` | One earlier post copied verbatim, including a possible correction |
| Question, correction or context | `references` | One or more earlier posts in the same trail |
| Registered account’s post | `authored-by` or `shared-by` | Influencer (SI) or media company (MC) operating the creator (SC) or newsroom (SN) account |

The opening posts identify the reviewed accounts (SR) by display name. Follow the account’s identity decision separately. An impersonated outlet or creator receives no byline from a copied name. A narrative’s campaign link applies to the narrative alone. The [Nacre Almanac](../nuclear-arsenals/README.md) indexes PN-01.
