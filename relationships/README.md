# Nacre extension relationships

[Browse Nacre in Pivotick](pivotick.html) · [Open the interactive explorer](explorer.html) · [View the full graph](overview.svg) · [Browse the inventory](#inventory)

Choose an extension to see its relationships in both directions. Select a total or a bar to list the matching records, then search by name, UUID or relationship type. **Reset** clears the filters for that extension. Choose **All extensions** to return to the full graph.

## Explore Nacre with Pivotick

[Open the whole world](pivotick.html) or [start with social posts](pivotick.html?extension=social-posts). The opening view groups 1,644 records by collection. It includes all 44 extensions, Veyra, the 60 [base records](world.json) and 35 referenced ATT&CK techniques. The 10,738 directed relationships include the 80 base-world links that the extension explorer leaves out. The [base collection](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) comes from MISP Galaxy revision `779b780`.

1. Choose one or more collections. **Include neighbours** keeps every selected record and its direct links in both directions. **Within selection** keeps links between the chosen records. **Incoming only** and **Outgoing only** show links crossing the selection boundary. Bookmark the URL to reuse this scope.
2. The selected collections group records by type and the surrounding collections group by name. Select a group for the member list. Double-click to open it. Use **Simplify** to try shared neighbours, chains, degree, core or community grouping. Use **Filter Graph** to isolate a relationship type. The table, legend, search and sidebar work on the same records.
3. Try [social posts and social media together](pivotick.html?extension=social-posts&extension=social-media&scope=inside). Search for PS-04-5. Select the post, press **P** and follow outgoing links. Review the additional relationships before adding the publishing company. Use undo to return to the previous graph.
4. Turn on **Atlas links** for the 14 additional geographic features and explicit references from atlas properties and `geographic-feature-id`. These links keep the field names on a separate layer. Matching UUIDs share a node. No relationship is inferred from a similar name.
5. Use **Download graph** for a fitted drawing or the current viewport in SVG, PNG or JPEG. JSON keeps Pivotick records, collection identifiers, coordinates and visible notes. GraphML preserves UUIDs and directed relationships for graph tools. Both data formats respect filters and include the members of folded groups. Images show the grouping as drawn.

Changing scope or reloading starts a fresh local session. Edits and pivot results stay in the browser. Download your work before leaving. The graph includes exercise answers.

For a local copy, serve the repository root with `python3 -m http.server --bind 127.0.0.1` and open `/relationships/pivotick.html`. The browser loads the published JSON files listed in `pivotick-index.json` and the atlas from the same site. Regenerate the index with the other relationship outputs. The browser uses [Pivotick 3.1.0](https://github.com/Pivotick/Pivotick) under its [MIT licence](vendor/pivotick/LICENSE.txt).

## Threat actors

[Compare the 20 actor profiles](compare.html) or open the [threat actor guide](../extensions/threat-actors/README.md). In the [actor chart](explorer.html?extension=threat-actors), select **ATT&CK** to see 140 fictional `uses` links to 35 upstream patterns. Select **To base world** for the 20 original actor identities. Search for a full TA number to distinguish actors with the same codename.

[Explore targets](compare.html?view=targets) to combine target and technique clues. The [actor chart](explorer.html?extension=threat-actors) has 200 outgoing `targets` links to 156 records across 30 extensions. In the full graph, select a line from **Threat actors** to inspect the assignments in that extension. The original base companies stay outside these totals.

[![Target counts and shared or unique records by extension and actor](actor-targets.svg)](actor-targets.svg)

The [overlap matrix](actor-overlap.svg) counts exact IDs held in common by each pair. The comparison tool also checks any set of clues against the full roster. The Nacre Almanac indexes one profile. Its editorial link carries no attribution.

## Campaigns

[Open the campaign timeline](campaigns.html) or [read the exercise guide](../extensions/campaigns/README.md). The [campaign chart](explorer.html?extension=campaigns) shows 40 `attributed-to` links to the actor profiles and 200 `targets` links to 30 extensions. Select **ATT&CK** to see 160 `uses` links to the upstream pattern collection.

Filter the timeline by [government](campaigns.html?extension=government) or [finance](campaigns.html?extension=financial-institutions) to find 20 campaigns in each sector. Each campaign names five targets, including one [DNS record](campaigns.html?extension=dns). The timeline counts primary incidents for each target within that campaign and labels the two without primary impacts or DNS observations **Reported only**.

Profile and campaign links have different sources. The profile register summarizes the actor’s assignments across the year. Each campaign records a subset during one reporting window. A target named by both the actor and a campaign contributes two links to the graph and one target UUID to the comparison.

## Malware families and tools

[Open the software matrix](campaigns.html?view=software) or [read the exercise guide](../extensions/malware-tools/README.md). Each numbered cell identifies a campaign by actor and software. Select a row to find the matching reports and compare the ATT&CK IDs they share with that software.

[View the printable matrix](software.svg) · [Inspect all 602 links involving the catalogue](explorer.html?extension=malware-tools)

The 23 software records have 80 `used-by` links to campaigns, 65 to distinct actor profiles per item and 38 `uses` links to ATT&CK patterns. The two vendor records and their four families have 16 internal relationships covering creation and use in both directions. Incident reports add 160 incoming software associations. The six criminal group reviews and the Almanac index add seven more links.

Each software record points back to the incidents that name it. The 160 `references` links yield 74 `examines` links to distinct DNS subjects per item. The two `mentions` links to the [Shoal advisory](vulnerabilities.html?gcve=GCVE-65534-2025-00013) come from the families named in its cited incidents. Select [Resolver supply chain](campaigns.html?view=software&evidence=supply) to compare the inventories. The evidence CSV keeps each incident and software pairing separate.

## Cyber incidents

[Open the incident timeline](incidents.html) · [View the printable chart](incidents.svg) · [Read the exercise guide](../extensions/cyber-incidents/README.md)

The [incident chart](explorer.html?extension=cyber-incidents) shows 760 outgoing links. Each of the 120 cases belongs to a campaign, names an actor profile and has two `affects` links. The 240 impact links reach 147 records across 28 extensions. The 120 `examines` links identify [DNS evidence](incidents.html?extension=dns). The other 160 associations identify reported software.

In the register, choose **Campaign target** for the original 57 records or **Secondary impact** for the 92 records where a separate consequence was reported. Two records appear in both roles across different incidents. Each case retains one primary target for response assignments, attribution context and advisory citations.

Incoming links include 160 CTI report citations, 172 assessment citations, 240 team assignments, 32 community references, 24 advisory citations, 16 media reviews, three financial notices and one Almanac index entry.

Use the timeline to compare occurrence and reporting dates. A late report can refer to an incident that occurred within the campaign window. Severity reflects recovery time and confidence qualifies attribution.

## Software and hardware vulnerabilities

[Open the vulnerability register](vulnerabilities.html) · [View the printable chart](vulnerabilities.svg) · [Read the exercise guide](../extensions/vulnerabilities/README.md)

The [vulnerability chart](explorer.html?extension=vulnerabilities) shows 13 synthetic GNA 65534 advisories. Follow 26 `references` links to the incident register. The 26 `mentions` links span all 20 actor profiles and the 26 `associated-with` links identify 24 campaigns. The cases supply context for each review. A shared citation establishes neither exploitation nor common authorship.

The 25 `examines` links identify the DNS subjects of the cited incidents. Each subject appears once per advisory, even if both incidents cite it. The [Shoal Recursor review](vulnerabilities.html?gcve=GCVE-65534-2025-00013) also uses `observed-at` for the one resolver whose inventory confirms the affected version.

Select `affects` to see the six hardware product records. Each advisory specifies the affected revision. The Almanac indexes the Reedcut Archive advisory.

## CTI providers and intelligence reports

[Compare publications](reports.html) · [View the printable matrix](reports.svg) · [Read the exercise guide](../extensions/cti-reports/README.md)

The [CTI chart](explorer.html?extension=cti-reports) has 160 internal publication links between eight providers and 80 reports. The reports have 160 `documents` links to incident records, 80 campaign mentions and 80 actor mentions. Assessments reference reports and providers through 448 incoming links. Sector teams and communities add 243 references and uses of the source material. Media reviews cite reports through 16 more links. The Almanac indexes one publisher.

The reports link to 218 records in 30 additional extensions. Follow 277 `covers` links for direct and secondary impacts in cited incidents. Follow 80 `references` links for the other campaign targets in the 40 reviews. The matrix lists [35 reports involving government](reports.html?extension=government) and [33 involving financial institutions](reports.html?extension=financial-institutions). The 80 `examines` links follow [DNS observations](reports.html?extension=dns) from the cited cases. Use **Coverage** to separate the four roles.

The `mentions` links describe what the publisher claims. Some are deliberately incorrect. To check a report, follow `documents` and compare the incident’s `part-of` and `attributed-to` links with the two mentions. Compare recovery time with the sum for the cited cases. **Check claims** displays that comparison without changing the source records.

## Attribution assessments

[Replay the assessment history](attribution.html) · [Compare the 12 contested cases](attribution.svg) · [Read the exercise guide](../extensions/attribution-assessments/README.md)

The [attribution chart](explorer.html?extension=attribution-assessments) links 172 assessments to 120 incidents. Follow `based-on` to the reports and `references` to their providers. Each revision preserves all named candidates through `mentions`. These links include rejected alternatives. Read the assessed identifiers in the cluster metadata for the desk’s decision.

The desk uses 344 `covers` links to identify the primary and secondary impacts in each revision’s incident. Each of the 172 `examines` links follows the [DNS observation](attribution.html?extension=dns) in the documented case. Its interpretation is specific to the assessment date. A further 272 `related-to` links identify campaign-only records once a review enters the evidence. Filter [government](attribution.html?extension=government) or [financial institutions](attribution.html?extension=financial-institutions) by coverage role to see when each record first appears and which source supports it.

CERTs use all 172 assessments. Communities share summaries of 32. Four GovCERT refusals and two ministry refusals keep six other eligible findings with the assigned pair. The 52 internal `supersedes` links point from newer to older revisions of the same case. A cutoff in the history view limits the evidence and CSV export to assessments available by that date.

## Response teams and information sharing

[Explore the sharing matrix](sharing.html) · [View the printable chart](sharing.svg) · [Read the exercise guide](../extensions/response-teams/README.md)

The [response team chart](explorer.html?extension=response-teams) covers 11 CERTs, six sector CSIRTs and six sharing communities. Select **Internal** for team coordination, governance and membership. The 240 `assigned` links give each incident one coordination desk and one sector team. The 32 `shares` links identify member bulletins. Six `withholds` links record explicit refusals. A `references` link records a citation only.

The 374 `covers` links connect the teams and communities to 147 records in 28 extensions. Teams cover both impacts for each assigned case. Communities cover only records from approved summaries. Twelve `liaises-with` links identify preparedness contacts in government and finance. Two `consults` links identify ministries that declined to authorize a bulletin.

The [DNS filter](sharing.html?extension=dns) traces 136 `examines` links to 34 infrastructure records. The assigned desks examine each case, while communities examine only subjects from approved bulletins. Each community also `uses` one separate tabletop, including Civic Exchange with no bulletins.

Compare [GovCERT refusals](sharing.html?audience=GovCERT) with [ministry decisions](sharing.html?audience=Ministry). The facilitator CSV includes withheld cases. The member CSV limits the export to approved summaries for one selected community.

The matrix shows which teams handled each case and how many findings reached members. The 37 pairs account for 74 reciprocal coordination links. Use the cutoff to replay changes in the available evidence and the bulletin decision.

## Media companies and interference

[Open the media desk](media.html) · [View the answer key](media.svg) · [Read the newsroom exercises](../extensions/media/README.md)

In the [media chart](explorer.html?extension=media), follow a review’s `affects` link to an outlet and its `documents` link to the original incident. Compare the newsroom observation with the report cited through `references`. Six reviews belong to three disinformation campaigns. These campaigns have their own MD identifiers. The NC campaign referenced by the original incident concerns the underlying disruption.

For example, search for H17 at the media desk. Two outlets received purported clearance notices. The desks use the same intelligence report, so the two citations provide only one source. The payment record and the desks’ own logs supply the additional evidence.

## Social media

[Compare accounts](social.html) · [View the printable key](social.svg) · [Read the exercises](../extensions/social-media/README.md)

The [social media chart](explorer.html?extension=social-media) shows four platforms, 12 influencers and 40 accounts. Follow `hosted-by` to a platform and `related-to` to the registered account used for comparison. Look up the registered operator before drawing conclusions about the second profile.

Six accounts link to the media desk’s three campaigns through `part-of`. Four accounts have independent `attributed-to` links to actor profiles. Select SR-08 for an actor assignment without a campaign, or SR-07 for a campaign without an actor. A contributor’s `mentions` links describe the subjects of commissioned work.

## Social posts and narratives

[Follow a post trail](posts.html) · [View the port example](posts.svg) · [Read the exercises](../extensions/social-posts/README.md)

Trace 103 posts in 16 narratives. Solid arrows follow verbatim shares and dashed arrows follow citations. Select a post to read the text and follow its sources. Filter by UTC date and export the visible evidence before revealing the account and newsroom decisions. Link to a narrative with `?narrative=PN-04` or a post with `?post=PS-04-5`.

## Microelectronics

[Explore the 363 links involving microelectronics](explorer.html?extension=microelectronics) or [read the manufacturing guide](../extensions/microelectronics/README.md). The 51 records describe six companies, 20 facilities and 25 products. They have 203 internal links, 31 references to base countries and companies, and 58 outgoing links to seven extensions. Five profiles and five campaigns name microelectronics targets. Coast Moulding supplies chip trays to Inlet Package Works. The Nacre Almanac indexes one workstation.

[![Microelectronics sends 20 references to electricity, 16 to transport, seven each to telecom and water supply, six to rare materials and one each to civil services and data centers](microelectronics.svg)](microelectronics.svg)

**Trace a graphics card.** Select **Internal**, choose `contains` and search for `Prism G2 graphics card`. The Lantern W4 workstation contains the card. The card in turn contains a GPU, graphics memory and a bare board. The Beacon S4 server has no discrete card in its configuration.

**Check deliveries.** Select **Outgoing** and choose `supplies`. Lantern Systems supplies Corridor Technical School. Beacon Systems supplies Corridor Exchange Hall. Select the **Transport** bar to see a different kind of link. Ten references identify staging terminals and six identify freight routes.

**Read the incoming links.** Select **Incoming**. Ten `targets` links describe fictional exercise assignments. The `covers` links include eight from CTI reports, 13 from dated assessments and 12 from response teams and communities. Eight `affects` links come from incidents and six from hardware advisories. Six media companies buy equipment through `business-relations`. Coast Moulding’s `supplies` link describes a packaging delivery. Gatepass Capacitor Works and its capacitors add three `supplies` and three `used-by` links. The Almanac’s `has-index-entry` link lists the Lantern W4 workstation in the general index. It records an editorial reference only.

## Rare materials

[Explore the 442 links involving rare materials](explorer.html?extension=rare-materials) or [open the facility register](../extensions/rare-materials/README.md#facility-register). The seven chains have 140 internal links, 28 country references and 137 links in each direction across 15 extensions.

Select **Outgoing**, filter by `supplies` and search for **Delta Cloud Campus**. Two plants deliver components there. Switch to `used-by` to see the battery packs and fibre cable behind the same two agreements. Select **Incoming** and filter by `supplied-by` or `uses` to follow the same purchases from the campus. These four views still describe two agreements.

Clear the search and select **Incoming**. Filter by `carries-freight-for` to find the seven bookings, or by `stages-supplies-for` for the 21 terminal links. The other 55 service links come from power areas, water districts and telecom operators.

## Chemical industry

[Explore the 124 links involving the chemical industry](explorer.html?extension=chemical-industry) or [open the delivery register](../extensions/chemical-industry/README.md#deliveries-and-handoffs). Select **Incoming** and filter by `sends-via` to find the two deliveries from Delta Refinery. CX01 is a pipeline to Delta Polymer Works. CX02 is the coastal tanker service to Sound Lubricants.

Select **Reset**, then **Transport** under **Outgoing to**. Ten `uses-site` links identify terminal handoffs. Four `uses-transport-route` links identify shared corridors, including two separate bookings on the Coast Highway. The remaining `supplies` link records the lubricant that Sound Harbor uses locally.

## Drug production

The [licit](../extensions/licit-drugs/README.md) and [illicit](../extensions/illicit-drugs/README.md) registers share 22 directed links. In the [illicit production chart](explorer.html?extension=illicit-drugs), select **Licit drugs** under **Outgoing to**. The 16 links include eight case references, four product comparisons, two findings of control (`operated-by`) and two instances of identity misuse (`impersonates`).

The [licensed production chart](explorer.html?extension=licit-drugs) has six links back. Four `similar` links compare product classes. Only the two confirmed operators have an `operator-of` link. Compare the synthetic drug cases IP03 and IP04 before attributing an unauthorized product to a licence holder.

## Criminal groups

[Compare the six groups](criminal-groups.svg) · [Open the group chart](explorer.html?extension=criminal-groups) · [Read the case files](../extensions/criminal-groups/README.md)

Six groups have six distinct actor partners despite sharing only three actor names. The four registry reviews and six intelligence reviews each document one group. Of the 52 outgoing links, 14 connect groups directly to actor profiles, cases and unauthorized producers. The other 38 cite evidence. Check the original finding before treating a named party as an operator or assigning responsibility for an incident.

## Financial institutions

[Open the finance desk](finance.html) · [View the printable chart](finance.svg) · [Explore the links](explorer.html?extension=financial-institutions) · [Read the exercise guide](../extensions/financial-institutions/README.md)

Follow a bank to its regulator, national CERT and payment processor. All three processors use the same settlement operator. Finance CSIRT reviews three provider incidents and the Financial ISAC shares two service notices. The six laundering reviews go separately from banks to regulators. Check whether each review identifies a group, records a suspicion or mentions a group that was excluded.

## Intelligence organisations

[Compare the services](intelligence.html) · [View the printable matrices](intelligence.svg) · [Explore the links](explorer.html?extension=intelligence-organisations) · [Run the exercise](../extensions/intelligence-organisations/README.md)

Compare the civilian and military rules for 24 country pairs. Follow a service to its national CERT, sector CSIRTs and sharing communities. The eight release decisions show how the product and the bilateral review determine whether a direct exchange is eligible. Try ID-08 to see two members of one ISAC with no bilateral agreement.

## Government and public administration

[Compare the agreements](government.html) · [Print the matrices](government.svg) · [Explore relationships](explorer.html?extension=government) · [Run the exercise](../extensions/government/README.md)

Each of the 45 country pairs has a decision for portal outage notices and another for residence certificate checks. Follow a municipality to its ministry, registry and public service portal. Only active agreements link the two portals or registries directly. Open [Neruva and Brinax](government.html?review=GA-08-09) to see a pair that shares outage notices but has no agreement for certificate checks.

## DNS root servers and infrastructure

[Inspect root instances and run a tabletop](dns.html) · [Open the DNS guide](../extensions/dns/README.md) · [Explore DNS relationships](explorer.html?extension=dns)

Follow a root identity to its two sites, then follow each site to its carrier, circuit, power feed and distribution area. The 104 records include ten domestic registries and ten exercises. Together they add 122 links to six other extensions. Try [the Delta outage](dns.html?case=DX-08#exercise) to see how two carriers can share a physical dependency.

[![Nacre root identities and their host facilities](dns.svg)](dns.svg)

## All extensions

[![Directed relationships between Nacre extensions, with outgoing and incoming totals and counts for each pair](overview.svg)](overview.svg)

Read left to right. **Out** totals the references sent by each source. **Pair** counts the links along one line. **In** totals the references received by each destination. Line width increases with the count and color groups lines arriving at the same destination.

The graph counts one link per source UUID, relationship type and destination UUID in `values[].related[]`. Shared countries, matching names, map features and indirect paths add no edges.

## Relationship review

The 44 extension galaxy and cluster pairs contain **1,542 records and 10,644 directed relationships**. Of these, 2,736 stay within their own extension, 630 point to the base world, 338 point to MITRE ATT&CK and 6,940 cross between extensions. Those 6,940 links cover 366 ordered extension pairs, 6,926 distinct ordered record pairs and 67 relationship types.

**Publication links.** The [Nacre Almanac](../extensions/nuclear-arsenals/README.md) accounts for 50 cross-extension links. Ten declarations reference their country flags through `illustrated-by`. The edition’s 40 `has-index-entry` references identify other subjects in the publication. Of the remaining 6,890 links, 1,784 originate in [attribution assessments](../extensions/attribution-assessments/README.md), 1,255 in [response teams](../extensions/response-teams/README.md), 760 in [cyber incidents](../extensions/cyber-incidents/README.md) and 757 in [CTI reports](../extensions/cti-reports/README.md). [Social posts](../extensions/social-posts/README.md) add 315 links. Other sources include [malware families and tools](../extensions/malware-tools/README.md) with 381 links, [campaigns](../extensions/campaigns/README.md) with 240, [threat actors](../extensions/threat-actors/README.md) with 200 and [vulnerabilities](../extensions/vulnerabilities/README.md) with 110. [Social media](../extensions/social-media/README.md) contributes 83 and [media](../extensions/media/README.md) contributes 68. The [microelectronics](../extensions/microelectronics/README.md) extension has 58 outgoing links and [agriculture and food production](../extensions/agriculture/README.md) has 32.

**One pattern needs a decision.** In [Space Force](../extensions/space-force/clusters/exercise-world-space-force.json#L57-L64), Asterin Orbital Service has outgoing `coordinates-with` links to Caelum Space Coordination Wing and Velkar Orbital Liaison Office. Neither has a return link. The other 51 within-collection pairs using this role are recorded in both directions. An outgoing-only lookup from Caelum or Velkar will miss Asterin. If the desks are peers, add both return links and bump the galaxy and cluster versions together. If Asterin is the designated reporting lead, document the direction in the [guide](../extensions/space-force/README.md#misp-galaxy). The graph preserves the two original links.

**The distinction between records and names matters.** The electricity and telecom collections each have a different “Delta Trunk”. The telecom operator “BlueBridge Networks” points to a separate base company of the same name through `models-role-of`. Merging by text would produce false links or a self-link. Conversely, Basin Compute Campus has three valid links to BasinLink for ownership, operation and local handoff. Deduplicating on the two UUIDs alone would lose two roles.

**A reference does not guarantee available service.** Telecom receives 241 references, including 42 from data centers. For example, Tideport Colocation circuit C12 points to the unlit F08 reserve. Check service state and access policy before interpreting a path as usable. The [data center guide](../extensions/datacenters/README.md#telecom-and-fiber-access) describes the distinction.

**Coverage.** All 44 extensions form one connected group when ignoring direction. Communities and Country flags receive links from the almanac extension and still point only to the base world. Twelve media outlets and 12 influencers also mention community examples. The root [Veyra collection](../clusters/exercise-world-veyra.json) adds seven records, 11 internal links and three surface country links. It sits outside `extensions/` and is counted separately. The explorer therefore contains 10,658 links originating in this repository. It omits relationships originating in either upstream collection.

### Inventory

Select a name to open its chart in the explorer. “Out” and “In” count only direct links between distinct extensions. Each appears once in each total. “Base” includes 586 country references, 24 company references and 20 actor references. The 338 external ATT&CK links are counted separately from these columns.

| Extension | Records | Internal | Base | Out | In |
|---|---:|---:|---:|---:|---:|
| [Agriculture](explorer.html?extension=agriculture) | 12 | 16 | 15 | 32 | 44 |
| [Air force](explorer.html?extension=air-force) | 5 | 2 | 5 | 11 | 47 |
| [Army](explorer.html?extension=army) | 5 | 2 | 5 | 7 | 66 |
| [Arms manufacturers](explorer.html?extension=arms-manufacturers) | 12 | 18 | 12 | 5 | 74 |
| [Attribution assessments](explorer.html?extension=attribution-assessments) | 172 | 52 | 0 | 1784 | 214 |
| [Aviation](explorer.html?extension=aviation) | 37 | 147 | 10 | 4 | 90 |
| [Campaigns](explorer.html?extension=campaigns) | 40 | 0 | 0 | 240 | 501 |
| [Chemical industry](explorer.html?extension=chemical-industry) | 20 | 52 | 6 | 38 | 28 |
| [Civil and humanitarian](explorer.html?extension=civil-humanitarian) | 13 | 2 | 12 | 43 | 80 |
| [Coast guard](explorer.html?extension=coast-guard) | 4 | 2 | 4 | 8 | 12 |
| [Communities](explorer.html?extension=communities) | 11 | 0 | 50 | 0 | 25 |
| [Country flags](explorer.html?extension=country-flags) | 10 | 0 | 10 | 0 | 10 |
| [Criminal groups](explorer.html?extension=criminal-groups) | 16 | 10 | 0 | 52 | 11 |
| [CTI providers and intelligence reports](explorer.html?extension=cti-reports) | 88 | 160 | 0 | 757 | 714 |
| [Cyber incidents](explorer.html?extension=cyber-incidents) | 120 | 0 | 0 | 760 | 816 |
| [Data centers](explorer.html?extension=datacenters) | 34 | 51 | 19 | 56 | 175 |
| [DNS](explorer.html?extension=dns) | 104 | 243 | 10 | 122 | 694 |
| [Electricity](explorer.html?extension=electricity) | 40 | 80 | 10 | 25 | 125 |
| [Financial institutions](explorer.html?extension=financial-institutions) | 36 | 101 | 27 | 45 | 235 |
| [Government](explorer.html?extension=government) | 85 | 244 | 130 | 20 | 242 |
| [Illicit drugs](explorer.html?extension=illicit-drugs) | 12 | 20 | 4 | 16 | 23 |
| [Intelligence organisations](explorer.html?extension=intelligence-organisations) | 52 | 188 | 68 | 90 | 134 |
| [Licit drugs](explorer.html?extension=licit-drugs) | 12 | 16 | 6 | 12 | 38 |
| [Malware families and tools](explorer.html?extension=malware-tools) | 25 | 16 | 0 | 381 | 167 |
| [Marines](explorer.html?extension=marines) | 3 | 0 | 3 | 9 | 29 |
| [Media](explorer.html?extension=media) | 43 | 40 | 15 | 68 | 278 |
| [Microelectronics](explorer.html?extension=microelectronics) | 51 | 203 | 31 | 58 | 71 |
| [Military aviation](explorer.html?extension=military-aviation) | 19 | 48 | 10 | 12 | 34 |
| [Navy](explorer.html?extension=navy) | 4 | 2 | 4 | 4 | 47 |
| [Nuclear arsenals](explorer.html?extension=nuclear-arsenals) | 11 | 10 | 10 | 50 | 0 |
| [Oil refining](explorer.html?extension=oil-refining) | 34 | 68 | 23 | 13 | 31 |
| [Rare materials](explorer.html?extension=rare-materials) | 49 | 140 | 28 | 137 | 137 |
| [Response teams](explorer.html?extension=response-teams) | 23 | 129 | 10 | 1255 | 200 |
| [Satellite communications](explorer.html?extension=satellite-communications) | 31 | 121 | 7 | 13 | 30 |
| [Satellite navigation](explorer.html?extension=satellite-navigation) | 19 | 120 | 10 | 12 | 40 |
| [Seismic](explorer.html?extension=seismic) | 14 | 15 | 14 | 6 | 34 |
| [Social media](explorer.html?extension=social-media) | 56 | 74 | 0 | 83 | 314 |
| [Social posts](explorer.html?extension=social-posts) | 119 | 210 | 0 | 315 | 1 |
| [Space force](explorer.html?extension=space-force) | 3 | 2 | 3 | 7 | 46 |
| [Telecom](explorer.html?extension=telecom) | 20 | 40 | 11 | 25 | 241 |
| [Threat actors](explorer.html?extension=threat-actors) | 20 | 0 | 20 | 200 | 530 |
| [Transport](explorer.html?extension=transport) | 24 | 56 | 10 | 32 | 237 |
| [Vulnerabilities](explorer.html?extension=vulnerabilities) | 13 | 0 | 0 | 110 | 3 |
| [Water supply](explorer.html?extension=water-supply) | 21 | 36 | 18 | 23 | 72 |
| **Total** | **1542** | **2736** | **630** | **6940** | **6940** |

### Checks performed

- All 44 extension pairs and Veyra passed the pinned MISP galaxy and cluster schemas. Each local pair agrees on type, name, description and version. Galaxy, collection and record UUIDs are distinct. All local relationship destinations resolve to records. No self-links or repeated source/type/destination triples were found.
- Each of the 366 cross-extension pairs has a link to the destination guide in the source README. The reviewed inverse roles, including chemical industry, rare materials and microelectronics product inputs and outputs, route endpoints, satellite visibility, facility feeds and seismic observations, match in both directions. The audit checks both directions of all 137 rare materials relationships with other extensions. The graph counts only explicit references.
- All 13 data center circuits with backbone routes match the linked carrier endpoints and service states. C13 uses local fiber. The 10 power feeds resolve to distribution areas in the corresponding facility countries. The humanitarian supply arrangement uses a route connecting its two staging terminals. The [geography validator](../geography/validate.py) passed with the pinned base cluster.

## Regenerate and verify

Run from the repository root with Python 3.9 or later. The generator uses only the standard library and runs offline.

```sh
python3 relationships/generate.py
python3 relationships/generate.py --check
python3 -B -m unittest relationships.test_generate
```

The first command writes the full graph in `overview.svg`, the featured charts in `microelectronics.svg` and `criminal-groups.svg`, the standalone explorer in `explorer.html` and the referenced UUID/name subset in `base.json`. It also builds `actor-overlap.svg`, `actor-targets.svg`, `compare.html` and the referenced ATT&CK subset in `attack.json`. The target matrix and comparison group direct `targets` links by destination UUID. The campaign outputs are `campaigns.svg` and `campaigns.html`. The generator checks dates, attribution, actor coverage and the target and technique subsets before rendering. It also builds `software.svg` and checks software coverage, actor and campaign agreement, vendor relationships, ATT&CK overlap, exact incident citations, DNS subjects and resolver advisory references. Edit `campaigns-template.html` for timeline and matrix controls. The generator verifies incident dates, assessments, campaign coverage, primary and secondary impact UUIDs, distinct extensions, consequence text and software before writing `incidents.svg` and `incidents.html`. Edit `incidents-template.html` for the register controls. The generator validates GCVE IDs, versions, publication dates, hardware UUIDs, resolver deployment evidence and the exact actor, campaign and DNS sets for each advisory before building `vulnerabilities.svg` and `vulnerabilities.html`. Edit `vulnerabilities-template.html` for the register controls. The CTI outputs are `reports.html` and `reports.svg`. Edit `reports-template.html` for the report controls. The validator rejects discrepancies outside marketing briefs and requires the precise claim and register values in [the facilitator key](report-discrepancies.json). The attribution outputs are `attribution.html` and `attribution.svg`. The generator checks revision order, publication dates, linked evidence, disputed fields and desk decisions. Edit `attribution-template.html` for the interactive history. The response team outputs are `sharing.html` and `sharing.svg`. The generator checks country and sector assignments, team membership, evidence and bulletin eligibility. Edit `sharing-template.html` for the register controls. The finance outputs are `finance.html` and `finance.svg`. The generator checks oversight, processor dependencies, bulletin eligibility and restricted reviews. Edit `finance-template.html` for the finance controls. The government outputs are `government.html` and `government.svg`. The generator checks domestic service dependencies, coverage of every country pair and reciprocal links for each active agreement. Edit `government-template.html` for the register controls. The intelligence outputs are `intelligence.html` and `intelligence.svg`. The generator checks service contacts, memberships, bilateral scopes and release decisions. Edit `intelligence-template.html` for the interactive matrix. The media outputs are `media.html` and `media.svg`. The generator checks the company and outlet roles, case chronology, source citations and campaign targets. Edit `media-template.html` for the desk controls. The generator validates social account identities, company and outlet relationships, campaign references and evidence dates before rendering `social.html` and `social.svg`. Edit `social-template.html` for the comparison controls. The generator validates post chronology, source text, account operators, platforms and campaign assignments before rendering `posts.svg` and `posts.html`. Edit `posts-template.html` for the timeline controls. Edit `compare-template.html` for changes to the comparison tool. The explorer embeds a chart for each extension. To link directly to one, append `?extension=` and its directory name. Edit `template.html` for explorer changes. Use `--output-dir DIR` to write the files elsewhere. The review and inventory above are a snapshot. Revisit them when the data changes.

The generator discovers both halves of each local pair, indexes records by UUID, and checks destinations after loading all collections. Missing pairs, inconsistent metadata, duplicate or invalid UUIDs, malformed links, unresolved targets, self-links, duplicate triples and missing inverses for the reviewed roles fail the run. The audit checks `INVERSES` within collections, `PRODUCT_INVERSES` within the three industrial catalogues and `MATERIAL_INVERSES` between rare materials and other extensions. One-way internal `coordinates-with` links produce review notes. `--check` also fails on stale generated files without writing. Schema validation, guide comparisons, the geography validator and the scenario-specific checks above were separate review steps.

To verify actor coverage, metadata and technique UUIDs against both full catalogues, supply the pinned upstream clusters. To reference a new upstream record, run the first command below without `--check` to refresh the subset. Keep the revision and attribution here current.

```sh
python3 relationships/generate.py --base-cluster /path/to/misp-galaxy/clusters/exercise-world.json \
  --attack-cluster /path/to/misp-galaxy/clusters/mitre-attack-pattern.json --check
python3 relationships/generate.py --json /tmp/nacre-relationships.json
```

The optional JSON export contains `groups` keyed by collection type, `nodes` keyed by record UUID, and directed `edges` as `[source UUID, type, destination UUID]`. It includes all local records and only referenced upstream records. The [ATT&CK subset](attack.json) contains the UUID, name and external ID of each referenced [MITRE ATT&CK pattern from MISP Galaxy](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/mitre-attack-pattern.json).

[Base cluster and schemas at MISP Galaxy revision 779b780](https://github.com/MISP/misp-galaxy/tree/779b780a13f67288d9b1a031b064fb140cdacaae) · [Synthetic Exercise World, CC BY 4.0](../LICENSE). The base subset extracts UUIDs and names from the MISP Project’s [exercise-world cluster](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json). The graph and explorer summarize the original relationships.
