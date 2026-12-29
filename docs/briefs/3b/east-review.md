# EAST FRONT: review, round 1
Accepted: overall outline, porch layout, stair, parapets with the gap, niches with figures, orange inner front with two openings, long side walls.
WALLS is finished, so you may now also edit the porch-base part of blender/buildings/base.py (only that part; the main base stays as it is).

Compare with step3b/east-front-porch-stair.jpg and south-east-hall-porch-vimana.jpg:
1. Porch base: our two big smooth triangles left and right are the first thing you see. In the photo there is a richly moulded base here: a stepped foot, a flat course, a thick half-round moulding and a top ledge, stepping back in several planes. Build those courses round the porch base, matching the hall base in base.py. The side stairs keep their collision, but show them as light open steps with a thin iron railing (south) and rough stone steps (north), so the mouldings stay visible behind them.
2. Roof: it looks like a thin metal sheet. In the photo it is thick old stone: a swelling upper curve that turns down into a drooping lip, broad ribs about 0.35 m apart, clearly raised (5-7 cm), and an uneven, broken lower edge about 0.2 m thick.
3. Pillars: heavier, with square blocks, rounded parts and wide brackets, reaching from the porch floor to the roof. Two large ones flank the stair, two slimmer ones stand further back.
4. Parapets and inner front: too bright and too orange. Use the darker weathered plaster or stone material nearest the photo, with dark tops (existing materials in lib/export.py; don't edit that file).
5. Look into the porch from the stair: the way in must read as a dark open doorway into the hall. Your picture shows a pale flat wall with a faint square. Check whether that is a real wall blocking the view, or just the far wall lit by the preview, and say which.
Collision stays exactly identical. Budget: 130,000 triangles in total. Two passes. Report in under 150 words, with EAST2 in the summary line of the SUPERSET_WORKER_DONE block.
