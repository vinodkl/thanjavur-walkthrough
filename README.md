# Thanjavur walkthrough

A first-person walk through the Brihadeeswarar temple in Thanjavur, in the web browser.

**This is a likeness, not a survey.** The main dimensions come from published figures and the positions of
buildings and walls from OpenStreetMap. Most heights and details are estimated from photographs. Places that
cannot be photographed, the upper passages, the lamps and the trees are approximate. The carvings are
interpretations, and the inscription lettering cannot be read as a text.

**Visit:** https://vinodkl.github.io/thanjavur-walkthrough/

## Run it on your computer

You need [Node.js](https://nodejs.org/) 22.12 or newer.

```sh
git clone https://github.com/vinodkl/thanjavur-walkthrough.git
cd thanjavur-walkthrough/web
npm ci
npm run dev
```

Open the address that it prints. More detail for developers is in [web/README.md](web/README.md).

## How to walk

Press **Begin** when loading ends.

| | Trackpad | Phone or tablet |
| --- | --- | --- |
| Walk | two fingers up or down | joystick under the left thumb |
| Look around | click and drag | drag anywhere else |
| Turn | two fingers sideways | drag sideways |
| Look closer | pinch | pinch |
| Read about a place | click a glowing dot | tap a glowing dot |
| Guided tour | the Tour button | the Tour button |

With a keyboard: W/S or up/down walk, A/D step sideways, left/right arrows turn, Shift walks faster,
`[` and `]` change the walking speed, Escape closes a panel.

## Sources and credits

The **Credits** button inside the walk shows the same list and how each work was changed.
Research notes are in [docs/research](docs/research).

| Work | Author | Licence |
| --- | --- | --- |
| [Carved inscription (photo)](https://commons.wikimedia.org/wiki/File:Brihadeeswara_Temple_-_55471356818.jpg) | xiquinhosilva | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Nandi pavilion ceiling (photo)](https://commons.wikimedia.org/wiki/File:1010_CE_Brihadishwara_Shiva_Temple,_painting,_built_by_Rajaraja_I,_Thanjavur_Tamil_Nadu_India.jpg) | Richard Mortel | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| [Chola mural panels (photos)](https://commons.wikimedia.org/wiki/File:Brihadisvara_Temple-Museum-Chola_frescos-Tripurantaka-WUS-02680.jpg) | Rainer Halama | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [Map data](https://www.openstreetmap.org/copyright) | OpenStreetMap contributors | [ODbL](https://opendatacommons.org/licenses/odbl/) |
| [Rock surface (texture scan)](https://polyhaven.com/a/rock_surface) | Amal Kumar / Poly Haven | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [Double brick floor (texture scan)](https://polyhaven.com/a/double_brick_floor) | Dimitrios Savva / Poly Haven | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [Stone pavers (texture scan)](https://polyhaven.com/a/stone_pavers) | Amal Kumar / Poly Haven | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [Yellow plaster (texture scan)](https://polyhaven.com/a/yellow_plaster) | Rob Tuytel / Poly Haven | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |

Sounds, leaf pictures, painted-wall texture and stone staining were made in code; no recordings are used.
Software: Blender, Three.js, three-mesh-bvh and meshoptimizer.
