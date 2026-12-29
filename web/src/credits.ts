export interface Credit {
  title: string;
  author: string;
  licence: string;
  link: string;
  licenceLink: string;
  /** How the work was used or altered. */
  changes: string;
}

export const CREDITS: Credit[] = [
  {
    title: 'Carved inscription (photo)',
    author: 'xiquinhosilva',
    licence: 'CC BY 4.0',
    link: 'https://commons.wikimedia.org/wiki/File:Brihadeeswara_Temple_-_55471356818.jpg',
    licenceLink: 'https://creativecommons.org/licenses/by/4.0/',
    changes: 'Letter grooves cut out and reshuffled as representative lettering on the base; not a transcription.',
  },
  {
    title: 'Map data',
    author: 'OpenStreetMap contributors',
    licence: 'ODbL',
    link: 'https://www.openstreetmap.org/copyright',
    licenceLink: 'https://opendatacommons.org/licenses/odbl/',
    changes: 'Used for building and site positions.',
  },
  {
    title: 'Nandi pavilion ceiling (photo)',
    author: 'Richard Mortel',
    licence: 'CC BY 2.0',
    link: 'https://commons.wikimedia.org/wiki/File:1010_CE_Brihadishwara_Shiva_Temple,_painting,_built_by_Rajaraja_I,_Thanjavur_Tamil_Nadu_India.jpg',
    licenceLink: 'https://creativecommons.org/licenses/by/2.0/',
    changes: 'Perspective corrected, lighting evened, missing half completed by mirroring.',
  },
  {
    title: 'Rock surface (texture scan)',
    author: 'Amal Kumar / Poly Haven',
    licence: 'CC0 1.0',
    link: 'https://polyhaven.com/a/rock_surface',
    licenceLink: 'https://creativecommons.org/publicdomain/zero/1.0/',
    changes: 'Reduced to 1K, colour neutralised and tinted for granite and other stone.',
  },
  {
    title: 'Double brick floor (texture scan)',
    author: 'Dimitrios Savva / Poly Haven',
    licence: 'CC0 1.0',
    link: 'https://polyhaven.com/a/double_brick_floor',
    licenceLink: 'https://creativecommons.org/publicdomain/zero/1.0/',
    changes: 'Reduced to 1K, colour neutralised and tinted for the courtyard brick.',
  },
  {
    title: 'Stone pavers (texture scan)',
    author: 'Amal Kumar / Poly Haven',
    licence: 'CC0 1.0',
    link: 'https://polyhaven.com/a/stone_pavers',
    licenceLink: 'https://creativecommons.org/publicdomain/zero/1.0/',
    changes: 'Reduced to 1K, colour neutralised and tinted for the stone paths.',
  },
  {
    title: 'Yellow plaster (texture scan)',
    author: 'Rob Tuytel / Poly Haven',
    licence: 'CC0 1.0',
    link: 'https://polyhaven.com/a/yellow_plaster',
    licenceLink: 'https://creativecommons.org/publicdomain/zero/1.0/',
    changes: 'Reduced to 1K, colour neutralised and tinted for stucco and plaster.',
  },
  {
    title: 'Chola mural panels in the lower passage (photos)',
    author: 'Rainer Halama',
    licence: 'CC0 1.0',
    link: 'https://commons.wikimedia.org/wiki/File:Brihadisvara_Temple-Museum-Chola_frescos-Tripurantaka-WUS-02680.jpg',
    licenceLink: 'https://creativecommons.org/publicdomain/zero/1.0/',
    changes: 'Cropped, softened, colour cast corrected and faded into plaster; placed for illustration, original places not shown.',
  },
];

/** Shown under the list: how far to trust what you see, and what was made here. */
export const CREDITS_NOTES: [heading: string, text: string][] = [
  [
    'What is measured',
    'The main dimensions of the tower, halls and courts come from published figures, and the positions of buildings and walls from OpenStreetMap.',
  ],
  [
    'What is guessed',
    'Most heights and details are estimated from photographs. Interiors that cannot be photographed, the upper passages, the lamps, the trees and everything no photo shows are approximate. This is a likeness, not a survey.',
  ],
  [
    'Carvings',
    'The Nandi, the guardians, the dancers and other figures are interpretations made for this walkthrough from photos, not scans. The inscription lettering is representative and cannot be read as a text.',
  ],
  [
    'Sound, leaves and worn surfaces',
    'Wind, birds, bell, room echo and footsteps are synthesised in code; no recordings are used. Leaf pictures, plain painted-wall texture and stone staining were also made in code for this project.',
  ],
  ['Software', 'Blender; Three.js, three-mesh-bvh and meshoptimizer (MIT licence).'],
];

function anchor(text: string, href: string): HTMLAnchorElement {
  const a = document.createElement('a');
  a.href = href;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  a.textContent = text;
  return a;
}

/** The Credits panel and its button. `opening` closes whatever else occupies that corner. */
export function createCredits(opening: () => void) {
  const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
  const panel = $('credits');
  const toggle = $<HTMLButtonElement>('credits-toggle');

  $('credits-list').replaceChildren(
    ...CREDITS.map((credit) => {
      const item = document.createElement('li');
      const changes = document.createElement('p');
      changes.textContent = `Changes: ${credit.changes}`;
      item.append(anchor(credit.title, credit.link), `, ${credit.author}. `, anchor(credit.licence, credit.licenceLink), changes);
      return item;
    }),
  );
  $('credits-note').replaceChildren(
    ...CREDITS_NOTES.map(([heading, text]) => {
      const paragraph = document.createElement('p');
      const lead = document.createElement('strong');
      lead.textContent = `${heading}. `;
      paragraph.append(lead, text);
      return paragraph;
    }),
  );

  /** Returns false if it was not open. */
  const hide = (): boolean => {
    if (panel.hidden) return false;
    const hadFocus = panel.contains(document.activeElement);
    panel.hidden = true;
    toggle.setAttribute('aria-expanded', 'false');
    if (hadFocus) toggle.focus();
    return true;
  };
  toggle.addEventListener('click', () => {
    if (hide()) return;
    opening();
    panel.hidden = false;
    toggle.setAttribute('aria-expanded', 'true');
    $('credits-close').focus();
  });
  $('credits-close').addEventListener('click', hide);

  return { hide };
}
