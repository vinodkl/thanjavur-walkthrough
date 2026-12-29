# Assembly trial findings (29 Dec 2026, about 17:00 IST). Stopped early on a usage limit.

Scratch: /private/tmp/claude-501/s/752084970177/scratchpad/final/assembly/
- snap/ = copy of blender/, web/, docs/ taken 16:54. full/ = its full build (compressed). temple-raw.glb = uncompressed.
- check.log, build.log, shots/v01-gate-approach.png. web/public was not touched by this trial.

## Build
- Full build passes (30 s): 545 objects, 1,592,792 triangles. temple.glb 123.9 MB raw, 31.5 MB compressed (VIEWER target: under 25 MB). collision.glb 0.99 MB.

## By owner
- SHRINES: amman-shrine has 292 small pieces touching nothing that reaches the ground (first at x 103, y 34.5, z 10.8); subrahmanya-shrine has 4 (x -37.3, y 46.5, z 14). Bounding-box test, not confirmed by eye.
- SHRINES: exporter says meshes amman-shrine, chandikeshvara-shrine, subrahmanya-shrine are "not valid".
- PASSAGE / tower owner: same warning for vimana-niches-upper and vimana-tower-shrines (seen since 3b, no visible fault then).
- check_highlights.py: hard checks pass. nandi-growing is inside nandi--col and hidden from its stop (nudge in highlight_positions.json, ASSEMBLY). four-hundred-dancers and master-carpenter are behind enclosure-wall--col from the cloister stop (CLOISTER moved the wall, or move the dots).

## check.py dimension FAILs (14). check.py NOT edited.
Verdicts below are provisional: judged from the numbers, not traced to the building code.
| Check | Model / expected (m) | Provisional verdict |
|---|---|---|
| vimana wall width E-W, N-S | 25.956 / 24.360 | expectation stale (approved 3b wall projections) |
| upapitha width | 29.910 / 30.170 | expectation stale (approved 3b base) |
| adhishthana width | 25.133 / 26.210 | expectation stale (approved 3b base) |
| hall base width at x 20, 45, 66 | 26.333 / 26.210 | expectation stale (12 cm, 3b mouldings) |
| base under hall west end, 6 samples | 18.960 / 19.300 | expectation stale (3b base); confirm no gap there |
| enclosure length E-W | 240.990 / 240.790 | unknown, 20 cm; ask CLOISTER whether a new moulding was intended |

## Not done
Guided tour run, walking the route, fades/jams/clips, the 40 dots by eye, contact sheet of 12 views, frame times, load time, flicker, gate and outer-wall gaps, materials, hall exterior.
