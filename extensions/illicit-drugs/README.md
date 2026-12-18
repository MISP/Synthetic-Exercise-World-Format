# Nacre illicit drug production

Four closed cases pair an unauthorized producer with a licence holder. In the opium cases and again in the synthetic drug cases, one licence holder ran a separate operation and another had its name copied.

[![Four Nacre case registries and their findings of shared operation or impersonation](illicit-drugs-map.svg)](illicit-drugs-map.svg)

Markers show the offices holding the case files. Production locations are unknown. Search the [Nacre atlas](../../geography/README.md) by case ID, producer or finding. Select the **Licensed record** to compare the registered product and recipient.

## Case register

| Case | Registry | Unauthorized producer | Reported product | Licensed record | Finding |
|---|---|---|---|---|---|
| IP01 | Quenari League | Hollow Reed Unit | Hollow Reed opium | LP01 · Linden Vale Cooperative | Shared operator |
| IP02 | Ilyndor | Slate Ford Group | Slate Ford opium | LP02 · Fairbank Growers | Impersonation |
| IP03 | Orinthia | Nightglass Unit | Nightglass synthetic analgesic | LP05 · Aster Bay Therapeutics | Shared operator |
| IP04 | Caelum Protectorate | Ember Row Group | Ember Row synthetic sedative | LP06 · Mesa Vale Pharma | Impersonation |

The [licence register](../licit-drugs/README.md) pairs the first two products with Linden and Fairbank medical opium. Nightglass and Velune share the reported class of synthetic analgesic. Ember Row and Caldrin share the reported class of synthetic sedative. The composition of each unauthorized product is unknown.

## Exercise case · Correct the bulletin

A draft bulletin names all four licence holders as operators of unauthorized production. Its author found each name in a case file and matched the product class.

**Participant task.** Review the four findings. Rewrite the bulletin to identify the confirmed operators and the parties whose names were copied. Give one piece of evidence for each decision.

**Facilitator check.** A signed ruling identifies Linden Vale as the operator of Hollow Reed (IP01). An ownership review establishes that Aster Bay operates Nightglass (IP03). The Ilyndor registry attributes the opium to Slate Ford, which used Fairbank’s name (IP02). The Caelum panel confirms that Ember Row claimed Mesa Vale’s identity (IP04). Remove Fairbank and Mesa Vale from the list of operators. Keep both names in the case references so that readers can trace the corrections.

The [criminal group reviews](../criminal-groups/README.md#registry-reviews) connect each case to a group with a separate role. Use the original findings here to check who operated the unit.

## MISP Galaxy

Import the [Galaxy definition](galaxies/exercise-world-illicit-drugs.json) and [cluster collection](clusters/exercise-world-illicit-drugs.json) under type `exercise-world-illicit-drugs`. The collection contains four cases, four producers and four products. Load the [pinned base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) for registry countries and both drug collections together to resolve reciprocal links with [licit drug production](../licit-drugs/README.md#misp-galaxy).

| Relationship | Meaning |
|---|---|
| `located-in` | Places the case registry in its country. |
| `references`, `involved-in` | Each case cites both producers and both products. The unauthorized producer links back to the case. A citation alone establishes no operating role. |
| `manufactures`, `manufactured-by` | Connect each unauthorized producer and its reported product in both directions. |
| `operated-by`, `operator-of` | Record confirmed control in both directions for IP01 and IP03. |
| `impersonates` | Points from the unauthorized producer to the licence holder whose name it used in IP02 and IP04. |
| `similar` | Compares products in both directions by reported class. It establishes neither chemical equivalence nor a supply relationship. |

Inspect the [illicit production relationships](../../relationships/explorer.html?extension=illicit-drugs) or read the [relationship guide](../../relationships/README.md#drug-production).

The map adapts the [Nacre atlas v2](../../geography/README.md#coordinate-reference) under [CC BY 4.0](../../LICENSE).
