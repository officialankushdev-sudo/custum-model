// All times are in SECONDS of the source take (the edit keeps the take whole,
// so source time == edit time). They come from a word-level transcript.
export const FPS = 30;
export const DURATION_S = 63.5;
export const f = (s: number) => Math.round(s * FPS);

// ── Punch-in zoom cuts (jump-cut feel on one continuous take) ──────────────
// Each entry starts at `at` and lasts until the next one.
export const zooms: Array<{at: number; scale: number}> = [
  {at: 0, scale: 1.08},
  {at: 4.42, scale: 1.2}, // "Isse fark nahi padta"
  {at: 7.84, scale: 1.08}, // "ek skill aapko"
  {at: 15.1, scale: 1.18}, // back from technique cards
  {at: 20.8, scale: 1.3}, // "mujhe seekhna kaise hai"
  {at: 22.8, scale: 1.12}, // "Jo vyakti"
  {at: 28.7, scale: 1.32}, // "BEAT" punch
  {at: 29.7, scale: 1.12},
  {at: 37.5, scale: 1.2}, // "har generation"
  {at: 45.2, scale: 1.08}, // "Agar aapko seekhna aata hai"
  {at: 49.88, scale: 1.22}, // "ADAPT"
  {at: 53.08, scale: 1.1}, // "jo new changes"
  {at: 61.1, scale: 1.0}, // sign-off: full frame so the wave reads
];

// ── Headlines on the empty ceiling (top of frame) ─────────────────────────
export type HeadLine = {text: string; at: number; accent?: boolean; small?: boolean};
export const headlines: Array<{from: number; to: number; lines: HeadLine[]; race?: boolean; cta?: boolean}> = [
  {from: 0, to: 4.4, lines: [
    {text: '1 SKILL', at: 0.0, accent: true},
    {text: '1000s of books', at: 1.16, small: true},
    {text: 'never outdated', at: 3.32, small: true},
  ]},
  {from: 4.4, to: 9.3, lines: [
    {text: 'Any AGE', at: 5.96},
    {text: 'Any PROFESSION', at: 7.06},
  ]},
  {from: 15.1, to: 18.4, lines: [
    {text: 'Researched to', at: 15.1, small: true},
    {text: 'learn it BETTER', at: 16.84},
  ]},
  {from: 20.8, to: 23.0, lines: [{text: 'Seekhna kaise hai?', at: 20.86}]},
  {from: 23.0, to: 30.8, race: true, lines: [
    {text: 'Fastest learner', at: 24.46},
    {text: 'WINS', at: 28.7, accent: true},
  ]},
  {from: 37.5, to: 40.3, lines: [
    {text: 'Har generation =', at: 37.58, small: true},
    {text: 'NEW SKILL', at: 38.36, accent: true},
  ]},
  {from: 45.2, to: 50.8, lines: [
    {text: 'Seekhna aata hai?', at: 45.3, small: true},
    {text: 'ADAPT', at: 49.88, accent: true},
  ]},
  {from: 50.8, to: 56.9, lines: [
    {text: 'New skills ✓', at: 51.96},
    {text: 'New changes ✓', at: 54.24},
  ]},
  {from: 61.1, to: DURATION_S, cta: true, lines: [{text: "That's it for today", at: 61.12}]},
];

