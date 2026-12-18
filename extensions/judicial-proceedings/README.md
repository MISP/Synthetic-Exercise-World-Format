# Prosecutors, courts and judicial proceedings of Nacre

On 21 January 2026 the Orinthia Criminal Court issues an arrest warrant and a seizure order in Bell Archive. A week later, a newspaper reports that police have arrested the individual and seized the funds. Which parts can the court reporter verify?

[Open the judicial register](../../relationships/judicial.html) · [Explore relationships](../../relationships/explorer.html?extension=judicial-proceedings) · [Compare five collections in Pivotick](../../relationships/pivotick.html?extension=judicial-proceedings&extension=law-enforcement&extension=cryptocurrencies&extension=criminal-groups&extension=threat-actors&scope=inside)

[![Six judicial proceedings showing prosecutors, courts, hearings, warrant decisions, seizure orders and documented police actions](../../relationships/judicial.svg)](../../relationships/judicial.svg)

## From inquiry to hearing

Select **Prosecutors and courts** to find a public prosecutor and a criminal court in each of Nacre's ten countries. The prosecutor has contacts at the national police and the financial intelligence unit (FIU). Six jurisdictions have proceedings in this exercise.

Each proceeding starts with a [police inquiry](../law-enforcement/README.md). Only Glass Ledger and Bell Archive cite intelligence briefs. Their references to [criminal groups](../criminal-groups/README.md) come from FB-01 and FB-03 respectively. The original disclosures and internal FIU assessments stay outside the court file.

The docket preserves each police finding about a [threat actor profile](../threat-actors/README.md). An arrest application names a separate fictional individual. A profile name alone cannot establish that person's identity. In Winter Catalogue, the court refuses the application after hearing a challenge to the identification.

## Read the register

Set **As of** to a day in January 2026. **Measure** selects cases with an application on file by that day. Both measures remain visible in the selected proceeding so you can compare their histories. The table shows the position on 31 January.

| Proceeding | Arrest application | Property application |
|---|---|---|
| JP-01 · Glass Ledger | Warrant issued, arrest recorded | 12 NSHG seized |
| JP-02 · Winter Catalogue | Refused | None |
| JP-03 · Bell Archive | Warrant issued, no arrest recorded | 18 NKLF seized |
| JP-04 · Cloud Lease | None | Refused, alleged 120 NKLF credit unverified |
| JP-05 · Harbour Reel | None | None |
| JP-06 · Loom Studio | None | Order for 15 NRLS, no seizure recorded |

Each property application names a portion of a claimed balance in the [wallet register](../cryptocurrencies/README.md). Compare the application with the exchange evidence and the police record. For example, the 120 NKLF demanded in Bell Archive and the 18 NKLF seized there answer different questions. A provisional seizure leaves ownership and final forfeiture undecided.

## Exercise · Check the headline

1. Open **Bell Archive** on 20 January. Find the prosecutor, the hearing and the two applications. What authority does the file show for either action?
2. Advance to 21 January, then 28 January. Check whether a court decision has a corresponding police record.
3. Advance to 29 January and draft a one-sentence correction. Compare the sequence with **Glass Ledger** on 26 and 27 January.

**Facilitator check.** On 28 January the record supports only the issuance of AW-03 and SO-03. On 29 January, SZ-03 records provisional custody of 18 NKLF. No arrest is recorded in Bell Archive. By contrast, the Glass Ledger police record AR-01 on 26 January and SZ-01 on 27 January. None of these entries establishes guilt.

## MISP Galaxy

[Galaxy definition](galaxies/exercise-world-judicial-proceedings.json) · [Cluster records](clusters/exercise-world-judicial-proceedings.json) · [Relationship guide](../../relationships/README.md#judicial-proceedings)

The 56 records carry stable UUIDs and short `judicial-id` labels. Only the prosecutors and courts have geographic references. They use national jurisdictions on the Nacre atlas v2 grid. All names, judicial rules and evidence are fictional.

- Follow `assigned` from the prosecutor or court to a proceeding and `based-on` to its police inquiry. A `mentions` link is a citation. Check `police-attribution` for the status of the named profile.
- The prosecutor authors the application. Its `identifies` link names the individual or claimed asset. The court's `issuer-of` link leads to a warrant, seizure order or refusal. Each ruling cites the hearing and the application.
- An arrest or seizure `executes` an issued decision and links to the police through `executed-by`. An absent execution record leaves the outcome unconfirmed.
