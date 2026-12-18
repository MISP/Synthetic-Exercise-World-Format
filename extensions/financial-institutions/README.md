# Financial institutions of Nacre

BlueBridge Networks has recalled a coverage map. Sound Bank wants to know whether the recall concerns its payment processor. The bank also has a court ruling on suspected money laundering. Which facts belong in a bulletin to other banks?

[Open the finance desk](../../relationships/finance.html) · [Explore relationships](../../relationships/explorer.html?extension=financial-institutions) · [Compare banks and criminal group reviews](../../relationships/pivotick.html?extension=financial-institutions&extension=criminal-groups&scope=inside)

[![Ten banks grouped by payment processor with their regulators, national CERTs and service notice decisions](../../relationships/finance.svg)](../../relationships/finance.svg)

## Follow a payment

Each country has one example bank and one financial authority. A bank uses one of three processors. All three settle through HelixForge Settlement (ST-01) in the Velkar Republic. A bank and its processor can answer to different authorities.

| Processor | Client banks | Service dependency |
|---|---|---|
| HelixMatrix Payments (PP-01) | North Gate Bank, HelixCore Bank, Steppe Credit Bank, Corridor Trust | Basin Compute Campus |
| RidgePay (PP-02) | Tundra Mutual, Plateau Custody Bank, Sound Bank | BlueBridge Networks |
| Estuary Switch (PP-03) | Delta Cooperative Bank, Tideport Savings, Orchard Bank | DeltaReach |

Select **Sound Bank** in the bank directory. Orinthia supervises the bank, Caelum supervises RidgePay and Velkar supervises settlement. For technical coordination, follow the bank's link to Orinthia CERT. The [telecom](../telecom/README.md) and [data center](../datacenters/README.md) records identify the providers behind each processor. A dependency gives the bank a reason to check continuity. An outage at the bank would need separate evidence.

## Decide what to share

All ten banks belong to the Nacre Banking Association (FA-01). It sponsors the Nacre Financial Information Sharing and Analysis Center (IX-07). Finance CSIRT (SC-07) operates the ISAC and joins its fourteen financial operators as a member. It coordinates with all ten national CERTs and the Connectivity and Computing CSIRTs in [response teams](../response-teams/README.md).

The [incident register](../cyber-incidents/README.md) records 15 secondary impacts on banks and processors. The three cases below link the affected provider to a separate continuity or reconciliation task at its client processor. The original response teams retain the case. Finance CSIRT writes separate notices for the processors that depend on those providers. Each notice cites a specific revision in the [attribution assessments](../attribution-assessments/README.md). An aligned, retained or revised assessment allows a service bulletin. A provisional assessment stays with the team.

| Decision date | Notice | Assessment | Circulation |
|---|---|---|---|
| 3 March 2025 | FN-02 · Network coverage revision | AA-0005-2 | ISAC members |
| 12 May 2025 | FN-01 · Campus credit reconciliation | AA-0032-2 | ISAC members |
| 8 September 2025 | FN-03 · Carrier notice on hold | AA-0078-1 | Finance CSIRT only |

**Exercise.** Set the finance desk to 2 March 2025 and select **Financial ISAC**. Advance one day. RidgePay's clients can now check which coverage map they received. Advance to 8 September and compare the member view with **Finance CSIRT**. Explain why the team has one more notice. Only the team view includes the incident and assessment identifiers.

## Review a laundering referral

Each anti-money-laundering (AML) review names its authoring bank and goes to that bank's home regulator. Follow the finding to the [criminal group register](../criminal-groups/README.md). Four reviews also cite earlier registry cases. Those cases establish what happened in a separate inquiry.

| Review | Reporting bank | Group examined | Financial finding |
|---|---|---|---|
| AM-01 | Orchard Bank | Copper Loom Circle | Confirmed by confiscation order |
| AM-02 | Corridor Trust | Fenmark Ring | Under review |
| AM-03 | Sound Bank | Lacquer Finch | Confirmed by court decision |
| AM-04 | Plateau Custody Bank | Basalt Choir | Excluded by registry correction |
| AM-05 | Delta Cooperative Bank | Mirror Wharf | Under review |
| AM-06 | HelixCore Bank | Saffron Bench | Excluded after a name match |

Use `identifies` for a confirmed finding, `suspected-link` for an open question and `mentions` for an excluded group. These links originate at the review. The bank reports the finding. For example, AM-04 excludes Basalt Choir from the funds in question while the identity fraud finding in IP04 still stands.

**Facilitator check.** Select **Restricted AML reviews** on 16 November. Sound Bank sends AM-03 to the Orinthia Financial Authority. Keep the court decision out of the RidgePay bulletin. All exercise files are public. The views simulate these audiences and provide no access controls.

## Intelligence liaison

Two [civilian intelligence services](../intelligence-organisations/README.md) also belong to IX-07. Velkar’s CI-05 and Ilyndor’s CI-07 can receive member notices. Their membership excludes CSIRT working notes and restricted laundering reviews.

## MISP Galaxy

[Galaxy definition](galaxies/exercise-world-financial-institutions.json) · [Cluster records](clusters/exercise-world-financial-institutions.json) · [Relationship guide](../../relationships/README.md#financial-institutions)

The 36 records use stable UUIDs and a short `financial-id`. The [base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) supplies country and company identities. HelixCore Bank, HelixMatrix Payments and HelixForge Settlement each use `models-role-of` to distinguish a financial role from its parent company. Country references give the jurisdiction without inventing branch locations.

The fourteen operators carry descriptive `financial-tags` from version 7 of the [MISP financial taxonomy](https://github.com/MISP/misp-taxonomies/blob/main/financial/machinetag.json). For example, RidgePay has `financial:categories-and-types-of-services="e-money-and-payment"` and HelixForge Settlement has `financial:services="settlement"`. Exercise authors can select these machine tags when preparing events. Importing the cluster does not apply event tags automatically.

The [proposed MISP relationships](https://github.com/MISP/misp-objects/pull/627) pair `regulates` with `regulated-by` and `processes-payments-for` with `uses-payment-processor`. The cluster records both directions so an analyst can start with a regulator, bank or processor.
