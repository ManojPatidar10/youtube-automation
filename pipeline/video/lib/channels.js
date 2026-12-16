'use strict';
/* Channel brands: meta.channel "ch1".."ch4" -> fonts, colours, texture, caption style, defaults.

   Source of truth is each channel's brand folder (channels/chN/brand/ at the repository root;
   set STUDIO_CHANNELS to point somewhere else):
     theme.json  "theme" (colour keys), "data_colours", "functional_colours", "fonts.css_vars",
                 "scene_rules" / "scene_bg_default", "avoid_bg"
     fonts/      every *.woff2 is turned into @font-face rules (family, weight and subset are
                 read from the fontsource file name)
   The PROFILE table below holds only what brand.md says in prose and theme.json does not
   carry as a key (texture, which font plays which role, caption look, extra ink colours).
   theme.json always wins over PROFILE, and storyboard meta.theme wins over both.           */
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
// pipeline/video -> repository root -> channels/
const CHANNELS_DIR = process.env.STUDIO_CHANNELS || path.resolve(ROOT, '..', '..', 'channels');

const RANGES = {
  latin: 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD',
  'latin-ext': 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF',
  devanagari: 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+20F0,U+25CC,U+A830-A839,U+A8E0-A8FF,U+11B00-11B09',
  greek: 'U+0370-0377,U+037A-037F,U+0384-038A,U+038C,U+038E-03A1,U+03A3-03FF',
};
const FAMILY = { martel: 'Martel', hind: 'Hind', poppins: 'Poppins', kalam: 'Kalam', 'ibm-plex-sans': 'IBM Plex Sans',
  'jetbrains-mono': 'JetBrains Mono', 'anek-latin': 'Anek', 'anek-devanagari': 'Anek' };

/** fontsource file name -> face. "hind-devanagari-600-normal.woff2", "anek-latin-latin-standard-normal.woff2",
    "jetbrains-mono-latin-wght-normal.woff2" */
function parseFontFile(file) {
  const m = /^(.+?)-(latin-ext|latin|devanagari|greek)-(\d{3}|wght|standard|wdth)-(normal|italic)\.woff2$/.exec(file);
  if (!m) return null;
  const key = m[1];
  const family = FAMILY[key] || key.split('-').map(w => w[0].toUpperCase() + w.slice(1)).join(' ');
  const variable = !/^\d+$/.test(m[3]);
  return { family, subset: m[2], weight: variable ? '100 900' : m[3], stretch: m[3] === 'standard' ? '75% 125%' : null, style: m[4], file, variable };
}

