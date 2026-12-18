# Cryptocurrencies, exchanges and wallets of Nacre

A studio confirms a ransomware payment. A bank investigated a wallet at the same exchange. Both files mention names that appear together in an earlier criminal proceeding. Can the briefing team connect the payment to that investigation?

[Open the cryptocurrency casebook](../../relationships/crypto.html) · [Explore relationships](../../relationships/explorer.html?extension=cryptocurrencies) · [Compare the four collections in Pivotick](../../relationships/pivotick.html?extension=cryptocurrencies&extension=financial-institutions&extension=criminal-groups&extension=threat-actors&scope=inside)

[![Six demands paired with bank reviews by exchange, showing distinct actor and group findings and matching or different wallet IDs](../../relationships/crypto.svg)](../../relationships/crypto.svg)

## Read the two files

Start with **RD-06 · Loom Studio**. The studio paid 72 Rillstone (NRLS). Follow the payer wallet CW-12 through receipt RP-06 to destination CW-06 at Spindle Exchange. A ruling excluded TA-719 as the author of the demand. The receipt still stands.

HelixCore Bank reviewed CW-09 at Spindle Exchange. Its file AM-06 cleared Saffron Bench after a name match. The [criminal group register](../criminal-groups/README.md#group-register) documents a partnership between that group and TA-719 in a separate rights dispute. The two wallets have different UUIDs. The studio file supplies no evidence that Saffron Bench received the payment.

## Exchange directory

Each exchange lists two fictional currencies and works with a bank in its home jurisdiction. The [finance desk](../../relationships/finance.html?view=aml) carries the original bank findings. Follow the exchange's `regulated-by` link to the financial authority. A service relationship alone says nothing about complicity.

| Exchange | Bank | Listed currencies |
|---|---|---|
| EX-01 · Canopy Market | Orchard Bank | Shoreglass, Kiteleaf |
| EX-02 · Meridian Desk | Corridor Trust | Shoreglass, Kiteleaf |
| EX-03 · Bell Shoal | Sound Bank | Kiteleaf, Rillstone |
| EX-04 · Summit Register | Plateau Custody Bank | Kiteleaf, Rillstone |
| EX-05 · Silt Quay | Delta Cooperative Bank | Rillstone, Shoreglass |
| EX-06 · Spindle Exchange | HelixCore Bank | Rillstone, Shoreglass |

The nine custodial wallets have a `hosted-by` link. Three self-custodied payer wallets each send one confirmed payment. All twelve use a single currency. Wallet IDs are fictional labels and cannot receive funds. There are no conversion rates between currencies.

## Exercise · Reconcile the receipts

Use the **Payment** filter to prepare separate totals for Shoreglass (NSHG), Kiteleaf (NKLF) and Rillstone (NRLS). Count a settlement only when a receipt links the demand, currency and destination. Compare the two demands for 120 NKLF.

| Demand | Requested | Settlement | Wallet in bank review |
|---|---|---|---|
| RD-01 · Glass Ledger | 84 NSHG | RP-01 · paid | CW-01 · same |
| RD-02 · Winter Catalogue | 50 NSHG | Unpaid | CW-07 · different |
| RD-03 · Bell Archive | 120 NKLF | RP-03 · paid | CW-03 · same |
| RD-04 · Cloud Lease | 120 NKLF | Disputed | CW-08 · different |
| RD-05 · Harbour Reel | 35 NRLS | Unpaid | CW-05 · same |
| RD-06 · Loom Studio | 72 NRLS | RP-06 · paid | CW-09 · different |

**Facilitator check.** The confirmed totals are 84 NSHG, 120 NKLF and 72 NRLS. Cloud Lease supplied an image that the exchange could not corroborate. Filter on **Same wallet** and **Unpaid** to find Harbour Reel. Its wallet appears in an open laundering review even though the broadcaster declined the demand.

## Interpret the evidence

Each demand names a [threat actor profile](../threat-actors/README.md) using `attributed-to` for confirmed authorship, `suspected-link` for unresolved attribution and `mentions` for an excluded candidate. Compare TA-701 and TA-711. Both use Silver Mantis. Only the first has a confirmed demand in this collection. These are new fictional cases. The original cyber incident register stays unchanged.

Each wallet review cites one [bank review](../financial-institutions/README.md#review-a-laundering-referral) through `based-on`. It preserves the bank's finding about the group through `identifies`, `suspected-link` or `mentions`. Even for CW-01 and CW-03, the laundering finding covers a group and the bank file does not establish that the specific ransomware payment was laundered. Keep these reviews with the bank and regulator during the exercise. All files are public and include facilitator answers.

Use the [police and FIU desks](../../relationships/enforcement.html) to follow the [disclosure exercise](../law-enforcement/README.md). Check which wallet each institution cited before drawing conclusions about the payment.

The [judicial register](../judicial-proceedings/README.md#read-the-register) compares four property applications with the original wallet references. Keep demanded, paid and seized amounts separate.

## MISP Galaxy

[Galaxy definition](galaxies/exercise-world-cryptocurrencies.json) · [Cluster records](clusters/exercise-world-cryptocurrencies.json) · [Relationship guide](../../relationships/README.md#cryptocurrencies)

The 36 records have stable UUIDs and a short `crypto-id`. Follow `supports` and `supported-by` for listings. For confirmed transfers, follow `sends` from the payer to the payment and `sends-to` from the payment to the destination. The payment `references` its demand and `uses` its currency. Compare wallet UUIDs across the two files. Only exchanges have geographic references, at country level on the Nacre atlas v2 grid.
