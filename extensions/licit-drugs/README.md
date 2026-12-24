# Nacre licit drug production

Six licence holders supply medicines on Nacre. Two produce medical opium for other manufacturers. Four supply finished medicines to hospitals and a clinic. Each licence covers one registered product.

[![Six registered offices on Nacre, grouped by opium, opium-derived medicine and synthetic drug](licit-drugs-map.svg)](licit-drugs-map.svg)

Search the [Nacre atlas](../../geography/README.md) by producer ID, name or product. Select **Supplies** to follow a delivery relationship or **Related case** to open a finding about the producer’s identity. The markers locate registered offices.

## Active licences

| ID | Licence | Holder | Country | Registered product | Supplies |
|---|---|---|---|---|---|
| LP01 | MED-01 | Linden Vale Cooperative | Quenari League | Linden medical opium | Delta Formulary Works |
| LP02 | MED-02 | Fairbank Growers | Ilyndor | Fairbank medical opium | Tidewell Medicines |
| LP03 | MED-03 | Delta Formulary Works | Neruva Federation | Merrow analgesic | Delta General Hospital |
| LP04 | MED-04 | Tidewell Medicines | Brinax Collective | Nerelle analgesic | Tideport Community Clinic |
| LP05 | MED-05 | Aster Bay Therapeutics | Orinthia | Velune analgesic | Sound Community Hospital |
| LP06 | MED-06 | Mesa Vale Pharma | Caelum Protectorate | Caldrin sedative | Plateau General Hospital |

Merrow and Nerelle are opium-derived medicines. Velune and Caldrin are synthetic medicines. The register records who supplies whom. It contains no batch or shipment history.

## Exercise case · A name on two records

A hospital buyer flags two suppliers after reading the [illicit production findings](../illicit-drugs/README.md). Case IP01 mentions Linden Vale, which supplies the manufacturer of Merrow. Case IP04 mentions Mesa Vale, which supplies Caldrin directly. The buyer proposes listing both medicines as unauthorized.

**Participant task.** Trace each medicine to its licence holder and recipient. Identify the role of each named supplier in the case file. What can the buyer conclude about the two medicines?

**Facilitator check.** Delta Formulary Works supplies Merrow to Delta General Hospital under MED-03. Linden Vale operates Hollow Reed separately. The ruling covers Hollow Reed opium and says nothing about a delivery of Merrow. Mesa Vale supplies Caldrin to Plateau General Hospital under MED-06. Ember Row used Mesa Vale’s name without permission. Both registered medicines retain active licences. Neither case establishes that an unauthorized product reached a hospital.

The [criminal group reviews](../criminal-groups/README.md#registry-reviews) cite four licence holders. Two had their names copied. Check the original findings before treating a citation as evidence of involvement.

## MISP Galaxy

Import the [Galaxy definition](galaxies/exercise-world-licit-drugs.json) and [cluster collection](clusters/exercise-world-licit-drugs.json) under type `exercise-world-licit-drugs`. The collection contains six producers and six products. Load the [pinned base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) and [civil and humanitarian services](../civil-humanitarian/README.md#misp-galaxy) for countries and healthcare recipients. Load both drug collections together to resolve links in both directions with [illicit drug production](../illicit-drugs/README.md#misp-galaxy).

Tidewell Medicines uses Basin platinum temperature probes. Follow `uses` to the probes and `supplied-by` to Basin Gauge Works in the [platinum supply chain](../rare-materials/README.md#misp-galaxy).

| Relationship | Meaning |
|---|---|
| `located-in` | Places a registered office in its country. |
| `manufactures`, `manufactured-by` | Connect a licence holder and its registered product in both directions. |
| `supplies`, `supplied-by` | Connect the two pairs of licensed suppliers and manufacturers. Hospitals and the clinic receive a one-way `supplies` link. |
| `operator-of` | Records a confirmed operating role in Hollow Reed or Nightglass. The licence does not extend to that operation. |
| `similar` | Compares two products by reported class only. Composition and supply cannot be inferred. |

Inspect the [licensed producer relationships](../../relationships/explorer.html?extension=licit-drugs) or read the [relationship guide](../../relationships/README.md#drug-production).

The map adapts the [Nacre atlas v2](../../geography/README.md#coordinate-reference) under [CC BY 4.0](../../LICENSE).
