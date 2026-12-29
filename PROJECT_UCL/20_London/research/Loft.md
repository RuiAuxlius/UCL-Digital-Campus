# Above Gordon Street

The last few seconds of the dolly over the cupola expose a second silhouette at lower left. At frame 792 the ray near 17% across and 95% down the frame reaches the theatre roof, around 98 m from the lens. The foreground landmark is only about 40 m away. They share one coordinate frame.

## Sources

* The [Survey of London UCL monograph, section on p. 253, PDF p. 272](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=272) and its Fig. 169, a 2018 section by Nicholas Hare Architects, establish the sequence of double height stage, overhead flying grid, raised roof vent and adjacent sports hall. The upper silhouettes of plant are separate.
* [Wilkins Terrace, Levitt Bernstein](https://www.levittbernstein.co.uk/project-stories/wilkins-terrace/) is useful for the brickwork and stepped profile visible from the former Physics Yard. A terrace-level view cannot establish the full rooftop layout.
* [EA 1 m composite DSM](https://www.data.gov.uk/dataset/cf3f1137-c12b-44a1-a835-e80fe4a60b92/lidar-composite-dsm-2022-1m) and [OSM outline](https://www.openstreetmap.org/way/383553353). © Environment Agency 2022, contains OS data © Crown copyright and database right, available under the [Open Government Licence 3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). © OpenStreetMap contributors, [ODbL 1.0](https://www.openstreetmap.org/copyright). See the survey manifest for asset URLs and hashes.

## Datum and scope

[Measurement](../survey/loft.py) uses 792 samples at 763 distinct raster cell centres in twelve slightly overlapping patches. The [records](../survey/loft.json) include percentiles in metres ODN. The [mesh check](../tools/loft.py) writes both residual columns to [loft.json](../logs/loft.json). The median for the central strip of the Quad was 26.996 m. This stretch of Gordon Street was 25.166 m. The assembled theatre uses the local Gordon Street pavement as zero, in line with the walkable 19_Campus model. Comparing elevations as if the two floors were at one common real level would introduce a bias of about 1.83 m. The error is retained in the second column for review. Roof height statistics include pipes and parapets.

| Patch | Relative to Gordon St (m) | Model surface (m) |
|---|---:|---:|
| Street block north side | 24.205 | 24.347 |
| Street block south side | 24.278 | 24.333 |
| Central vent | 25.514 | 25.593 |
| Fly tower to north | 24.185 | 24.402 |
| Fly tower to south | 24.200 | 24.402 |
| Lower equipment band | 23.160 | 23.095 |

These are design checks against the same data that informed the model. They are not independent errors against a measured building survey. The section is **A** evidence of layout at its date. The roof steps are **B** cross-references to the composite, the fittings and positions are **C** interpretations. The survey identifies groups, not individual equipment specifications. The exterior has folded louvres, standing joints, flashed returns, segmented rainwater pipes, bed and head joints, coupled rails and supports. It can be examined from camera 1870 or 1873. Existing building operations have not been modelled.

## How to inspect

`python survey/loft.py` refreshes the measurement from the retained EA grids and OSTN15. `python tools/loft.py` checks directed edge closure, non-degenerate triangles and signed volume per disjoint shell. The optional CPU previews use the same mesh and [diagnostic renderer](../tools/stone_detail.cpp). The colour proofs use Blender and the camera numbers above.

