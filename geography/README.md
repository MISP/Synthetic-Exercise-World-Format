# Nacre geographic atlas

The atlas registers country boundaries, capitals, and extension features to the latitude and longitude grid printed on the official Nacre political map. The [GeoJSON](nacre.geojson) covers 407 features across 27 layers. Open the [standalone atlas](atlas.html) in a browser to filter layers, search for a feature, and inspect its coordinates or endpoints. Browsers that require HTTP can load the atlas through `python3 -m http.server --bind 127.0.0.1` from the repository root and open `/geography/atlas.html`.

Point at a location and roll the mouse wheel to zoom in or out around it. Drag anywhere on the map to pan, even while zooming. Click a feature to see its details.

## Official map overlay

Turn on **Official Nacre map** above the atlas to see the [labelled political map](../images/planet_nacre_official_map.png) beneath the interactive features. Adjust **Opacity** to compare borders. At 50% and above the painted names and grid replace the atlas labels and grid. The overlay starts off and loads only when selected.

The map keeps its original 2:1 proportions. The same projection places the interactive features at every opacity. Zoom in on Orinthia to compare its islands with the painted coastline, then turn the overlay off to see the channels between them. **Reset view** fits the full map.

## Country codes

Search for a complete [synthetic country code](../README.md#synthetic-country-codes) to list that country, its capital and features registered there. For example, `XA`, `XAS` and `901` all select Asterin Union. Letter case is ignored. The details panel shows the three codes in alpha-2, alpha-3 and numeric order.

The [JSON lookup](country-codes.json) lists each country's `name`, `uuid`, `alpha2`, `alpha3` and `numeric`. Its UUID matches the country polygon’s `Feature.id` and the base MISP country record. The three code strings live on the polygon in `properties`. Other features inherit them in the viewer through `properties.country`. Offshore features that only name a nearby country have no assigned codes.

## Rotating Nacre

[Watch one rotation of Nacre](../images/planet_nacre_rotation.mp4) (MP4, 16 seconds). The renderer treats the [unlabelled painting](../images/planet_nacre.png) as a 2:1 map covering 360° of longitude and 180° of latitude. It projects the full image onto a sphere. Features appear narrower near the edge as they turn away from the viewer.

To regenerate the video, install Python 3.9 or later, NumPy, Pillow and FFmpeg with the libx264 encoder. Run these commands from the repository root.

```sh
python3 -m pip install numpy Pillow
python3 scripts/rotate_nacre.py --output images/planet_nacre_rotation.mp4
```

For a looping GIF, run `python3 scripts/rotate_nacre.py --output nacre.gif --size 320 --seconds 12 --fps 10`. The default video is 768 × 768 pixels at 24 frames per second. Use `--tilt 0` to keep north upright. The default 10° tilt and the rotation speed are presentation choices.

## Country name pronunciation

The planet [Nacre](pronunciation/nacre.mp3) is pronounced **NAY**-ker /ˈneɪ.kɚ/. In the web guide, select a name to hear its suggested English pronunciation. The clips use a synthetic voice. Stress the syllables in **bold capitals**. For example, stress the middle syllable of nuh-**ROO**-vuh in both Neruva and Neruva Prime.

The **th** in Soreth, Orinthia and Thyros sounds like the **th** in *thin*. The first syllable of Caelum rhymes with *day*. The last column gives the full name in the International Phonetic Alphabet (IPA).

| Country | Say it aloud | IPA |
|---|---|---|
| [Asterin Union](pronunciation/asterin-union.mp3) | **AS**-tuh-rin **YOO**-nyuhn | /ˈæs.tə.ɹɪn ˈjuːn.jən/ |
| [Soreth Dominion](pronunciation/soreth-dominion.mp3) | **SORE**-eth duh-**MIN**-yuhn | /ˈsɔɹ.ɛθ dəˈmɪn.jən/ |
| [Caelum Protectorate](pronunciation/caelum-protectorate.mp3) | **KAY**-luhm pruh-**TEK**-tuh-ruht | /ˈkeɪ.ləm pɹəˈtɛk.tə.ɹət/ |
| [Orinthia](pronunciation/orinthia.mp3) | oh-**RIN**-thee-uh | /oʊˈɹɪn.θi.ə/ |
| [Velkar Republic](pronunciation/velkar-republic.mp3) | **VEL**-kar rih-**PUB**-lik | /ˈvɛl.kɑɹ ɹɪˈpʌb.lɪk/ |
| [Thyros Commonwealth](pronunciation/thyros-commonwealth.mp3) | **THIGH**-ross **KOM**-uhn-welth | /ˈθaɪ.ɹɑs ˈkɑ.mən.wɛlθ/ |
| [Ilyndor](pronunciation/ilyndor.mp3) | ih-**LIN**-dor | /ɪˈlɪn.dɔɹ/ |
| [Neruva Federation](pronunciation/neruva-federation.mp3) | nuh-**ROO**-vuh fed-uh-**RAY**-shuhn | /nəˈɹuː.və ˌfɛd.əˈɹeɪ.ʃən/ |
| [Brinax Collective](pronunciation/brinax-collective.mp3) | **BRIN**-aks kuh-**LEK**-tiv | /ˈbɹɪn.æks kəˈlɛk.tɪv/ |
| [Quenari League](pronunciation/quenari-league.mp3) | kweh-**NAH**-ree **LEEG** | /kwɛˈnɑ.ɹi liːɡ/ |

**Practice call.** In the [ferry exercise](../extensions/transport/README.md#exercise-case--a-ferry-berth-closes), a dispatcher could say “Take the ferry from Orinthia to Brinax, then the coach to Neruva.”

Read it aloud as “Take the ferry from oh-**RIN**-thee-uh to **BRIN**-aks, then the coach to nuh-**ROO**-vuh.”

## Coordinate reference

`nacre-atlas-v2` is a fictional latitude and longitude grid on Nacre. GeoJSON positions use `[longitude, latitude]` in decimal degrees, with east and north positive. Veyra depths are separate properties in kilometres below the local surface. The coordinate convention is familiar to GIS tools. The basemap and positions belong to Nacre.

The [official political map](../images/planet_nacre_official_map.png) defines the grid for this edition. The printed frame sits inside the 1,774 × 887 pixel image. Its 30° intervals vary in width and height. In particular, the band from 60°S to 90°S is much shorter than the band from the equator to 30°S.

The GeoJSON stores these control points in `coordinate_reference.map_grid`. Measure pixels from the top left. Longitude ticks run west to east from 180°W to 180°E. Latitude ticks run north to south from 90°N to 90°S. Interpolate linearly between adjacent ticks on each axis. For example, `[0, 0]` maps to pixel `(945, 481)` and `[75, 45]` falls halfway between the adjacent ticks at `(1289, 258.5)`.

Shared borders use the same vertices on both sides. Where the painting gives no clear political line, the Velkar–Ilyndor boundary follows the mountain ridge and the Neruva–Brinax boundary follows the edge of the delta. Unlabelled outlying islands without a country colour have no assigned jurisdiction. The outlines and site positions are exercise approximations. The decimal precision lets records share a location exactly.

### Migrating from the earlier grid

The [clear atlas](../images/synthetic_exercise_world_clear_map.svg) shows the original schematic layout. The extension maps now use `nacre-atlas-v2`. The earlier `nacre-atlas-v1` grid has different borders and site positions. Join records by `geographic-feature-id` to refresh old coordinates from the new GeoJSON. Update the linked Galaxy collections together. The UUIDs, elevations, depths and relationships are unchanged.

## Elevation

Select a capital in the atlas to see its ground elevation. The ten capital points store `elevation_m` in whole metres above Nacre mean sea level. The values are fictional exercise data. For example, Neruva Prime sits 6 m above sea level in the delta, while Caelum Prime sits at 2,180 m on the plateau. Mount Vireth uses the same reference for its existing `summit_elevation_m` of 2,480 m.

These point values do not define a continuous terrain surface. The globe keeps a spherical outline. A missing elevation means unknown, and the GeoJSON coordinate pairs remain two-dimensional. Veyra depths are measured from local ground level and earthquake depth from the seafloor.

## What the geometries represent

| Feature | Representation |
|---|---|
| Countries and capitals | Country boundaries trace the political map and use the original MISP country UUIDs. Capitals retain their relative positions within the revised countries. Orinthia has seven main islands and three smaller island groups. |
| Ground facilities | A point places each site on the shared grid. Existing markers were registered to the grid, with placements adjusted where needed to fit the named country. Water sources and plants have representative locations near their districts. |
| [Chemical industry](../extensions/chemical-industry/README.md) | Search by plant or delivery ID, cargo, vehicle or vessel name. Select a delivery to visit its endpoints, terminals and shared freight route. Delta Refinery and the transport records link back to the deliveries. |
| [Agriculture and food production](../extensions/agriculture/README.md) | Search by commodity, product or map ID. Select a supplier or recipient in the details to follow a food shipment. Each point represents a facility, including farms whose fields extend beyond the marker. |
| [Licit drug production](../extensions/licit-drugs/README.md) | Each marker represents a producer’s registered office. Select a product recipient or a related case to see its record. |
| [Illicit drug production](../extensions/illicit-drugs/README.md) | Markers locate the offices holding the four case files. Production locations are unknown. Search by case ID, producer, product or finding. |
| [Rare materials](../extensions/rare-materials/README.md) | Search by material or RM number. At Delta Cloud Campus, select **Materials suppliers** and follow either plant back to its mine. Select **Materials sites served** at a utility, terminal or freight route to find the sites that use it. |
| [Microelectronics](../extensions/microelectronics/README.md) | Search by product, operator or foundry process node (7 nm or 12 nm). Follow the supplier and recipient links between plants. Companies and products have separate records without map points. |
| [Arms manufacturers](../extensions/arms-manufacturers/README.md) | Search by owner, operator, facility type or map ID. Each point represents a directory entry. Copperleaf Archive shares its host’s point at Basin Compute Campus. |
| Utility districts and hubs | A point identifies each district's representative anchor. |
| Force liaison points | Each point uses an existing host facility or capital. The service model identifies whether the organization is independent, a component, a reserve, or a civilian authority. |
| Transport and utility routes | LineStrings terminate at registered endpoints. Road and rail routes stay on land. Sea routes include short land connections to their terminals. Data center circuits and feeds show logical handoffs, with the underlying assets identified by UUID. |
| Seismic hazards | LineStrings trace onshore and offshore faults. Points mark monitoring sites, Mount Vireth, and the exercise epicenter. Its depth is measured below the local seafloor. |
| Veyra | Surface coordinates register the three crossings and underground landmarks. Depths remain separate. The Veyra access entry shows the known surface entrances. |
| Satellite footprints | Polygons register the illustrated coverage windows or snapshot. They describe surface visibility. |
| Country flags and petroleum profiles | These records reuse their country's geometry. Community examples, aircraft types, organizations, and logical satellite links retain their existing relationships. |

## Using the Galaxy metadata

Use `meta.geographic-feature-id[0]` to join an extension record to the GeoJSON `Feature.id`. IDs are normally the original record UUID. Country flags and petroleum profiles point to the referenced country UUID instead. Point records also include `meta.latitude` and `meta.longitude` as separate single-value arrays. These fields use `meta.coordinate-reference = ["nacre-atlas-v2"]`.

The local base layer gives upstream country records their geometry through the existing UUIDs. Country and capital names were checked against the pinned cluster. [MISP Galaxy revision `779b780`](https://github.com/MISP/misp-galaxy/blob/779b780a13f67288d9b1a031b064fb140cdacaae/clusters/exercise-world.json)

## Updating the atlas

Edit the GeoJSON and any affected Galaxy metadata together. Run these commands from the repository root to check the geometry, UUIDs, endpoints, and metadata, then refresh the standalone browser copy, country code lookup and extension maps.

```sh
python3 geography/validate.py --write-atlas
python3 geography/validate.py
python3 geography/render_maps.py
python3 geography/render_maps.py --check
```

### Editing extension maps

Each `extensions/*/*-map.svg` is an editable diagram. [The renderer](render_maps.py) updates its geographic elements in place from [the GeoJSON](nacre.geojson). Each `data-panel` uses a uniform scale and an offset on the political map. Insets, overview maps and detailed maps all use the same grid. The orbital network, airspace dividers and supply chain diagrams remain schematic.

- Set `data-feature` to an atlas UUID. Paths follow the feature geometry. Markers use local coordinates around the projected point. For a direct connection between two points, add the destination UUID in `data-to`.
- Place a badge along a line or outline with `data-at` (0 to 1 by projected distance). Use `data-offset="dx dy"` in SVG units for labels. Keep site anchors at their recorded coordinates.
- The renderer rebuilds the children of `data-grid` and `data-overlap` groups. Edit legends, styles and other artwork in the SVG. After regeneration, check the label spacing visually. The `--check` option reports stale maps without rewriting files.

The atlas uses the CC BY 4.0 Nacre artwork and extension diagrams. [License](../LICENSE)