const PROFILE = {
  ch1: {
    // the ledger: Martel headings and figures, Hind body; ruled paper with a double green margin rule
    roles: { display: '"Martel", "Anek", serif', font: '"Hind", "Anek", sans-serif', mono: '"Hind", "Anek", sans-serif', hand: '"Hind", "Anek", sans-serif', num: '"Martel", "Anek", serif' },
    texture: 'ledger',
    vars: { rule: '#D3C9B1', stamp: '#1E5B43', 'stamp-ink': '#7DB89A', 'series-paper': '#5E5A50', 'series-ink': '#B9B3A3', 'hi-paper': '#1E5B43', 'hi-ink': '#7DB89A', 'context': '#D3C9B1', fail: '#1E211F', pen: '#1E5B43' },
    displayStyle: { weight: 800, lh: 1.32, nolatinLh: 1.38, track: '0', wdth: 'normal' },
    monoStyle: { weight: 600, track: '0.04em', transform: 'none' },
    captions: { bg: 'var(--ink)', fg: 'var(--paper)', font: 'var(--font)', weight: 600, radius: '4px', size: '40px', border: '0 0 0 6px var(--hl-ink)' },
    wipe: 'var(--accent-2)',
  },
  ch2: {
    // the survey sheet: Poppins everywhere, fine dot grid, teal series, vermilion for the one value
    roles: { display: '"Poppins", "Anek", sans-serif', font: '"Poppins", "Anek", sans-serif', mono: '"Poppins", "Anek", sans-serif', hand: '"Poppins", "Anek", sans-serif', num: '"Poppins", "Anek", sans-serif' },
    texture: 'dotgrid',
    vars: { rule: '#C9BA98', 'series-paper': '#0E6B6B', 'series-ink': '#4FB3A9', 'hi-paper': '#D8432A', 'hi-ink': '#D8432A', context: '#9FB9B4', stamp: '#0E6B6B', 'stamp-ink': '#4FB3A9', fail: '#D8432A', pen: '#0E6B6B' },
    displayStyle: { weight: 700, lh: 1.1, nolatinLh: 1.42, track: '-0.01em', wdth: 'normal' },
    monoStyle: { weight: 500, track: '0.06em', transform: 'none' },
    captions: { bg: 'var(--ink)', fg: 'var(--paper)', font: 'var(--font)', weight: 500, radius: '6px', size: '38px', border: 'none' },
    wipe: 'var(--ok)',
  },
  ch3: {
    // the answer sheet: Anek type, Kalam handwriting in ball-pen blue, red examiner marks
    roles: { display: '"Anek", sans-serif', font: '"Anek", sans-serif', mono: '"Anek", sans-serif', hand: '"Kalam", "Anek", sans-serif', num: '"Anek", sans-serif' },
    texture: 'ruled',
    vars: { rule: '#D3E1F0', pen: '#24408F', 'series-paper': '#3B4B7E', 'series-ink': '#AEB8D6', 'hi-paper': '#C8102E', 'hi-ink': '#E0394F', context: '#D3E1F0', stamp: '#C8102E', 'stamp-ink': '#E0394F', fail: '#C8102E' },
    displayStyle: { weight: 800, lh: 0.98, nolatinLh: 1.22, track: '-0.01em', wdth: '"wdth" 82' },
    monoStyle: { weight: 600, track: '0.08em', transform: 'uppercase' },
    captions: { bg: 'var(--ink)', fg: '#FFFFFF', font: 'var(--font)', weight: 600, radius: '10px', size: '40px', border: 'none' },
    wipe: 'var(--accent)',
  },
  ch4: {
    // the lab notebook: IBM Plex Sans, JetBrains Mono labels, millimetre grid, terminal panels
    roles: { display: '"IBM Plex Sans", "Anek", sans-serif', font: '"IBM Plex Sans", "Anek", sans-serif', mono: '"JetBrains Mono", "StudioSym", "Anek", monospace', hand: '"JetBrains Mono", "Anek", monospace', num: '"JetBrains Mono", "Anek", monospace' },
    texture: 'mmgrid',
    vars: { rule: 'color-mix(in srgb, var(--accent) 16%, transparent)', 'series-paper': '#4B5B58', 'series-ink': '#8A9C99', 'hi-paper': '#077A5A', 'hi-ink': '#2BF0B4', context: '#22302F', stamp: '#077A5A', 'stamp-ink': '#2BF0B4', pen: '#2BF0B4' },
    displayStyle: { weight: 700, lh: 1.04, nolatinLh: 1.24, track: '-0.015em', wdth: 'normal' },
    monoStyle: { weight: 500, track: '0.02em', transform: 'none' },
    captions: { bg: 'var(--ink-2)', fg: 'var(--paper)', font: 'var(--font)', weight: 500, radius: '2px', size: '38px', border: '0 0 0 2px var(--ink-3)' },
    wipe: 'var(--accent)',
  },
};

