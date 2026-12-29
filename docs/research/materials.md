# Materials and textures

Checked 29 December 2026. Research only; nothing here is built yet.

## Read this first

- **The temple is warm brown, not grey or orange.** Low sun turns it orange, shade turns it grey-brown. Start from the shade and overcast values below and let the light add the warmth.
- **The best photos for real textures are CC BY, with no share-alike:** the set by xiquinhosilva (CC BY 4.0, May 2026) and the set by Richard Mortel (CC BY 2.0, September 2017). Both allow changes and bundling with credit.
- **The fort wall is not grey granite.** In photos it is dark red-brown pitted block that looks like laterite, with a plastered parapet.
- **"Oiled black" Nandi is really dark grey** with a soft sheen. **"Whitewash" is not what the cloister shows today:** it is cream to ochre plaster with heavy black streaks.
- **Three textures suggested in `media.md` are poor matches** once previewed. `granite_wall` is deeply ridged rough stone. `brick_pavement_03` and `herringbone_brick_02` are modern zigzag concrete pavers. Replacements are below.

## How colours were sampled

I took the median colour of a patch in 960-pixel previews and looked at every patch. Values are sRGB.

**Limits.** These are photo colours, not true surface colours. No photo has a colour chart.

- xiquinhosilva: manual white balance, -0.7 EV, edited in Lightroom, so contrast and warmth are pushed.
- Mortel: auto white balance, late sun. His camera clock is probably wrong: it reads 18:54 in full sunlight.
- Phone photos are processed automatically.
- Suggested base colours are my judgement from these samples. Tune them against photos in the viewer.

## Surfaces at a glance

| Surface | Made of | Sampled colour (condition) | Suggested base | Roughness | Best texture source |
|---|---|---|---|---|---|
| Vimana lower walls | Granite or gneiss | `#786458` shade; `#725744` soft light; `#9b5424` low sun | `#8f735f` | 0.80-0.90 | CC BY: [wall face][x923]; CC0 detail: [rock_surface][rock_surface] |
| Vimana tiers | Granite with carved or plastered detail | `#ac6632`, `#a06e3c`, both low sun | `#9a7a5c` | 0.85-0.95 | CC BY: [tier front][x549]; CC0: [worn_rock_natural_01][worn_rock_natural_01] |
| Inscribed base | Granite | `#b79276`; dark stains to `#513a25` | `#a98a74` | 0.80 | CC BY: [inscription][x818] |
| Hall outer wall | Granite | `#c1844a` low sun; base courses `#a1754e` | `#a08063` | 0.80-0.90 | CC BY: [wall face][x923] |
| Gopuram stone bases | Granite | `#816245` soft; `#d58654` low sun | `#94755c` | 0.85 | CC BY: [outer gate][m9] |
| Gopuram upper tiers | Stucco over masonry | `#8e6f4f` soft; `#a86a46` dusk; `#e2a171` sun | `#b08a6c` | 0.90 | CC BY: [upper tiers][m176]; CC0: [worn_plaster_wall][worn_plaster_wall] |
| Fort wall | Laterite-like block; plaster and brick patches | `#4a3d3b` soft; `#715139` sun; `#544138` | `#5e4538` | 0.95 | CC0: [seaworn_sandstone_brick][seaworn_sandstone_brick], tinted |
| Fort wall, plastered stretches | Plaster over brick | `#90735c` sun | `#8a715f` | 0.90 | CC0: [worn_plaster_wall][worn_plaster_wall] |
| Cloister | Granite pillars, plastered upper wall | `#d5ac7c` sun; `#9b926b` soft, tinted | `#b7a488` | 0.90 | CC BY: [south range][x603]; CC0: [yellow_plaster][yellow_plaster] + streaks |
| Nandi | Gneiss, dressed with oil | `#4c4b48` head; `#515153` flank | `#454441` | 0.35-0.55 | CC BY: [head][m55], [side][mn2] |
| Nandi pavilion | Granite, painted ceiling | beams `#7a5a3e` | `#80644c` | 0.85 | CC BY: [front][mnm] |
| Pavilion ceiling | Paint on plaster | blue `#261d83`; cream `#a19e9a` | use the photo | 0.80 | CC BY: [ceiling][mp] |
| Halls, interior | Granite | `#968b81`, `#7a6c59` | `#857a6e` | 0.60 worn, 0.85 above | CC0: [granite_tile_04][granite_tile_04], [rock_surface][rock_surface] |
| Interior inscribed stone | Granite | `#9c937d` | `#978d7c` | 0.75 | CC0 temple photo: [wall][nagari] |
| Sanctum walls | Stone | not sampled; too dark | `#5c5046` | 0.70 | CC0: [rock_surface][rock_surface] |
| Linga | Dark stone | not sampled | `#1d1c1b` | 0.25-0.40 | Plain material |
| Painted passage | Plaster on hornblende-gneiss | not sampled | none | 0.85 | No clear licence; see below |
| Subrahmanya shrine | Fine-grained granite | `#624e41`, high contrast | `#80705f` | 0.75 | CC0: [rock_surface][rock_surface] |
| Courtyard brick | Terracotta-coloured brick | `#926846` sun; `#715d53` soft; `#564431` | `#835f4b` | 0.85 | CC0: [double_brick_floor][double_brick_floor] |
| Granite path | Large flags | `#838077` soft; `#946d4c` sun, mixed patch | `#878077` | 0.70 | CC0: [stone_pavers][stone_pavers] |
| Finial | Gilded metal, tarnished | `#5f4522`, partly shaded | `#a8803c`, metal | 0.35-0.50 | CC0: [Metal034][Metal034], darkened |
| Flagpole | Polished hammered copper; darker rings and one mid-shaft sleeve; dark bronze cap over a brass-gold box | sunlit `#e09d78` | `#c27f5c`, metal | 0.34 | Plain materials; look-only reference [mast25][mast25], [mast37][mast37] |

