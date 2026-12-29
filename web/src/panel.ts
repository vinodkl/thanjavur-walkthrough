import { safeHttpUrl, type Highlight } from './tourData.ts';

const STATUS = { documented: 'Documented', debated: 'Debated', legend: 'Legend' };
const CONFIDENCE = {
  measured: 'Confidence: measured. Based on a published or surveyed measurement.',
  derived: 'Confidence: derived. Worked out from other sourced figures.',
  approximate: 'Confidence: approximate. Inferred from limited evidence; treat as an estimate.',
};

/** The reading panel. All tour text goes through textContent, never markup. */
export function createPanel() {
  const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
  const panel = $('panel');
  const close = $<HTMLButtonElement>('panel-close');
  let opener: HTMLElement | null = null;

  const hide = (): boolean => {
    if (panel.hidden) return false;
    const hadFocus = panel.contains(document.activeElement);
    panel.hidden = true;
    if (hadFocus) {
      // The marker that opened the panel may have gone out of view meanwhile.
      if (opener && !opener.hidden) opener.focus();
      else $('view').focus();
    }
    return true;
  };
  close.addEventListener('click', hide);

  return {
    hide,
    show(h: Highlight, from: HTMLElement): void {
      opener = from;
      $('panel-title').textContent = h.title;
      $('panel-status').textContent = STATUS[h.status];
      $('panel-status').dataset.status = h.status;
      $('panel-summary').textContent = h.summary;
      $('panel-body').replaceChildren(
        ...h.body.split(/\n{2,}/).map((text) => {
          const p = document.createElement('p');
          p.textContent = text;
          return p;
        }),
      );
      $('panel-confidence').textContent = CONFIDENCE[h.confidence];
      $('panel-sources-heading').hidden = h.sources.length === 0;
      $('panel-sources').replaceChildren(
        ...h.sources.map((source) => {
          const item = document.createElement('li');
          const url = safeHttpUrl(source.url);
          if (url) {
            const link = document.createElement('a');
            link.href = url;
            link.target = '_blank';
            link.rel = 'noopener noreferrer';
            link.textContent = source.title || url;
            item.append(link);
          } else {
            item.textContent = source.title;
          }
          return item;
        }),
      );
      panel.hidden = false;
      panel.querySelector('.panel-scroll')!.scrollTop = 0;
      close.focus();
    },
  };
}
