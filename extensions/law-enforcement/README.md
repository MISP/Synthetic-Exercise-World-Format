# Law enforcement and financial intelligence units of Nacre

On 13 December, the Quenari Financial Intelligence Unit decides to brief the criminal police about Copper Loom Circle. A police analyst preparing a report on 18 December cannot find the brief. Is the analyst missing a record?

[Open the police and FIU desks](../../relationships/enforcement.html) · [Explore relationships](../../relationships/explorer.html?extension=law-enforcement) · [Compare five collections in Pivotick](../../relationships/pivotick.html?extension=law-enforcement&extension=financial-institutions&extension=cryptocurrencies&extension=criminal-groups&extension=threat-actors&scope=inside)

[![Six pairs of bank and exchange disclosures, FIU findings and decisions, and the separate actor findings in the police inquiries](../../relationships/enforcement.svg)](../../relationships/enforcement.svg)

## Who receives what?

Each of Nacre's ten countries has a national criminal police agency and a financial intelligence unit (FIU). In **National contacts**, select a jurisdiction to find its FIU, police, bank, regulator, exchange where present and national [CERT](../response-teams/README.md). Every country has contacts even when the exercise assigns it no inquiry.

**Financial intelligence unit.** Six [banks](../financial-institutions/README.md) and six [cryptocurrency exchanges](../cryptocurrencies/README.md) each submit a separate disclosure to their home FIU. The bank cites the wallet in its review. The exchange cites the destination in the ransomware demand. The original reviews stay with the bank and regulator. A disclosure gives the FIU a specific observation to assess.

**Criminal police.** Each agency with a case investigates a demand independently. The police desk shows the evidence about a [threat actor](../threat-actors/README.md) and any brief the FIU has sent. The [criminal group register](../criminal-groups/README.md) documents other partnerships. A partnership alone cannot establish responsibility for a demand.

## Decisions and briefs

For this exercise, a confirmed group finding leads to a limited brief. A lead under review stays with the FIU. An exclusion closes the financial lead. These rules apply to the fictional cases in this collection. The dates distinguish a decision to share from actual receipt.

| Jurisdiction | Group examined by FIU | Decision in December 2025 | Police file | Brief received |
|---|---|---|---|---|
| Quenari League | Copper Loom Circle | 13 · Disseminate | PI-01 | FB-01 on 19 Dec |
| Ilyndor | Fenmark Ring | 14 · Retain | PI-02 | None |
| Orinthia | Lacquer Finch | 15 · Disseminate | PI-03 | FB-03 on 21 Dec |
| Caelum Protectorate | Basalt Choir | 16 · Close | PI-04 | None |
| Neruva Federation | Mirror Wharf | 17 · Retain | PI-05 | None |
| Velkar Republic | Saffron Bench | 18 · Close | PI-06 | None |

## Exercise · The missing brief

1. Select **Quenari League** on the FIU desk. Compare 1 and 7 December 2025. Which reporting institution supplies the second observation? Check both wallet IDs.
2. Advance to 13 December. Record what the FIU decides about the group. Switch to **Police inquiries** on 18 December. Which actor can the analyst name? What evidence has reached the police from the FIU?
3. Advance to 19 December and compare the files again. Decide whether the brief establishes that the group laundered the cooperative's payment.
4. Switch to Neruva Federation. Why is there no brief even though both disclosures cite the same wallet?

**Facilitator check.** Orchard Bank and Canopy Market both cite CW-01. The Quenari police already have a finding about TA-701 Silver Mantis. The FIU sends FB-01 on 19 December, six days after its decision. The brief identifies Copper Loom Circle in a confiscation finding. It leaves the origin of the individual credit open. In Neruva, both disclosures cite CW-05, but ownership remains disputed and the broadcaster declined the demand.

Follow the six inquiries into [judicial proceedings](../judicial-proceedings/README.md). The [judicial register](../../relationships/judicial.html) distinguishes court decisions from the actions police later record.

## MISP Galaxy

[Galaxy definition](galaxies/exercise-world-law-enforcement.json) · [Cluster records](clusters/exercise-world-law-enforcement.json) · [Relationship guide](../../relationships/README.md#law-enforcement-and-fius)

The 46 records use stable UUIDs and short `enforcement-id` labels. Only the 20 agencies have geographic references. Each uses its home country polygon on the Nacre atlas v2 grid.

- Follow `contact-for` from the FIU to reporting institutions. Each disclosure links to its author through `authored-by` and to its FIU through `reports-to`.
- Follow `based-on` from an assessment to its disclosures. A separate brief links back to the assessment, references the inquiry and reports to the assigned police agency. Only the two briefs have incoming `shares` links.
- A police agency is `assigned` an inquiry that `documents` a demand. For both inquiry and assessment findings, `identifies` indicates confirmation, `suspected-link` an open question and `mentions` an excluded candidate. Follow UUIDs when two profiles share a name.

All records and facilitator answers are public. The desk and date filters simulate the exercise audiences and provide no access controls.
