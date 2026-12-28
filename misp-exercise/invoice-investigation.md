# Investigate an invoice lure and share an assessment in MISP

**NACRE-03** adapts the supplied MISP training into three 30-minute activities. Build and correlate a NovaCore investigation, extend a partner's event with your own assessment, and turn a source bulletin into a reviewed release. Each activity can be facilitated separately.

Thanks to Koen Van Impe for the MISP user training on which this exercise is based. [cudeso.be](https://cudeso.be/)

The case takes place in the fictional Asterin Union. It uses reserved domains, documentation addresses, and example hashes. The evidence is in this guide and the JSON fixtures. Treat the scenarios as records for analysis.

## Prepare the lab

- Use an isolated MISP instance. Give participants roles that can create and edit events, attach tags and Galaxy clusters, and create Analyst Data. Assign a reviewer with publication permission. Keep exercise notifications and external integrations off. [MISP exercise setup](README.md#prepare-the-exercise-environment)
- Load the base **Synthetic Exercise World** Galaxy and the **file**, **url**, and **domain-ip** object templates. Enable the warninglist for documentation IPv4 networks. Enable the TLP and Workflow taxonomies for the tagging steps. [Galaxy loading](README.md#load-the-nacre-galaxy-and-clusters) · [MISP object templates](https://www.circl.lu/doc/misp/misp-objects/#object-templates)
- Have the facilitator open the events list and select **Import Event → MISP Export File**, then upload the two reference events in the JSON file below. Keep **Take ownership of the event** off if offered so the events retain their distinct creator organisations. Allow participants to read both events before starting. In a shared lab, publish the reference events to the intended exercise community with notifications off if the lab's visibility rules require it. Record the UUID of the NovaNimbus event. [Reference events JSON](examples/nacre-03-reference-events.json)
- Choose a participant suffix for each event title. Use the fixed exercise date **2026-11-20**, or agree on a common date and keep it consistent in your records. Have participants keep their drafts organisation-only.

### Classify each invoice event

Keep server Push and Pull off for all three activities. Check the [four common global tags](README.md#tag-exercise-events) on each imported or newly created event. For the NovaCore investigation start with these additional tags.

```text
sewf:scenario="nacre-03"
sewf:depth="setting"
sewf:level="technical"
sewf:mode="hands-on"
sewf:role="assessment"
```

Use `sewf:role="background"` instead of assessment for both partner references. Keep the bulletin assessment in C on hold too. In this lab, local publication does not authorise peer exchange.

## A. Build and correlate one event

### A1. Create the investigation

You work in the SOC at **NovaCore Systems**, an energy company in the Asterin Union. Finance received a message claiming to be from **NovaMatrix Systems**. Proxy record P01 shows a download after the employee followed a link. The simulated sandbox summary S01 describes credential collection and a transfer to the domain and address below. The evidence leaves open whether the file ran on the workstation. A colleague raises **TA-700 Obsidian Jackal** as a hypothesis.

Create **[EXERCISE] NACRE-03 · NovaCore invoice investigation**, appending your participant suffix. Choose **Ongoing**, **Undefined**, and **Your organisation only**. Keep the event in draft while you work.

### A2. Encode the evidence and its relationships

| Object | Values | Source |
|---|---|---|
| `file` | Filename `Invoice-N03-051.pdf.exe`, MD5 `8263d5c60fcf686d34eb45568f858e83` | Simulated sandbox summary S01 |
| `url` | `https://invoices.novamatrix.example/Invoice-N03-051.pdf.exe` | Synthetic proxy record P01 |
| `domain-ip` | `sync.invoice-documents.example` and `198.51.100.42` | Simulated sandbox summary S01 |

Use **Objects → Add Object**. Keep **For IDS** off for the training values and enable correlation on the filename, hash, domain, and IP. Enter source comments, then add the following references from the file object's reference controls.

- **File → `downloaded-from` → URL**, supported by P01.
- **File → `exfiltrates-to` → domain-IP**, supported by S01 in the simulated sandbox.

Select **Structure** on the event overview or expand the file's references in **Objects**. Check that both references point outward from the file. Facilitators can use the NovaCore starter event with **POST `/events/add`** to load the objects and references for a demonstration. Use fresh UUIDs for independent imports into the same database. [NovaCore starter event](examples/nacre-03-invoice-event.json)

![The actual NACRE-03 NovaCore event in MISP, showing the source objects and references.](figures/nacre-03-objects.png)

### A3. Review tags, context, and correlations

Apply the exercise handling tag `tlp:amber` at global scope, then add `workflow:state="ongoing"` as a local event tag. If the course-of-action taxonomy is enabled, add `course-of-action:active="deny"` locally to the MD5 as a proposed action for discussion. Leave the training indicator's IDS flag off. Review the tag scope in the event and attribute views.

Open **Synthetic Exercise World**, read **TA-700 Obsidian Jackal**, and record what the catalog says about its origin and motivation. Attach the actor cluster locally to the event as investigative context. Replace `sewf:depth="setting"` with `sewf:depth="entities"` because the assessment now uses a specific world record. Record its status as an unconfirmed hypothesis in a Note so a reader understands why it appears.

Create **Initial assessment** as a report with **Your organisation only**. Reference the evidence objects in the report. Summarise what P01 and S01 each establish, what remains uncertain on the workstation and about attribution, and which endpoint evidence the SOC should check next.

Inspect the associations for the MD5 and `198.51.100.42`. Identify which partner event shares the specimen hash and which shares only an IP with the NovaCore investigation. Discuss what additional evidence would connect the events. An object reference encodes a directed relationship you recorded. A correlation connects matching values.

## B. Extend and release a partner event

### B1. Assess the source and add your own event

Open **[EXERCISE] NACRE-03 · NovaNimbus invoice lure**. Read **Invoice lure investigation**. Add an organisation-only **Note** on relevance to NovaCore and an **Opinion** on whether the report supports classifying its transfer as **Exfiltration Over C2 Channel (T1041)**. Explain your rating. A neutral rating with a short evidence gap is appropriate if the mechanism remains unclear.

Create a separate **[EXERCISE] NACRE-03 · NovaCore follow-up** event with **Extends** set to the NovaNimbus event UUID. Start with **Your organisation only** and **Ongoing**. Add a `domain-ip` object with `sync.invoice-documents.example` and `203.0.113.64`. Its source is an unverified synthetic SOC alert export. In the event header, open the **Extends** menu and select the NovaNimbus event to merge it into the view. Check the UUID and author of each event.

Tag the follow-up separately with the common tags and the initial investigation tags above, replacing assessment with `sewf:role="response"`. Verify hold on both UUIDs before local publication. **Extends** links MISP events. Use `sewf:extension` only for a world dataset. Keep the restricted IP out of shared comments and reports as well.

![The NACRE-03 follow-up in MISP's Extending view, showing the NovaNimbus source report alongside the NovaCore contribution.](figures/nacre-03-extend.png)

### B2. Check quality and release

1. Check warninglist information for `203.0.113.64`. Record the reason for keeping **For IDS** off and retain the attribute with its source comment. Apply local workflow tags for the outstanding review.
2. Add an **External analysis** attribute of type **link** for `https://reports.asterin.example/nacre-03/novanimbus-invoice`. Enable correlation on the source link and leave **For IDS** off.
3. Inspect correlation on the follow-up domain. Temporarily disable it, refresh, and check that the domain association with your A event disappears. Re-enable it and verify that it returns. Other matching values may still connect those events.
4. For the lab release, move the follow-up event to **This community only**. Keep the object and domain on **Inherit event** and set the IP's own distribution to **Your organisation only**. Reopen the event and check the saved settings.
5. Review any locally required classification tags and the publication preview. Choose **Publish** with notifications off. Use an ordinary user in another organisation on the same instance to verify access to the event and domain. Check that the IP remains restricted. Record who could receive the event according to the lab's publication settings.

![The actual NACRE-03 follow-up after publication, opened as a separate exercise organisation.](figures/nacre-03-recipient.png)

## C. Turn a source bulletin into a reviewed brief

Use this fictional Asterin bulletin as the external report for the final activity.

> NovaNimbus reports a simulated invoice email with an attachment. Its endpoint log records execution of the attachment in the test observation. The lab observed two legitimate utilities, `archive-client.exe` and `transfer-client.exe`, during review. The report says files were archived before transfer. The transfer channel and any actor association remain unconfirmed. The sample and destination in the NovaNimbus reference event came from the provider's training evidence.

1. Search MISP for the report link and hash before adding new records. Decide whether your audience needs a separate source assessment or a contribution extending an existing event. Document that decision.
2. Record the report URL as a correlatable **External analysis → link** with **For IDS** off. If you use **Freetext Import** for the supplied hash or domain, review the detected types, warninglist matches, and comments. Add the two filenames as contextual observations with **For IDS** off. If the same filename appears elsewhere, record the match and the evidence you would need to link the observations.
3. Attach ATT&CK context if the corresponding Galaxy is available. **T1566.001** fits the reported attachment lure and **T1560.001** fits the reported archive operation. Keep the transfer method and actor association in the assessment as unknowns. Explain which statements came from the bulletin and which are your judgements.
4. Write a short **Internal assessment** report with organisation-only distribution. Include source references, a confidence statement, and a request for follow-up evidence. Add an Analyst Data note covering source credibility or an evidence gap. If a facilitator inject corroborates an observation, record a sighting with its source and time.
5. Review relevance, false positives, source credibility, handling tags, and each record's audience. Clear the review tasks as you complete them. If Control requests release, publish the reviewed exercise event and verify the intended audience from a recipient account.

## Facilitator check

- **A.** The file has exactly two outward references. NovaNimbus shares the same MD5, which is stronger specimen evidence than the IP-only association with NovaMatrix. The catalog's actor context is a starting hypothesis. The proxy download and sandbox behaviour leave NovaCore workstation execution unconfirmed.
- **B.** The separate contribution retains its own UUID and links to the original parent. The source records stay intact. The draft IP is from a documentation range and remains out of the recipient view after publication. For the domain toggle, confirm the domain association itself and use the hash or source-link associations as separate observations.
- **C.** The brief distinguishes the bulletin, observables, and analyst judgements. Legitimate utility names stay contextual. The report link can correlate with other assessments of the same report, and the local review explains what makes any proposed indicator suitable for a specific defensive decision.

The screenshots show NACRE-03 records from a local exercise run on MISP's `3.0_wip` branch. [MISP exercise guide](README.md)