## Licence and size of the main sources

### Temple photos that may be changed and bundled

All need credit, a licence link and a note that they were changed.

| Photo | Author, licence | Pixels | Frontal? | Even light? | Use |
|---|---|---|---|---|---|
| [Inscription][x818] | xiquinhosilva, CC BY 4.0 | 3000x1771 | Yes | Good, slight raking light | **Best texture photo found.** Colour, plus letter relief for a normal map |
| [Wall face, pilasters to base][x923] | xiquinhosilva, CC BY 4.0 | 3000x1996 | Nearly | Warm sun, hard shadows under ledges | Block pattern, patch colour, stain layout |
| [Tier front][x549] | xiquinhosilva, CC BY 4.0 | 3000x2170 | Nearly, looking up | Strong sun | Guide and distant texture |
| [Guardians and window][x130] | xiquinhosilva, CC BY 4.0 | 3000x2118 | Nearly | Strong sun | Guide |
| [Guardians and window, shade][m151] | Mortel, CC BY 2.0 | 6000x4000 | Nearly | Good | Best shade colour reference; panels |
| [Story panels][m30] | Mortel, CC BY 2.0 | 6000x4000 | Yes | Good | Panel texture for the gate base |
| [Outer gate, frontal][m9] | Mortel, CC BY 2.0 | 5958x3938 | Yes | Sun, soft shadows | Distant whole-face texture |
| [Outer gate, upper tiers][m176] | Mortel, CC BY 2.0 | 5968x3950 | Yes, looking up | Good, dusk | Upper tiers, distant texture |
| [One full tower face][m127] | Mortel, CC BY 2.0 | 5948x3920 | Yes | Low sun | Distant whole-face texture |
| [Pavilion ceiling][mp] | Mortel, CC BY 2.0 | 5876x3808 | Oblique | Good | Ceiling, after perspective correction |
| [Interior inscribed wall][nagari] | deadrat in, CC0 | 1836x3264 | Nearly | Dim, slightly soft | Interior stone. No credit needed |

- xiquinhosilva's previews have a small name mark at the bottom left. Crop it out, but keep the credit.
- Remove baked light before use: flatten broad brightness changes and paint out cast shadows.
- The page for the inscription photo does not say which wall it shows. Do not repeat it as if it were the real text of every wall. The letters would repeat visibly, and the text would be false.

### Photos that must not become textures without a decision

