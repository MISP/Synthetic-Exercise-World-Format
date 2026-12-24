# Nacre chemical industry

Delta Refinery supplies two production chains. A pipeline brings feedstock to Delta Polymer Works, where pellets and liquid binder leave by rail and road. The coastal tanker *MV Amberwake* carries base oil to Sound Lubricants. A separate cargo boat takes the lubricant blend north.

[![Nacre map of six chemical plants with pipeline, tanker, rail, road and coastal freight deliveries from Delta Refinery](chemical-industry-map.svg)](chemical-industry-map.svg)

Search the [Nacre atlas](../../geography/README.md) by plant ID, delivery ID, product or vessel name. Select **Receives via** or **Sends via** at a plant to see the cargo, terminals and destination. The map shows the full delivery, including local transfers at either end of a shared route.

## Plants and products

| ID | Plant | Country | Output | Recipients |
|---|---|---|---|---|
| CH01 | Delta Polymer Works | Neruva Federation | Resin pellets and liquid binder | Pellets to CH02 and CH03, binder to CH06 |
| CH02 | Corridor Film Works | Ilyndor | Grain sack liners | Crossway Grain Store |
| CH03 | Coast Moulding | Brinax Collective | Reusable chip trays | Inlet Package Works |
| CH04 | Sound Lubricants | Orinthia | Lubricant blend | Sound Harbor equipment and CH05 |
| CH05 | Polar Service Oils | Soreth Dominion | Cold store machinery oil | Aurora Cold Store |
| CH06 | Brinax Coatings | Brinax Collective | Carton varnish | Tidewell Medicines |

Crossway and Aurora use the supplies for packaging and equipment respectively. Inlet uses the trays to handle chips. Tidewell uses varnish on the outside of medicine cartons. Local deliveries have supplier and recipient records only.

All six plants draw power from their national distribution areas. Five use local water districts. The water supply for Polar Service Oils is unspecified.

## Deliveries and handoffs

| ID | From → to | Cargo | Service | Freight terminals in dispatch order |
|---|---|---|---|---|
| CX01 | Delta Refinery → CH01 | Polymer feedstock | Dedicated pipeline | Direct to plant |
| CX02 | Delta Refinery → CH04 | Base oil | Coastal tanker · *MV Amberwake* | Delta Port → Sound Harbor |
| CX03 | CH01 → CH02 | Resin pellets | R02 · Corridor–Delta Railway | Delta Port → Corridor Interchange |
| CX04 | CH01 → CH03 | Resin pellets | D07 · Coast Highway, freight truck | Delta Port → Coast Terminal |
| CX05 | CH01 → CH06 | Liquid binder | D07 · Coast Highway, road tanker | Delta Port → Coast Terminal |
| CX06 | CH04 → CH05 | Lubricant blend | S01 · Northern Supply Run, cargo boat | Sound Harbor → North Quay |

The [oil network](../oil-refining/README.md#pipelines-and-tanker-routes) also sends diesel from Delta Refinery to Sound Fuel Depot on M01. CX02 has its own vessel, cargo and destination. The [transport network](../transport/README.md#routes) lists the shared corridors in both directions. Each CX record describes one direction of delivery.

## Exercise case · Two tankers on the manifest

Delta Port’s dispatch board shows “tanker delivered” without a route ID. Sound Harbor reports that *MV Amberwake* has discharged its base oil. Coast Terminal reports two trucks carrying resin pellets and no liquid binder. The rail dispatcher confirms that the resin train reached Corridor Interchange.

**Participant task.** Reconcile the four dispatches. Identify the consignee still waiting for a tanker and the local customer to contact. Decide whether the reports confirm a diesel delivery or receipt of lubricant at North Quay.

**Facilitator check.** Sound Harbor confirms the sea leg of CX02. Corridor Interchange confirms CX03 and Coast Terminal confirms CX04 at their respective terminals. Ask each plant to confirm final receipt. CX05 remains unconfirmed. Brinax Coatings should check its binder stock before updating Tidewell Medicines on carton varnish availability. M01 and CX06 need separate receipts from Sound Fuel Depot and North Quay.

## MISP Galaxy

Import the [Galaxy definition](galaxies/exercise-world-chemical-industry.json) and [cluster collection](clusters/exercise-world-chemical-industry.json) under type `exercise-world-chemical-industry`. The 20 records cover six plants, seven products, six deliveries and one vessel. The vessel has no fixed position.

Delta Polymer Works uses Basin platinum temperature probes and Sound Lubricants uses Waystone ceramic pump seals. Each [equipment purchase](../rare-materials/README.md#misp-galaxy) links to the component through `uses` and to its plant through `supplied-by`. These purchases are separate from bulk chemical deliveries.

Load the [pinned base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) for countries. Import both this collection and [oil refining](../oil-refining/README.md#misp-galaxy) to resolve the refinery links in both directions. The other linked collections are [transport](../transport/README.md#misp-galaxy), [electricity](../electricity/README.md#misp-galaxy), [water supply](../water-supply/README.md#misp-galaxy), [agriculture](../agriculture/README.md#misp-galaxy), [microelectronics](../microelectronics/README.md#misp-galaxy) and [licit drug production](../licit-drugs/README.md#misp-galaxy).

| Relationship | Meaning |
|---|---|
| `located-in`, `draws-power-from`, `receives-water-from` | Identify each plant’s country, power area and any recorded water district. |
| `manufactures`, `manufactured-by` | Connect each plant to its output and each product to its manufacturer. |
| `uses`, `used-by` | Connect plants to intermediate products and CX02 to its assigned vessel. |
| `supplies`, `supplied-by` | Link chemical plants in both directions. Plants also identify the supplying refinery and local customers. |
| `sends-via`, `receives-via` | Identify outgoing and incoming deliveries at each site. |
| `originates-at`, `delivers-to` | Identify the dispatch and receiving sites for each delivery. |
| `uses-site`, `uses-transport-route` | Link deliveries to terminals and any shared freight corridor. |

[Explore the chemical industry relationships](../../relationships/explorer.html?extension=chemical-industry) · [Read the relationship guide](../../relationships/README.md#chemical-industry)

The map adapts the [Nacre atlas v2](../../geography/README.md#coordinate-reference) under [CC BY 4.0](../../LICENSE).
