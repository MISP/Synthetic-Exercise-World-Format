# Nacre microelectronics and computer manufacturing

Nine companies operate 20 sites across six countries. Follow a blank silicon wafer into a Lumen L4 CPU, a Prism G2 GPU or memory chips. The Lantern W4 workstation and Beacon S4 server share a CPU and motherboard. Only the workstation needs a discrete graphics card.

[![Nacre facility directory showing 20 sites from silicon production to computer assembly](microelectronics-map.svg)](microelectronics-map.svg)

Search the [Nacre atlas](../../geography/README.md) by facility ID, operator, product or process node. Select **Supplied by** or **Supplies** to follow a link. For example, start at ME15 and follow the graphics card back to its GPU, memory and bare board suppliers.

## Silicon and chip production

Ridge Smelter refines quartz into metallurgical silicon. Mesa Purification produces electronic-grade polysilicon. Crest Wafer Works grows single crystals, slices the ingots and polishes the wafers. Three fabs buy those blank wafers.

| ID | Facility | Country | Operator | Output |
|---|---|---|---|---|
| ME01 | Ridge Smelter | Velkar Republic | Shalegate Industries | Ridge silicon |
| ME02 | Mesa Purification | Caelum Protectorate | Mesa Semiconductor | Mesa polysilicon |
| ME03 | Crest Wafer Works | Caelum Protectorate | Mesa Semiconductor | Crest blank wafer |
| ME04 | Soundline Studio | Orinthia | Soundline Design | Lumen L4 CPU layout |
| ME17 | Prism Studio | Orinthia | Soundline Design | Prism G2 GPU layout |
| ME05 | Beacon Mask Shop | Orinthia | Soundline Design | Separate L4 and G2 mask sets |
| ME06 | High Mesa Fab | Caelum Protectorate | Mesa Semiconductor | 7 nm Lumen L4 wafers |
| ME18 | East Mesa Fab | Caelum Protectorate | Mesa Semiconductor | 12 nm Prism G2 wafers |
| ME07 | Gate Probe Hall | Ilyndor | CinderFoundry Group | Screened L4 dies |
| ME08 | Gate Package Works | Ilyndor | CinderFoundry Group | Tested L4 CPUs |
| ME19 | Inlet Package Works | Brinax Collective | Inlet Graphics | Tested G2 GPUs |
| ME09 | Shoal Memory Fab | Neruva Federation | Estuary Memory | DRAM, NAND flash and GDDR6 |

The **7 nm** and **12 nm** labels identify fictional process generations. They describe neither wafer diameter nor a single measured feature. Each logic foundry uses the mask set qualified for its process. Shoal runs separate memory lines whose process generations are unspecified.

[![Lumen and Prism production from design and masks through fabrication, test and final assembly](processor-production.svg)](processor-production.svg)

Gate Probe Hall tests circuits on each wafer and separates the passing dies. Gate Package Works packages and tests those dies before releasing CPUs. Inlet Package Works performs both stages for the GPU. Inlet Card Works then combines a tested GPU, graphics memory and a printed circuit board to make a complete card.

## Components and computer manufacturers

| ID | Facility | Country | Operator | Output |
|---|---|---|---|---|
| ME10 | Strand Assembly | Neruva Federation | Estuary Memory | Shore 16 GB DIMMs and Strand 1 TB SSDs |
| ME11 | Reef Circuits | Brinax Collective | Tideglass Circuits | Bare R4 and G2 boards |
| ME12 | Corridor Board Works | Ilyndor | CinderFoundry Group | Reef R4 mainboards |
| ME20 | Inlet Card Works | Brinax Collective | Inlet Graphics | Prism G2 graphics cards |
| ME13 | Arbor Power Works | Velkar Republic | Shalegate Industries | Arbor P4 power supplies |
| ME14 | Arbor Metalworks | Velkar Republic | Shalegate Industries | Arbor T4 cases |
| ME15 | Lantern Systems | Ilyndor | CinderHarbor Group | Lantern W4 workstations |
| ME16 | Beacon Systems | Ilyndor | CinderLattice Group | Beacon S4 tower servers |

Strand builds memory modules (DIMMs) from DRAM and solid-state drives (SSDs) from NAND flash. Shoal sends GDDR6 directly to Inlet Card Works. Each computer plant installs one Reef R4 mainboard, one Arbor P4 supply and one Arbor T4 case, then tests the finished system.