These are **CC BY-SA**. A texture made from them must be shared under the same licence. Use them only to look at.

- Every fort-wall photo found: [moat side][fort1], [east side][fort2], [south track][fort3].
- [Cloister, February 2025][h619] (Rainer Halama) and the interior hall photos by Vinayaraj.
- [Subrahmanya shrine][sub] (Vengolis).

No source chosen here is non-commercial. Several iNaturalist plant photos are CC BY-NC, so do not bundle them.

### CC0 scans

I read the licence on each Poly Haven item page, and author, tile size and resolution from the site's data. Sizes are the 2K JPG colour, normal and packed maps before compression. For ambientCG I read the item page.

| Asset | Author | Tile | Max | 2K set | Use |
|---|---|---|---|---|---|
| [rock_surface][rock_surface] | Amal Kumar | 2.0 m | 16K | 11.5 MB | Granite grain, all buildings |
| [worn_rock_natural_01][worn_rock_natural_01] | Rob Tuytel, Dimitrios Savva | 2.0 m | 8K | 9.4 MB | Weathered carved tiers |
| [stone_block_wall][stone_block_wall] | Amal Kumar | 2.1 m | 16K | 9.9 MB | Dressed blocks; very dark, so lighten it |
| [granite_tile_04][granite_tile_04] | Amal Kumar | 2.0 m | 8K | 10.9 MB | Interior floors |
| [stone_pavers][stone_pavers] | Amal Kumar | 2.0 m | 16K | 9.1 MB | Granite path |
| [double_brick_floor][double_brick_floor] | Dimitrios Savva | 2.16 m | 8K | 10.7 MB | Courtyard brick |
| [seaworn_sandstone_brick][seaworn_sandstone_brick] | Dimitrios Savva | 1.69 m | 8K | 8.5 MB | Fort wall, tinted red-brown |
| [worn_plaster_wall][worn_plaster_wall] | Dimitrios Savva | 1.8 m | 8K | 7.7 MB | Worn plaster |
| [yellow_plaster][yellow_plaster] | Rob Tuytel | 2.0 m | 8K | 3.8 MB | Cloister plaster |
| [Metal034][Metal034] | ambientCG | procedural | 8K | 8.8 MB | Gold metal |
| [Leaking006][Leaking006] | ambientCG | decal | 8K | 5.1 MB | Water-streak decals |

2K is enough for tiling surfaces. Add a second fine-detail layer near the visitor instead of loading 8K.

## Notes by surface

Block sizes are **approximate**. I judged them from photos against known building heights.

### Vimana and halls

- **Material.** Books and the Archaeological Survey (ASI) guide say granite brought from a distance. [Venkataraman 1985][V] calls the painted passage walls hornblende-gneiss. "Granite" is the common name for this whole group of rock.
- **Blocks.** On the frontal wall photo, courses are about 0.35-0.5 m high and blocks 0.5-1.2 m long. Joints are tight and nearly dry, a few millimetres wide. Sizes vary a lot.
- **Colour varies block by block:** honey, pink-brown and dark grey sit side by side. This matters more than grain. Give each block its own tint.
- **Weathering.** Dark grey-black staining on top edges and under ledges. Dark vertical runs below spouts. Pale patches on the inscription look like old mortar or lichen; I could not tell which.
- **Lower and upper parts.** Lower walls look redder and smoother. The tiers look yellower and rougher in the same photos.
- **Today.** ASI states that stucco is checked and conserved, so repaired areas look cleaner than the cloister.

### Gopurams

- Stone bases match the halls. Upper tiers carry dense stucco figures with rounded, worn edges.
- A brick core under the stucco is **assumed**. No source I opened states it for these two gates.
- They look pinker and more even than the vimana.

### Fort wall

- Rough, pitted, squared block, roughly 0.2-0.25 m high, with wide eroded joints. Some pale replacement stones.
- Upper wall and merlons are plastered, grey to buff, stained black.
- Plants grow from the joints. The foot is eroded, with orange earth showing.
- "Laterite" is my reading of the photos. A search summary mentioned granite and laterite, but I did not confirm its source page.

### Cloister

