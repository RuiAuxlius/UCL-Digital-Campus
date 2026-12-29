# Main Quadrangle · spatial evidence

**Coordinates** · One scene unit is one metre. With the viewer looking inward from Gower Street, +X is to the right, +Y points through the courtyard and +Z is up. The origin is the inferred midpoint of the front row of columns, at courtyard level. The model has no Ordnance Datum elevation. The plan uses the local architectural axes, with true north pointing upper left.

![Local survey diagram](main_quad_plan.png)

## Reproduction

- Run `python3 survey.py` from this folder to regenerate the JSON layers from the preserved `campus.osm` snapshot, using only the Python standard library. It checks all 5,602 source coordinates for a forward/inverse round trip. The separate `--download-new` option saves a *different* timestamped file for comparison. It does not silently update the model.
- Run `../../.venv/bin/python draw_map.py` for the diagram and `../../.venv/bin/python national_grid.py` for the optional British National Grid cross-check. These use Pillow and pyproj respectively. The pinned dependencies are in the scripts folder.
- `main_quad.json` contains 21 named buildings and overlapping parts, 11 patches mapped as turf, 16 trees, point features and access linework. `campus_context.json` contains 223 surrounding building or green-space polygons and 513 road or path segments. A feature in these files is geographic evidence, not a statement that it has been fully modelled. Subparts and parent footprints overlap by design. Closed polygons omit the duplicated closing point.
- `transform.json` records the WGS84 origin, ground scales, rotation, source link and snapshot hash. Call `survey.local(longitude, latitude)` or `survey.geographic(x, y)`. The local map is a rotated, first-order WGS84 east–north projection with site-specific ellipsoidal metres per degree. The original threshold is OSM way 847530485, point at longitude −0.1336171 and latitude 51.5246916. The front shaft axis is estimated 6.5 m out from the threshold, with a 0.2 m northward centring adjustment. A bearing of 055.7° true straightens the long cloister edges and the gate axis. These are architectural positioning assumptions.
- `national_grid.json` gives an optional EPSG:27700 mapping. Local origin ≈ **E 529571, N 182289**. For small offsets, add the X and Y basis vectors given in that file, each multiplied by the corresponding scene coordinate. The local PROJ operation advertises 2 m accuracy. No OSTN15 survey grid, GNSS control or lidar was used. With 1,599 source nodes within ±120 m of the origin, a geodesic comparison measured maximum **mathematical projection residual** under 0.003 m. This is unrelated to uncertainty in the underlying mapped locations, which can be several metres.

## What the map establishes

| Element | Evidence | Interpretation |
|---|---|---|
| Wilkins, cloisters and portico | OSM 680050665, 847530485, 877709713, 877709715, 863414326 | The longest open court span is about 102 m across. Width at the two convex bays is smaller. West front rises from a stepped, projecting podium. |
| Frontage and depth | OSM 50059489, 50059493, 50059492, 50059498 | Facades lie approximately at X = ±51 m. The inner wing faces on Gower Street's side of the court lie at Y ≈ −48 m. |
| Gate | OSM 90021958, 90021966, 847530474 | Two lodge footprints of about 6 × 6 m. Approximate gate axis at X ≈ −0.4 m, Y ≈ −64.5 m. |
| Observatories | OSM 4960709 and 4960711 | Distinct circular footprints, each approximately 5 m across, around X = ±17 m, Y = −24 m. |
| Turf and planting | OSM 1487825298–1487825308, 11 March 2026 | These polygons follow the reopening. The plotted trees include earlier observations. Some have mapped lime or ginkgo taxa, corrected for spelling in a separate field. Do not infer tree-by-tree post-works verification. |
| Cruciform | OSM 863409196, 27432119, 863409198–202 | The overall site envelope includes low courts. The four-storey wards use the diagonal cross-shaped subpart. |

**Reliability** · The UCL works and naming decisions below are documented (A). The wings’ relative layout, gate arrangement and central axis are corroborated (B). Distances inferred from map coordinates, opening widths, shaft offsets and tree-by-tree placement are estimated (C). Aerial extent beyond the detailed study is indicative (D). No measurements were scaled from the contractor drawing.

## Sources and licence

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The original map extract and its derived geographic database are provided on those terms. The original [map API bounding box](https://api.openstreetmap.org/api/0.6/map?bbox=-0.1360,51.5223,-0.1300,51.5268) may subsequently change. Snapshot checksum is preserved in transform.json. The raw export includes public OSM edit metadata. Avoid presenting contributor usernames as building attribution.
- [UCL 200 construction plan, sheet 1005-G-0060, revision C2](https://www.ucl.ac.uk/estates/sites/estates/files/paving_removal_reinstalment_works_-_physical_legacy_works.pdf) confirms names and orientation. The public drawing's text and map description were available. Direct PDF download was refused, so a scaled CAD overlay was not possible. Temporary construction routes were excluded.
- [UCL project timeline](https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade) dates public reopening to February 2026 and project completion to April 2026. [UCL Estates venue information](https://www.ucl.ac.uk/estates/our-services/room-bookings/wilkins-flexible-spaces/main-quad) documents planted areas, drinking fountains, seating and sloping paths. The model works in a shared near-flat ground datum.
- [UCL Estates on retaining ginkgos](https://www.ucl.ac.uk/news/2025/jun/ucl-estates-responds-community-feedback-gingko-trees) and [UCL on the North-West Wing name, formerly Pearson](https://www.ucl.ac.uk/news/2020/jun/ucl-dename-spaces-named-after-prominent-eugenicists).
