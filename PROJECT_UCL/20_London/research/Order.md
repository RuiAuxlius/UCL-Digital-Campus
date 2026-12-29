# Wilkins, the Corinthian order

The study compares an oblique architectural detail with a contemporary straight-on view. The camera's position matters. The terminal leaves overlap the bell considerably in an upward view. In the same shot the nearer corners of the abacus project beyond the ends of the cornice. Tracing the outer contour as a planar profile exaggerates these differences.

The key photographic study is [Corinthian capital, University College London](https://commons.wikimedia.org/wiki/File:Corinthian_capital,_University_College_London.jpg) by [orangeaurochs](https://www.flickr.com/photos/34905030@N00/5554037834/), 2011, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). The original JPEG is saved for reference as colonnade/order.jpg. The local research details OrderStudyA, OrderStudyB, OrderStudyC and acanthusMiddle are cropped and rescaled. The high-contrast mesh in the 2011 photograph appears to be protective netting. Its continued presence is unconfirmed and the 2026 order is left uncovered. The [April 2026 photograph](https://commons.wikimedia.org/wiki/File:University_College_London_2026-04-27.jpg) helps establish overall proportions and shows repaired stone against the weathered surfaces below. The [UCL exhibition](https://www.ucl.ac.uk/news/sites/news/files/boards1_0.pdf#page=2) and the [Survey of London](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf) document the building and its history. See [Gateway](gateway.md) and [Grove](grove.md) for the position of the camera, front axes and summit. Photographs were used to study the structure. The two clay views on the plate are rendered entirely from model triangles.

## Interpretation

The chosen axial spacing is 2.54 m and the chosen height of an order is 9.15 m. The number of front shafts, the return pair, the fluting and the double crown are visually cross-referenced, grade B. The detailed profiles, scales and carving are estimates, grade C. The image is particularly helpful for four corrections.

* Each flute runs out against a rounded scoop below the neck. The shaft now has stopped flutes with a half-ellipsoid termination and thin fillets. Twenty-four channels are modelled on a turned profile with nine drum courses.
* The central higher leaf is flanked by the two lower leaves. A second bank of stalks carries pierced fans up to the springing of the scrolls. The lamina has two skins joined at the recesses and the outer perimeter. The holes pass through. The offset of the back follows the local curvature.
* The outer and inner pairs of scrolls have a broad hollowed face. The profiles vary independently along the sweep. The square abacus has concave faces, clipped corners, a flower on each face and a stem between the helices.
* The discs visible across the first fascia have a pin and two ranks of petals. At a higher level a run of egg-and-dart uses the same instancing system. Returns use the same spacing as the front, an inference.

All twelve orders reference W01 · Corinthian order. The collection contains separable meshes for the shaft, crown, volutes and upper face. The cut courses and the turned ends are real geometry. The mineral texture and sub-centimetre weathering live in stonework.py. Small differences in the 2011 carving and the occasional replacement of individual parts cannot be extracted from these photographs.

## Checking the silhouette

The [order study](../proofs/detail/Order.jpg) uses an identical lens, depth buffer and hemisphere of light for both designs. The original order has 45,276 faces. The revised one has 221,606 faces. In the selected oblique check 37,817 of 802,884 covered pixels had a reverse-facing visible facet in the initial model, and 359 of 810,970 in the later model. These are diagnostics from the software renderer. Sensitive areas include the very tips of the carvings. They do not measure the building's physical accuracy. All directed edges are paired in the triangulated model and the area check found no degenerate triangles. The separate closed carved solids partly overlap, as is common for a visual mesh. The joined assembly is unsuitable for unprocessed solid printing.

Run inside 20_London with the project environment.

```sh
PY=../../.venv/bin/python
xcrun clang++ -O3 -std=c++17 tools/stone_detail.cpp -o tests/stone_detail
"$PY" tools/order_check.py study0 32 --old --detail
"$PY" tools/order_check.py study5 16 --detail
tests/stone_detail tests/orderBase.dat tests/clayBase.ppm .072 -.252 6.3 1166 1.13 1.752 8.595 45
tests/stone_detail tests/order.dat tests/clayIII.ppm .072 -.252 6.3 1166 1.13 1.752 8.595 45
"$PY" tools/order_plate.py
```

See logs/order_diagnostics.json for the batch counts. For a lit inspection load cameras 1710 to 1714. Camera 1808 is the corresponding dolly in the film.

## The landings

The [front three-quarter photograph](https://commons.wikimedia.org/wiki/File:University_College_London_2026-04-27.jpg) was enlarged around the tablet. [View 007 under the tree](https://neilcott.co.uk/wp-content/uploads/2026/04/007-2048x1365.jpg) is helpful for the turn, while [view 011](https://neilcott.co.uk/wp-content/uploads/2026/04/011-2048x1365.jpg) shows a longer run of the bottom treads. The three lower treads now span the front. The return comprises nine further rises to the half landing, five onto the central landing and sixteen to the portico. A single 165 mm nominal rise is maintained for continuity with the 5.445 m library approach. The slope of the walking camera has a small lead over the hard edge of a step. It has no effect on the masonry.

The horizontal limits of the tablet, the offset joints above and below it, the stop of the moulding, the side returns and the cast-iron boot scrapers have been traced by proportion. The actual courses run behind the rail. The placement of individual seams further from the centreline, stone swaps, chips, the underside of mouldings and the rear of the ironwork have lower confidence. These are geometric interpretations, grade C.

Run `"$PY" tools/landing.py` following compilation of the small geometry renderer. The height checks in logs/return_check.json cover the 300-frame connecting test and 371 sampled steps of the main travelling camera on the approach and return. The smallest measured eye height above the tread was 1.510 m. These checks cover view clearance and camera interpolation only. They provide no information about accessible routing at UCL.