function loadChannel(id) {
  if (!id) return null;
  if (!/^ch\d+$/.test(id)) throw new Error(`meta.channel must look like "ch1", got "${id}"`);
  const brandDir = path.join(CHANNELS_DIR, id, 'brand');
  const themeFile = path.join(brandDir, 'theme.json');
  if (!fs.existsSync(themeFile)) throw new Error(`Channel ${id}: ${themeFile} not found`);
  const tj = JSON.parse(fs.readFileSync(themeFile, 'utf8'));
  const prof = PROFILE[id] || PROFILE.ch1;

  // ---- fonts: every woff2 in brand/fonts ----
  const fontDir = path.join(brandDir, 'fonts');
  // Anek ships with the renderer already (same files); a second set of Anek faces with other
  // descriptors would split the family, so a channel's copy is skipped.
  const faces = fs.existsSync(fontDir) ? fs.readdirSync(fontDir).sort().map(parseFontFile).filter(f => f && f.family !== 'Anek') : [];
  const families = {};
  faces.forEach(f => { (families[f.family] = families[f.family] || new Set()).add(f.variable ? 'var' : f.weight); });
  const css = faces.map(f => `@font-face{font-family:"${f.family}";font-style:${f.style};font-weight:${f.weight};${f.stretch ? `font-stretch:${f.stretch};` : ''}font-display:block;src:url(/channels/${id}/brand/fonts/${f.file}) format("woff2");unicode-range:${RANGES[f.subset]};}`).join('\n');

  // ---- roles: profile, then theme.json fonts.css_vars ----
  const roles = { ...prof.roles };
  const cv = (tj.fonts && tj.fonts.css_vars) || {};
  if (cv.font) roles.font = cv.font;
  if (cv.display_font) roles.display = cv.display_font;
  if (cv.mono) roles.mono = cv.mono;
  if (cv.hand) roles.hand = cv.hand;
  // every stack ends in the renderer's own Anek (Devanagari) and symbol faces, never a system font
  const tail = s => s.replace(/,\s*(serif|sans-serif|monospace)\s*$/, '') + ', "Anek", "StudioSym", sans-serif';
  for (const k in roles) roles[k] = tail(roles[k]);

  // ---- colours: profile extras, then theme.json ----
  const vars = { ...prof.vars };
  Object.assign(vars, tj.theme || {});
  const dc = tj.data_colours || {};
  if (dc.series_main) { vars['series-paper'] = dc.series_main; }
  if (dc.series_highlight) { vars['hi-paper'] = dc.series_highlight; vars['hi-ink'] = dc.series_highlight; }
  if (dc.series_context) vars.context = dc.series_context;
  if (dc.dot_grid) vars.rule = dc.dot_grid;
  if (dc.axis_and_ticks) vars.axis = dc.axis_and_ticks;
  const fc = tj.functional_colours || {};
  if (fc.fail) vars.fail = fc.fail;
  vars.font = roles.font; vars.display = roles.display; vars.mono = roles.mono; vars.hand = roles.hand; vars.num = roles.num;
  const d = prof.displayStyle, m = prof.monoStyle, c = prof.captions;
  Object.assign(vars, { 'display-weight': String(d.weight), 'display-lh': String(d.lh), 'display-lh-nolatin': String(d.nolatinLh), 'display-track': d.track, 'display-wdth': d.wdth,
    'mono-weight': String(m.weight), 'mono-track': m.track, 'mono-transform': m.transform,
    'cap-bg': c.bg, 'cap-fg': c.fg, 'cap-font': c.font, 'cap-weight': String(c.weight), 'cap-radius': c.radius, 'cap-size': c.size, 'cap-border': c.border, wipe: prof.wipe });

  const rules = tj.scene_rules || {};
  const defaultBg = rules.default_bg || tj.scene_bg_default || null;
  const avoidBg = tj.avoid_bg || (/^avoid|^never/i.test(rules.bg_accent || '') ? ['accent'] : []);
  return {
    id, brandDir, themeFile, direction: tj.direction || '', css, vars, roles,
    families: Object.fromEntries(Object.entries(families).map(([k, v]) => [k, [...v]])),
    texture: prof.texture, defaultBg, avoidBg, transition: rules.transition || null, counter: rules.counter,
  };
}

/** Colours of the original sample palette. With a channel set, none of these may appear on screen. */
const SAMPLE_PALETTE = ['#15132E', '#221F4A', '#37337A', '#F5EFE4', '#E9DFCD', '#FFAE1A', '#F2553D', '#17B8A6', '#A7A3CE', '#6B6788', '#FFFDF8', '#F1EADC', '#0E0D22', '#322E6E', '#FFC24D', '#E09200', '#5C4300'];

module.exports = { loadChannel, parseFontFile, CHANNELS_DIR, SAMPLE_PALETTE, PROFILE };
