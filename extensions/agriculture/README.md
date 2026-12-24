# Nacre agriculture and food production

Twelve facilities in five countries grow, process and store food. In Quenari, one apple harvest supplies both a school and a relief store. In Neruva, incoming flour and outgoing rice share a freight terminal. The two shipments use different routes.

[![Nacre map of four supply chains for apples, wheat, rice and leafy greens](agriculture-map.svg)](agriculture-map.svg)

The arrows connect suppliers to recipients. For the actual freight corridors, see the [transport map](../transport/README.md). Search the [Nacre atlas](../../geography/README.md) by product, commodity or full facility ID. Select a supplier or recipient in the details to follow the goods.

## Farms, processors and stores

| ID | Facility | Country | Product | Next stop |
|---|---|---|---|---|
| AG01 | Sunbend Orchards | Quenari League | Apples | Pippin Hall |
| AG02 | Pippin Hall | Quenari League | Graded apples | Orchard Learning Center and Sunvale Fruit Works |
| AG03 | Sunvale Fruit Works | Quenari League | Dried apples | Quenari Relief Store |
| AG04 | Amber Steppe Farm | Thyros Commonwealth | Wheat | Windrow Mill |
| AG05 | Windrow Mill | Thyros Commonwealth | Wheat flour | Tidemark Bakery |
| AG06 | Tidemark Bakery | Neruva Federation | Bread | Riverbank Emergency Shelter |
| AG07 | Reedwater Paddies | Neruva Federation | Paddy rice | Whitebank Rice Mill |
| AG08 | Whitebank Rice Mill | Neruva Federation | Bagged rice | Crossway Grain Store |
| AG09 | Crossway Grain Store | Ilyndor | Bagged rice | Corridor Relief Depot |
| AG10 | Longlight Glasshouses | Soreth Dominion | Spinach | Frostleaf Packing Hall |
| AG11 | Frostleaf Packing Hall | Soreth Dominion | Packed spinach | Aurora Cold Store |
| AG12 | Aurora Cold Store | Soreth Dominion | Packed spinach | North Quay for dispatch |

## Operators and deliveries

Soreth’s three food companies divide the work. DeltaHarbor Networks operates Longlight Glasshouses, DeltaNimbus Networks runs Frostleaf Packing Hall and DeltaBeacon Networks manages Aurora Cold Store. North Quay is the last recorded handoff. The final buyer is unknown.

| Goods | Dispatch | Handoff |
|---|---|---|
| Dried apples | Sunvale Fruit Works | Orchard Market Terminal stages supplies for Quenari Relief Store. |
| Flour | Windrow Mill | Trucks take the Delta Highway (D05) from Steppe Yard to Delta Port. Tidemark Bakery collects the flour. |
| Rice | Whitebank Rice Mill | Trains take the Corridor–Delta Railway (R02) from Delta Port to Corridor Interchange. Crossway Grain Store collects the bags. |
| Spinach | Aurora Cold Store | North Quay receives packed cartons from the cold store. |

Each facility draws power from its country's distribution area. Pippin Hall and Sunvale Fruit Works use Quenari Water District. Tidemark Bakery and Whitebank Rice Mill use Neruva Water District. The register leaves irrigation sources unspecified.

## Exercise case · The missing rice pallets

Whitebank Rice Mill books **12 pallets of 40 bags** for Corridor Relief Depot. Delta Port loads nine pallets on the morning train and holds three for the next departure. Crossway Grain Store counts all nine arriving pallets and sends 300 bags to the depot. The depot confirms receipt. Its dashboard still shows the entire booking as delivered.

**Participant task.** Reconcile the booking in bags at Delta Port, Crossway Grain Store and Corridor Relief Depot. Identify who can confirm each figure. Decide whether the rail delay also affects the bakery’s flour delivery.

**Facilitator check.** The port holds 120 bags. The store received 360 and retains 60. The depot has 300. These three balances account for all 480 bags, with 180 still due to the depot. Match the loading manifest, store ledger and depot receipt before closing the booking. Flour travels by road on D05. A delay on R02 alone gives no reason to mark the flour delivery late.

## MISP Galaxy

Load the [pinned base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) and the linked records from [electricity](../electricity/README.md#misp-galaxy), [water supply](../water-supply/README.md#misp-galaxy), [transport](../transport/README.md#misp-galaxy) and [civil and humanitarian services](../civil-humanitarian/README.md#misp-galaxy). Import the [Galaxy definition](galaxies/exercise-world-agriculture.json) and [cluster collection](clusters/exercise-world-agriculture.json) under type `exercise-world-agriculture`.

Tidemark Bakery uses Basin platinum temperature probes. Sunvale Fruit Works uses Waystone ceramic pump seals. Follow these [equipment purchases](../rare-materials/README.md#misp-galaxy) with `uses` for the component and `supplied-by` for the plant, separately from food deliveries.

| Relationship | Meaning |
|---|---|
| `located-in`, `operated-by` | Reference a base country and, for the three Soreth sites, a base food company. |
| `supplies`, `supplied-by` | Connect the two ends of a food transfer. Within this extension each transfer has both directions. Community recipients have an incoming link only. |
| `draws-power-from`, `receives-water-from` | Identify the local power area and any recorded water district. |
| `stages-supplies-via` | Identifies the terminal handling a consignment. |
| `uses-transport-route` | Links the dispatching mill to its freight route. |

Each `food-production-facility` record shares its UUID with its atlas point. The `commodity` field groups a supply chain and `product` names the goods leaving that site. Shipment quantities belong to the exercise case.

The map adapts the [Nacre atlas v2](../../geography/README.md#coordinate-reference) under [CC BY 4.0](../../LICENSE).