// ── Captions: Roman-script Hinglish, word-timed ───────────────────────────
// "|" splits caption chunks, each word is "start:text". UPPERCASE words are
// keywords and stay mustard. "_" inside a word becomes a space.
const raw = `
0.00:Ek 0.24:aisi 0.60:skill | 0.82:jis 1.08:pe 1.16:hazaaron 1.62:kitaabein | 1.90:likhi 2.14:ja_chuki 2.60:hain, |
2.78:wo 3.04:kabhi 3.32:OUTDATED 3.84:nahi 4.06:hoti. | 4.42:Isse 4.68:fark 4.86:nahi 5.06:padta | 5.40:ki 5.50:aap 5.64:kis
5.96:AGE 6.26:group 6.52:mein_hain, | 6.82:kis 7.06:PROFESSION 7.52:mein_hain, | 7.84:ek 8.08:skill 8.28:aapko 8.56:aani_hi
9.02:chahiye. | 9.32:ACTIVE 9.74:RECALL, | 10.08:FEYNMAN 10.46:TECHNIQUE, | 10.88:na 11.18:jaane 11.30:hazaaron 12.12:hazaaron |
13.22:RESEARCH 13.68:hue | 13.92:is 14.18:skill 14.62:ko 14.76:behtar 15.10:banane | 15.48:ke_liye 15.72:taaki 15.94:aap
16.18:is_skill | 16.58:aur 16.84:achhe_se 17.18:seekh 17.36:sakein. | 17.66:Aur 17.88:wo 18.04:skill 18.36:hai |
18.50:LEARNING. 19.12:How_to_learn. | 19.78:Aap 20.08:ye 20.42:seekhein | 20.86:ki 21.00:mujhe 21.30:SEEKHNA 21.84:kaise_hai. |
22.82:Jo 23.30:vyakti 23.70:is 23.92:duniya_mein | 24.46:jitni 24.92:JALDI 25.22:seekhna 25.70:seekh_gaya, | 26.90:wo
27.48:har 27.96:kisi_ko 28.38:peeche | 28.70:BEAT 28.92:kar_dega. | 29.70:Koi 29.98:fark 30.28:nahi_padega, | 30.80:koi
30.98:MACHINE 31.42:aa_jaaye, | 31.78:koi 31.94:uska 32.22:kaam 32.58:REPLACE 32.94:kare, | 33.22:kyunki 33.46:duniya
33.84:badalti 34.24:rahegi, | 34.76:TECHNOLOGY 35.56:bhi 35.68:badlegi, | 36.24:SKILLS 36.90:bhi 37.06:badlengi. |
37.58:Har 38.10:ek 38.36:GENERATION 39.00:mein | 39.16:alag 39.56:skill 39.90:hoti_hai. | 40.34:Par 40.54:COMPUTER
40.92:se_pehle | 41.02:VIDEO_EDITING 42.44:jaisi 42.72:koi 42.84:skill 43.10:nahi_thi, | 43.68:par 43.96:aaj
44.16:VIDEO_EDITING 44.84:hai. | 45.30:Agar 45.52:aapko 45.78:SEEKHNA 46.24:aata_hai, | 47.40:to 47.50:aap 48.18:badalti
48.72:duniya_ke 49.30:saath | 49.88:ADAPT 50.34:kar 50.48:sakte_hain. | 50.86:Aap 51.42:aane 51.74:waali 51.96:SKILLS |
52.24:ko 52.32:seekh 52.54:sakte_hain, | 53.08:aap 53.24:jo 53.44:NEW 54.24:CHANGES 54.84:honge, | 55.06:unhe 55.24:ADOPT
55.62:kar 55.72:sakte_hain. | 56.64:To... | 57.28:the_most 57.64:IMPORTANT 58.16:skill | 58.50:is 58.88:the_ability |
59.60:to 60.00:LEARN 60.26:NEW 60.52:SKILLS. | 61.12:That's_it 61.88:for_today.
`;

export type Word = {t: number; text: string; key: boolean};
export type Chunk = {start: number; end: number; words: Word[]};

export const chunks: Chunk[] = (() => {
  const parsed = raw.split('|').map((c) =>
    c.trim().split(/\s+/).filter(Boolean).map((tok) => {
      const i = tok.indexOf(':');
      const text = tok.slice(i + 1).replace(/_/g, ' ');
      const letters = text.replace(/[^A-Za-z]/g, '');
      return {t: parseFloat(tok.slice(0, i)), text, key: letters.length > 1 && letters === letters.toUpperCase()};
    }),
  );
  return parsed.map((words, i) => {
    const next = parsed[i + 1]?.[0]?.t ?? DURATION_S;
    const last = words[words.length - 1].t;
    return {start: words[0].t, end: Math.min(next, last + 1.0), words};
  });
})();

// ── Full-frame graphic inserts (the face is hidden, voice continues) ──────
export type Insert =
  | {kind: 'techniques'; from: number; to: number}
  | {kind: 'learning'; from: number; to: number}
  | {kind: 'change'; from: number; to: number}
  | {kind: 'editing'; from: number; to: number}
  | {kind: 'payoff'; from: number; to: number};

export const inserts: Insert[] = [
  {kind: 'techniques', from: 9.3, to: 15.1},
  {kind: 'learning', from: 18.4, to: 20.8},
  {kind: 'change', from: 30.8, to: 37.5},
  {kind: 'editing', from: 40.3, to: 45.2},
  {kind: 'payoff', from: 56.9, to: 61.1},
];

// Captions are hidden where the graphic already shows the words.
export const captionsHidden: Array<[number, number]> = [
  [18.4, 20.8],
  [56.9, 61.1],
];
