# PASSAGE: sanctum, painted passage, dance gallery (inside of the main tower)
You know vimana.py. First hand in the lions in porch.py (one last look, no perfection). Then:
1. sanctum.py + the sanctum room: great lingam on its round pedestal with spout, smooth dark polished stone, simple brass/cloth touches only if public descriptions support them, oil-lamp glow surfaces, doorway layers, the pair of large guardians at the sanctum entrance, plain massive walls. The hollow tower above stays as now.
2. Lower passage: move lower_passage() from vimana.py to passage.py: chambers with sills, three large sculptures (`passage_south/west/north` coming from FIGURES; stand-ins until then), wall paintings. Paintings: use photos of the Chola frescoes only if the Commons licence allows reuse, with credit in web/src/credits.ts; elsewhere aged plaster with faint colour, no invented scenes. Tag approximate.
3. Upper gallery: move karanas() to gallery.py: 81 dance panels using `figures.karana(mesh, index, place, h, mat)` from FIGURES (fallback: current stand-in), 27 blank, framing, floor and ceiling.
4. Inside must be readable but moody: say in your report where light is needed (positions, colour, strength); VIEWER adds lamps.
Keep part names and all routes. Budget 160,000 triangles, 97,000 of them the dance panels.
