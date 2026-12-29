# Two levels of the Wilkins dining court

The Lower Refectory is below the main floor. The most important change to the model was to cut out the earlier terrain here. From the north cloister one can see across the terrace, turn towards the Jeremy Bentham Room, take the stairs down and enter the occupied lower level. The south light well is modelled below the garden bridge. The route through to Gordon Street continues under the theatre range. This is an architectural interpretation and carries no access advice.

## Ground plan and section

The [Burwell Architects project](https://www.burwellarchitects.com/content-item/lower-refectory-wilkins-building-ucl) includes a furnished plan, a room looking towards the service area and details of the interior. The scale bar on the 2,000 × 1,600 copy of the plan (burwell7 in [source index](terrace/refs.json)) measures approximately 670.8 pixels for 20 m. For a point u right, v down, the first registration has X = (v − 1000) / 33.55 and Y = 27.4 + (u − 530) / 33.55. The existing upper room and stair alignments constrain the fit. The dining bays, free furniture, counter line, queues and shared tables were composed with this registration. Large elements follow the project photography. Contents, upholstery, menus, service props and certain screens are illustrative.

The [Levitt Bernstein section and project account](https://www.levittbernstein.co.uk/project-stories/wilkins-terrace/) explain how the planted podium, covered north return and glazed lower floor are related. In the index levitt17 is a useful elevation, levitt20 the section. The [UCL food programme](https://www.ucl.ac.uk/estates/news/2026/sep/get-know-food-ucl-week-pop-ups-tasting-and-freebies) is useful for programme and period. No claim is made about specific menus or the operation of any concession. See also geometry in the campus OSM extracts, especially ways 680050670, 680050672 and 680050675. The sources guided modelling. No project photograph is texture-mapped into the room.

## Cross-checks

The 2022 Environment Agency composite is a first check on open areas. A surface raster can record a table, tree, sunshade or roof in place of the surrounding paving. One-metre posts cannot resolve curbs and steps reliably. Grade B for the existence and relative placement of the public spaces, grade C for fitted dimensions and furniture. Service spaces and the joins at the outer edges are indicative. The local XY grid, origin and licence are recorded in [CORE.md](../CORE.md).

| Place | Model level relative to Quad, m | EA selected return in m ODN | Model minus return, m |
| --- | ---: | ---: | ---: |
| Main Quad, centre line | 0.000 | 27.003 | 0.000 |
| Terrace | +0.794 | 27.906 | −0.109 |
| Tables down the stairs | −3.474 | 23.596 | −0.067 |
| Lower landing | −3.474 | 23.730 | −0.201 |
| South bridge | +0.704 | 27.671 | +0.036 |
| Garden, lower | +0.704 | 27.614 | +0.093 |
| Garden towards Student Centre | +1.364 | 28.401 | −0.034 |
| Gordon Street | +0.021 | 25.120 | +1.904 |

The large last residual is a deliberate compromise. The streets and routes in the earlier volume use simplified grades. The student entrance includes a stepped transition. Crane positions or accessibility decisions cannot be inferred from this model. The reading at the centre of the Quad and the 27.123 m used near the West Front are independent samples about 0.12 m apart.

From 20_London, reproduce the checks in the project environment.

```sh
PY=../../.venv/bin/python
"$PY" survey/terrace.py
"$PY" tools/diningcheck.py --full
```

See [all eleven samples](../survey/food_levels.json) including the neighbouring ranges. Individual building checks appear in [dining_local.json](../logs/dining_local.json). The local test includes 23 stills, cameras 1600–1622, and nine connections. The campus-wide collision test is recorded separately. The layers are dining_parts, dining_hall, dining_land, dining_servery, dining_terrace and refectory. Keep gallery before refectory and the Student Centre, garden and theatre extensions after it.