| Per computer | Lantern W4 | Beacon S4 |
|---|---|---|
| Lumen L4 CPU | 1 | 1 |
| Shore 16 GB DIMMs | 2 (32 GB) | 4 (64 GB) |
| Strand 1 TB SSDs | 1 | 2 |
| Prism G2 graphics card | 1 | 0 |
| Customer | Corridor Technical School | Corridor Exchange Hall |

The [vulnerability register](../../relationships/vulnerabilities.html) identifies six of these products by UUID. Check the [hardware advisories](../vulnerabilities/README.md) for affected revisions before deciding which deliveries need review.

## Freight and utilities

| Freight | Route | Handoff |
|---|---|---|
| Ridge silicon | D02 · Plateau Highway | Basin Junction to Plateau Terminal |
| Memory modules and drives | R02 · Corridor–Delta Railway | Delta Port to Corridor Interchange |
| Bare R4 boards and finished graphics cards | R03 · Brinax Freight Line | Coast Terminal to Corridor Interchange |
| Power supplies and cases | R01 · Basin Main Line | Basin Junction to Corridor Interchange |

Each facility links to its local electricity distribution area. Water links cover silicon purification, wafer production, photomasks, the three fabs and bare board production. The design offices, logic foundries, memory fab and computer plants also reference their telecom providers. Other deliveries have a supplier and recipient without a specified route.

## Exercise case · What can ship on Friday?

Corridor Technical School orders **80 workstations**. Corridor Exchange Hall orders **30 servers** and has priority. The two plants share a stock of 110 tested CPUs, 280 DIMMs, 140 SSDs and 64 finished graphics cards. They have enough mainboards, cases and power supplies. Inlet also reports 20 packaged GPUs awaiting final test.

**Participant task.** Allocate parts to the servers first. How many workstations can ship, which parts remain and what should the school be told? Identify the next two sites that must release goods before the order can close.

**Facilitator check.** Reserve 30 CPUs, 120 DIMMs and 60 SSDs for the servers. The school can receive 64 workstations. The plants retain 16 CPUs, 32 DIMMs and 16 SSDs, enough to finish the remaining 16 workstations once 16 more cards arrive. ME19 must release tested GPUs and ME20 must assemble and test the cards. Confirm the card delivery before promising a date.

## MISP Galaxy

Load the [pinned base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json), including Ilyndor’s three manufacturing companies. Load [electricity](../electricity/README.md#misp-galaxy), [water supply](../water-supply/README.md#misp-galaxy), [telecommunications](../telecom/README.md#misp-galaxy), [transport](../transport/README.md#misp-galaxy), [civil and humanitarian services](../civil-humanitarian/README.md#misp-galaxy) and [data centers](../datacenters/README.md#misp-galaxy). Import the [Galaxy definition](galaxies/exercise-world-microelectronics.json) and [cluster collection](clusters/exercise-world-microelectronics.json) under type `exercise-world-microelectronics`.

Corridor Board Works, Inlet Card Works and Arbor Power Works buy Gatepass tantalum capacitors. Follow `uses` to the capacitors and `supplied-by` to Gatepass Capacitor Works in the [tantalum supply chain](../rare-materials/README.md#misp-galaxy).

The collection adds six companies, 20 facilities and 25 products including two designs. Only facilities have atlas points. Each point uses the facility UUID. Open the [microelectronics chart](../../relationships/explorer.html?extension=microelectronics), select **Internal** and search for a model name to inspect its components.

| Relationship | Meaning |
|---|---|
| `located-in`, `operated-by` | Identify the country of a site or company and the operator of a facility. |
| `developer-of`, `based-on` | Link a design office to a layout and each mask set to its own layout. |
| `manufactures`, `manufactured-by` | Connect a plant and a physical output in both directions. |
| `uses`, `used-by` | Connect a site and each input product in both directions. |
| `contains` | Identifies a physical component of a product. For example, the card contains a GPU. |
| `supplies`, `supplied-by` | Link internal suppliers and recipients in both directions. The school and data center each receive one incoming link. |
| `stages-supplies-via`, `uses-transport-route` | Identify a terminal and the dispatching site's freight route. |
| `draws-power-from`, `receives-water-from`, `uses-telecom-provider` | Identify local utility and telecom providers. |

The two logic fabs and their process-specific products carry `process-node-nm`. The two computer records carry `cpu-count`, `memory-module-count`, `drive-count` and `graphics-card-count`. Each component type has one link regardless of quantity. The stock figures apply only to the exercise.

The map adapts the [Nacre atlas v2](../../geography/README.md#coordinate-reference) under [CC BY 4.0](../../LICENSE).
