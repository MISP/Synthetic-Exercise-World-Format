# Who cleared Delta Port? Review a disputed notice in MISP

**NACRE-04 · 45 minutes · MISP 3.0.2**

It is 15:00 UTC on 8 February 2025. A driver at Delta Port has seen an all-clear on three platforms. The dispatch desk wants to know whether to send the next convoy. The previous shift left a draft in MISP.

> Three platforms independently confirm Delta Port has reopened. Send the all-clear to the dispatch desk.

You have five minutes to accept, challenge or qualify that advice. Show the dispatcher how you know. All people, outlets, platforms and records in this exercise belong to fictional Nacre. Keep the exercise offline and inside the training organisation.

## Set up the desk

Pair a duty analyst with a reviewer in the same organisation on an isolated instance. One person can switch roles. Give both users access to the event, permission to add records (`perm_add`) and **Analyst Data Creator**. The analyst also needs permission to edit the event. Leave publication, sync, notifications and external lookups off. No custom templates or Galaxies are required.

Ask the administrator to confirm the database migration created the `reviews` table and enable **MISP.event_evidence_review** in **Server Settings**. Review is off by default. If the tab is missing, check the installed revision against [MISP 3.0.2 at 316ebb1](https://github.com/MISP/MISP/tree/316ebb14cc6af5c1dff134f94196f765f4d83c21). An earlier build displayed the same version without Review. [Review behaviour](https://github.com/MISP/MISP/blob/316ebb14cc6af5c1dff134f94196f765f4d83c21/docs/dev/event-evidence-review.md)

**Facilitator.** For a blind run, give the pair only the opening brief and [starter event](examples/nacre-04-starter.json). Release the three update cards in order. Keep the worked event, full registers and debrief until the end. Use one fresh instance per pair if you want separate queues. The files have fixed UUIDs and colleagues in the same organisation share review marks.

1. Save the raw JSON file. On the event list choose **More actions → Import Event → MISP Export File**. Leave **Publish imported events** clear. Import the starter once.
2. Open **[EXERCISE] NACRE-04 · Who cleared Delta Port? H17 (starter)**. Check **Your organisation only**, **Unpublished**, four text Attributes and one event Note, N1. If N1 is missing, add the quoted draft above as an event Note labelled N1.
3. For each update, add one **Other → text** Attribute per record. Copy the complete line starting with its ID, including its source and date. Leave **For IDS** off and set **Disable correlation**. Keep the event, Attributes and each Analyst Data entry **Your organisation only**. Use the dates in the cards for the scenario and let MISP record the actual review times.

### Check the starter tags

Verify the [four common event tags](README.md#tag-exercise-events) and these tags before opening Review. The analyst follows links between posts to advise on a dispatch decision.

```text
sewf:scenario="nacre-04"
sewf:extension="social-posts"
sewf:depth="relationships"
sewf:level="tactical"
sewf:mode="hands-on"
sewf:role="inject"
```

Keep **Push** and **Pull** off for Events and Analyst Data. Leave `sewf:handover="hold"` on both the starter and worked event. Even a fully reviewed queue stays inside this organisation.

## Round 1 · Would you send the convoy?

**8 February, 15:00 UTC · 10 minutes**

1. Open **Review**. A fresh starter has **six pending** rows. Find the event, four Attributes and N1. Open the event row and choose **Mark as reviewed**. Have your partner refresh and count the remaining rows.
2. Start at Ena Quill’s Tidefolio post, PS-04-4. Trace each share to its immediate source. Write down how many posts assert reopening, how many distinct origins they document and what Kiri Vale actually contributes.
3. In the **Note** row, select the count under **All** and open N1. In its [Analyst Data](https://www.circl.lu/doc/misp/analyst-data/) discussion add an **Opinion** on N1. Choose a score from 0 to 100 for agreement with the draft. Cite the post IDs and ask for one missing check. The score measures agreement with the draft, not the chance the port is open.
4. Choose **Mark as reviewed** on N1 even if you disagree. Confirm that the Opinion remains on N1 and that four rows are pending. Open a pending Attribute and try **Next pending** without marking the post. Check the count again. Give the dispatcher a one-sentence answer.

## Round 2 · Where did the correction travel?

**10 February, 19:00 UTC · 15 minutes · [Update 1](examples/nacre-04-update-1.txt)**

Add the three records. Compare SR-04 with SN-10. What can each account tell you about the slip? Which person shared both versions? Search the six supplied posts about port clearance (PN-04) for a correction on Tidefolio. Record the platform, date range, records checked and any gaps in coverage.

Add a new **event Note N2** with your revised dispatch advice. Preserve N1 and its Opinion. From N2 create directed **Relationships** using the target records’ UUIDs. Use `supersedes` for N1, `supported-by` for evidence behind your revision and `cites` for context. Start each link on the Note itself. The post IDs in the text help locate the right Attribute.

**Test the queue.** Open N2 in **Review**. Follow **Earlier versions** to N1 and **Supporting material** to the correction. Mark PS-04-4 reviewed. Wait at least one second. The analyst then edits only its comment to record the source check. Refresh **Pending** and find **Changed**. Recheck the post and mark it reviewed. In the **Attribute** row, select the count under **All**, reopen PS-04-4 and choose **Mark as pending** to hand it back. Clear the filters before continuing. What changed in the evidence? What changed in the queue?

## Round 3 · One receipt, two newsrooms

**4 March · 10 minutes · [Update 2](examples/nacre-04-update-2.txt)**

Add MR-07 and IR-009. The second notice looks like a radio transcript. Count how many reports cover both incidents. Give one explanation for the shared H17 marking that would require no coordination. Ask for the records that could distinguish it from a paid placement. Write down your answer before opening the final card.

**6 March, 21:00 UTC · [Update 3](examples/nacre-04-update-3.txt)**

Add the three checks. Create **event Note N3** about the two notices. Use `cites` to link N3 to N2 and the background records. Use `supported-by` for the checks that justify the finding. Which checks establish whether each newsroom issued a clearance? Which check connects the notices? Decide whether to open a disinformation case. State separately what you can establish about account control, intent of individual sharers and audience response.

## Handover · 10 minutes

Swap seats. Starting at N3, recover N2, the original draft and the reviewer’s objection. Use **Review** to finish examining each record. Leave any unresolved investigative question in the handover even if the queue reaches zero.

Write a short organisation-only **Event Report** with the cutoff, dispatch advice, evidence IDs, outstanding question and who should check it. Locate the new pending report and review it. Keep the event unpublished. A review mark records examination by your organisation on this instance. It grants no approval to publish and stays out of exports and synchronisation.

## Facilitator key

- **8 February.** Hold the all-clear and ask the port desk for a numbered bulletin. PS-04-4 → PS-04-2 → PS-04-1 gives three appearances of one claim. PS-04-3 asks a question. The material establishes circulation, with no independent confirmation of reopening.
- **10 February.** Inkrelay confirms impersonation by SR-04. The newsroom account SN-10 issues PS-04-5 on LumaLoop. Fenn Ori shares it on Reedcast after sharing the claim. Among PS-04-1 through PS-04-6 from 7 to 10 February, Tidefolio has only Ena’s copy. The sample tells us nothing about what Ena read elsewhere. The suspended notice alone cannot establish the port’s physical status.
- **4 March.** IR-009 is one report covering both incidents. Someone could have copied a receipt number. Request the wire issue log, station recording and underlying order before joining the cases.
- **6 March.** The log and recording checks disprove the two claimed clearances. The paid order connects the forgeries and supports **MD-01 · Borrowed Seal**. The newsroom finding concerns the notices. The separate account placement evidence arrives on 7 March, outside this cutoff. Leave the operator and audience effect open.

**Example handover.** “6 March, 21:00 UTC. Hold dispatch pending a fresh port bulletin. LOG-04 and LOG-07 rule out both claimed authorisations. ORDER-H17 links the false notices to one paid distribution order. The platform liaison should request placement records. We cannot identify the operator or say who acted on the posts.”

### Review the handover

These screenshots come from an isolated [MISP 3.0.2 instance](https://github.com/MISP/MISP/tree/316ebb14cc6af5c1dff134f94196f765f4d83c21) with Review enabled. The starter opened with six pending records. Two users in the same organisation saw the same marks.

Search **Review** for `PS-04-4`. After the comment edit, the post counts as pending and carries the **Changed** badge. The search narrows the counts to the matching post.

![The Review queue shows PS-04-4 as Changed. Its comment traces the share back to PS-04-1.](figures/nacre-04-review-changed.png)

Clear the filters. Once the team has reviewed all 16 records, adding the handover report creates the only pending row. Open **Read the report**, check the dispatch advice and mark the report reviewed. The queue should now show 17 reviewed and zero pending.

![The H17 handover is the only pending record. The event, 12 Attributes and three Notes are reviewed.](figures/nacre-04-review-handover.png)

### Check a worked event

Import the [worked event](examples/nacre-04-worked.json) separately for comparison. It has its own UUIDs and stops before the Event Report. Expect **16 pending rows** on first import, comprising the event, 12 Attributes and three Notes. The Opinion and 14 Relationships appear in the discussion. Editing a Note clears its review marks. An edit to the event does not reopen its own row.

| Start here | What the next analyst should recover |
|---|---|
| N3 | Three supporting checks, plus citations to N2, MR-07 and IR-009 |
| N2 | Six supporting records, a citation to Kiri’s question and a link that supersedes N1 |
| N1 | The original advice and an Opinion of 10 disputing the independence of the posts |

In the **Note** row, select **All** and open N1. The reviewer disputes the claim that the three posts independently confirm reopening.

![The worked event has 16 pending records. N1 shows the reviewer’s Opinion of 10 and a link to the later assessment.](figures/nacre-04-review-dissent.png)

Choose **Mark as reviewed** on N1. MISP opens N2 and leaves 15 records pending. Follow **Supporting material** to PS-04-5, then return to N2 and use **Earlier versions** to verify that the objection remains on N1.

![N2 shows the supporting posts, Kiri’s question as cited context and N1 under Earlier versions.](figures/nacre-04-review-correction.png)

For an optional local export check, request JSON from `POST /events/restSearch` with `eventid` set to the worked event’s local ID and `includeAnalystData` set to `true`. Save the response as `export.json`. Compare it with the original using the [Python checker](examples/check_nacre_04.py) from the same directory as the worked JSON.

```sh
python3 check_nacre_04.py export.json
```

Check the source and destination of each link. A PyMISP 3.0.0 round trip can preserve the count while moving the source from a Note to the event. Use the original JSON for import.

The worked event uses `sewf:role="assessment"` instead of inject and adds `sewf:extension="media"` and `sewf:extension="social-media"` for the newsroom and account evidence. After the exercise, compare the [post trail](../extensions/social-posts/README.md), [newsroom reviews](../extensions/media/README.md) and [account decisions](../extensions/social-media/README.md). The exercise draws on the review and handover methods in [Dulaunoy and Bonhomme’s MISP study](https://github.com/adulau/fimi-misp-paper) and the [MISP Book Review walkthrough](https://www.circl.lu/doc/misp/disinformation/#disinfo-review-queue).