- Pillars and lower courses are stone. The upper wall, small domes and Nandi figures are plastered.
- **Black streaking is the main feature.** It runs down from every ledge and covers up to about half the parapet in places.
- The south range was cleaner in May 2026 than in February 2025 photos of a similar view. It may have been cleaned, or the light may differ.

### Nandi and pavilion

- One block of gneiss, according to [Somasundaram 1935][S]. Photos show a fine, smooth, dark grey surface with brighter worn high points.
- Oil gives a soft sheen, not a mirror. Vary roughness: lower on the head and hump, higher in folds.
- It often wears cloth and garlands. The iron railing is painted red-brown.
- The ceiling is deep blue with white and gold patterns, set between bare stone beams.

### Sanctum, linga and painted passage

- The one interior photo of the main sanctum is dark and lit by lamps. **Linga colour and gloss are assumed**, not measured.
- Soot near lamps and oil-dark floors are plausible but **assumed**.
- No openly licensed photo of the Chola paintings has a clear rights trail. Use plain plaster with redrawn, labelled interpretations, or leave the walls bare.

### Paving, finial and flagpole

- **Brick:** small, dull red, laid flat, with many worn or replaced areas. It fades to orange-brown dust. The laying pattern is not clear in the previews; check a full-size photo first.
- **Path:** long granite flags in rows, pale grey in soft light, with dusty joints.
- **Finial:** described as gilded by Somasundaram in 1935. In the [2017 close-up][mk] it is dull brown-gold, with a lightning rod beside it.
- **Flagpole:** since a restoration after 2020, polished hammered copper with darker rings, one dark sleeve about mid-shaft, a dark bronze roofed cap over a small brass-gold box at the foot and brass trim below ([photo 25][mast25] and [photo 37][mast37], Yercaud-elango, CC BY 4.0, 24 November 2026). Older photos (September 2017) show it dark. The [Commons "Dwajasthambam" photo][mast] of November 2017, used earlier for a gilded colour, shows a different mast.

## Weathering recipe

1. Tint per block.
2. Fine grain, repeating every 2 m or less.
3. Dark stain on upward faces and under ledges.
4. Vertical streaks below ledges and spouts.
5. Dust: warm tint on the bottom 0.3-0.5 m.
6. Hand wear: smoother and darker on door jambs, steps and pillars up to about 1.6 m.

Items 3 and 4 are visible in photos. Items 5 and 6 are my suggestion.

## Gaps

- No clear, open photo of: the painted passage, the sanctum walls, the hall floors, or a frontal patch of fort wall.
- No CC0 laterite scan was found on Poly Haven or ambientCG.
- New photos taken on site, square-on, in shade and with a grey card, would beat every source here.

