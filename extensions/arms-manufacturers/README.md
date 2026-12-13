# Nacre arms manufacturers

Three fictional arms manufacturers operate nine facilities across four countries. At Kiln Row Depot, the owner and operator are different companies. The register keeps both names so that a participant can decide who should receive a lease enquiry or a correction to the site directory.

[![Nacre facility directory with nine numbered sites coloured by operator](arms-manufacturers-map.svg)](arms-manufacturers-map.svg)

## Company register

| Manufacturer | Registered country | Office telephone provider |
|---|---|---|
| Cindrel Industries | Velkar Republic | BasinLink |
| Senvar Industries | Caelum Protectorate | BlueBridge Networks |
| Tavren Manufacturing | Thyros Commonwealth | SteppeWave |

## Facility register

The map uses the numeric part of each ID. Search the [Nacre atlas](../../geography/README.md) by the full ID, facility type or company name. A company search includes sites it owns and sites it operates.

| ID | Facility | Type | Country | Owner | Operator |
|---|---|---|---|---|---|
| AM01 | Flintbank Works | Production plant | Velkar Republic | Cindrel | Cindrel |
| AM02 | Kiln Row Depot | Storage depot | Velkar Republic | Cindrel | Tavren |
| AM03 | Copperleaf Archive | Records office | Velkar Republic | Cindrel | Cindrel |
| AM04 | Cloudstep Laboratory | Research laboratory | Caelum Protectorate | Senvar | Senvar |
| AM05 | Glassfold Works | Production plant | Caelum Protectorate | Senvar | Senvar |
| AM06 | Crossing Training Centre | Training centre | Ilyndor | Senvar | Senvar |
| AM07 | Redgrass Works | Production plant | Thyros Commonwealth | Tavren | Tavren |
| AM08 | Far Meadow Range | Missile test range | Thyros Commonwealth | Tavren | Tavren |
| AM09 | Reedgate Offices | Headquarters | Thyros Commonwealth | Tavren | Tavren |

Copperleaf Archive shares a point with its host, Basin Compute Campus. Each has its own UUID. Crossing Training Centre works with Corridor Technical School on a careers fair in Ilyndor. Senvar remains responsible for the centre.

## Exercise case · Three misdirected letters

A trade directory has used the property owner as the contact for every site. Its editors have also merged the archive with its host and listed the school as the operator of the training centre.

**Participant task.** Route a depot directory correction, a request for a copy of a Cindrel filing and a careers fair invitation. For each letter, record the facility ID, the responsible company and the relationship that supports your choice. Identify the additional recipient for the invitation.

**Facilitator check.** Tavren handles the AM02 correction under its lease. Keep Cindrel as the owner. Send the filing request to Cindrel at AM03 and keep Basin Compute Campus as a separate host. Address the invitation to Senvar at AM06 and copy Corridor Technical School as the event partner.

## MISP Galaxy

Load the [base world](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json) and the linked records from [telecommunications](../telecom/README.md#misp-galaxy), [data centers](../datacenters/README.md#misp-galaxy) and [civil and humanitarian services](../civil-humanitarian/README.md#misp-galaxy). Import the [Galaxy definition](galaxies/exercise-world-arms-manufacturers.json) and [cluster collection](clusters/exercise-world-arms-manufacturers.json) under type `exercise-world-arms-manufacturers`.

| Relationship | Meaning |
|---|---|
| `located-in` | Points to the registered country of a company or the country containing a facility. |
| `owned-by` | Identifies the legal owner of the facility. |
| `operated-by` | Identifies the company that handles site correspondence. |
| `uses-telecom-provider` | Links a manufacturer’s administrative office to its telephone provider. |
| `hosted-at` | Links Copperleaf Archive to Basin Compute Campus. |
| `cooperates-with` | Links Crossing Training Centre to Corridor Technical School. |

Company records use `facility-company` with company type `arms-manufacturer`. Each `manufacturer-facility` record uses its UUID as the geographic feature ID. The register covers administrative roles only.

The map adapts the [original Nacre atlas](../../images/synthetic_exercise_world_clear_map.svg) under [CC BY 4.0](../../LICENSE).