[Leaking006]: https://ambientcg.com/view?id=Leaking006
[Metal034]: https://ambientcg.com/view?id=Metal034
[S]: https://archive.org/details/dli.rmrl.010066
[V]: https://archive.org/details/flEe_rajarajesvaram-the-pinnacle-of-chola-art-by-b.-venkata-raman-mudgala-trust-madras
[double_brick_floor]: https://polyhaven.com/a/double_brick_floor
[fort1]: https://commons.wikimedia.org/wiki/File:%E0%AE%A4%E0%AE%9E%E0%AF%8D%E0%AE%9A%E0%AF%88%E0%AE%95%E0%AF%8D_%E0%AE%95%E0%AF%8B%E0%AE%B5%E0%AE%BF%E0%AE%B2%E0%AF%8D_%E0%AE%85%E0%AE%95%E0%AE%B4%E0%AE%BF.jpg
[fort2]: https://commons.wikimedia.org/wiki/File:Sivaganga_Little_Fort_Enclosing_The_Big_Temple.JPG
[fort3]: https://commons.wikimedia.org/wiki/File:Sivaganga_Little_Fort.jpg
[granite_tile_04]: https://polyhaven.com/a/granite_tile_04
[h619]: https://commons.wikimedia.org/wiki/File:Brihadisvara_Temple-Colonnades-WUS02619.jpg
[m127]: https://commons.wikimedia.org/wiki/File:Brihadishwara_Temple,_Dedicated_to_Shiva,_built_by_Rajaraja_I,_completed_in_1010,_Thanjavur_%28127%29_%2837239200530%29.jpg
[m151]: https://commons.wikimedia.org/wiki/File:Brihadishwara_Temple,_Dedicated_to_Shiva,_built_by_Rajaraja_I,_completed_in_1010,_Thanjavur_%28151%29_%2836787300964%29.jpg
[m176]: https://commons.wikimedia.org/wiki/File:Brihadishwara_Temple,_Dedicated_to_Shiva,_built_by_Rajaraja_I,_completed_in_1010,_Thanjavur_%28176%29_%2836828549703%29.jpg
[m30]: https://commons.wikimedia.org/wiki/File:Brihadishwara_Temple,_Dedicated_to_Shiva,_built_by_Rajaraja_I,_completed_in_1010,_Thanjavur_%2830%29_%2836786088694%29.jpg
[m55]: https://commons.wikimedia.org/wiki/File:Brihadishwara_Temple,_Dedicated_to_Shiva,_built_by_Rajaraja_I,_completed_in_1010,_Thanjavur_%2855%29_%2837466109272%29.jpg
[m9]: https://commons.wikimedia.org/wiki/File:Brihadishwara_Temple,_Dedicated_to_Shiva,_built_by_Rajaraja_I,_completed_in_1010,_Thanjavur_%289%29_%2837238100550%29.jpg
[mast]: https://commons.wikimedia.org/wiki/File:Brihadeeswarar_Temple_Dwajasthambam.jpg
[mast25]: https://commons.wikimedia.org/wiki/File:Brihadisvara_Temple-25-thanjavur-india.jpg
[mast37]: https://commons.wikimedia.org/wiki/File:Brihadisvara_Temple-37-thanjavur-india.jpg
[mk]: https://commons.wikimedia.org/wiki/File:1010_CE_Brihadishwara_Shiva_Temple,_a_view_of_kalasa_on_tower,_built_by_Rajaraja_I,_Thanjavur_Tamil_Nadu_India.jpg
[mn2]: https://commons.wikimedia.org/wiki/File:1010_CE_Brihadishwara_Shiva_Temple,_Nandi,_built_by_Rajaraja_I,_Thanjavur_Tamil_Nadu_India_%282%29.jpg
[mnm]: https://commons.wikimedia.org/wiki/File:1010_CE_Brihadishwara_Shiva_Temple,_Nandi_mandapam,_built_by_Rajaraja_I,_Thanjavur_Tamil_Nadu_India.jpg
[mp]: https://commons.wikimedia.org/wiki/File:1010_CE_Brihadishwara_Shiva_Temple,_painting,_built_by_Rajaraja_I,_Thanjavur_Tamil_Nadu_India.jpg
[nagari]: https://commons.wikimedia.org/wiki/File:Nagari_%28devanagari_%29_script_in_Thanjavur_Big_Temple_%2846740334001%29.jpg
[rock_surface]: https://polyhaven.com/a/rock_surface
[seaworn_sandstone_brick]: https://polyhaven.com/a/seaworn_sandstone_brick
[stone_block_wall]: https://polyhaven.com/a/stone_block_wall
[stone_pavers]: https://polyhaven.com/a/stone_pavers
[sub]: https://commons.wikimedia.org/wiki/File:Brihadeeswarar_Temple_3572.jpg
[worn_plaster_wall]: https://polyhaven.com/a/worn_plaster_wall
[worn_rock_natural_01]: https://polyhaven.com/a/worn_rock_natural_01
[x130]: https://commons.wikimedia.org/wiki/File:Brihadeeswara_Temple_-_55471632130.jpg
[x549]: https://commons.wikimedia.org/wiki/File:Brihadeeswara_Temple_-_55471413549.jpg
[x603]: https://commons.wikimedia.org/wiki/File:Brihadeeswara_Temple_-_55471356603.jpg
[x818]: https://commons.wikimedia.org/wiki/File:Brihadeeswara_Temple_-_55471356818.jpg
[x923]: https://commons.wikimedia.org/wiki/File:Brihadeeswara_Temple_-_55471357923.jpg
[yellow_plaster]: https://polyhaven.com/a/yellow_plaster
