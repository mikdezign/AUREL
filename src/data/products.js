/*
  Central product configuration.
  To swap in real photography, drop files into public/img/ and point `img()` / `images` at them.
  Front images are transparent cut-outs (4:5). Detail images are full-bleed (4:5).
*/
export const img = (name) => `${import.meta.env.BASE_URL}img/${name}.webp`;

export const CHECKOUT_URL = null; // set to a real hosted checkout URL to enable payment

export const CASES = {
  steel: { label: 'Stainless steel', swatch: '#bfbfbd' },
  gold: { label: 'Yellow gold tone', swatch: '#c9a45c' },
  rose: { label: 'Rose gold tone', swatch: '#c89079' },
  black: { label: 'Black coated steel', swatch: '#262628' },
};

export const STRAPS = {
  bracelet: { label: 'Link bracelet', swatch: 'repeating-linear-gradient(#cfcfcd 0 3px,#8d8d8b 3px 4px)' },
  black: { label: 'Black leather', swatch: '#1d1b1a' },
  brown: { label: 'Brown leather', swatch: '#53301c' },
  tan: { label: 'Tan leather', swatch: '#98643a' },
  green: { label: 'Green leather', swatch: '#1f3d2f' },
  rubber: { label: 'Black rubber', swatch: '#111113' },
};

const watch = (id, data) => ({
  id,
  number: id.slice(1),
  ...data,
  front: (c, s) => img(`${id}_front_${c}_${s}`),
  // Views rendered in the standard finish only (the first case + first strap).
  views: ['angle', 'side', 'macro'].map((v) => ({
    key: v,
    label: { angle: 'Angle', side: 'Side', macro: 'Detail' }[v],
    src: img(`${id}_${v}_${data.cases[0]}_${data.straps[0]}`),
    cover: v === 'macro',
  })),
});

export const PRODUCTS = [
  watch('p01', {
    name: 'Aurel Classic 01', price: 890, tone: '#ece8e0',
    line: 'The everyday automatic',
    description: 'A silver sunburst dial, applied baton markers and a blued seconds hand. Quiet enough for every day, considered enough for the rest.',
    cases: ['steel', 'gold'], straps: ['bracelet', 'black'],
  }),
  watch('p02', {
    name: 'Aurel Chronograph 02', price: 1250, tone: '#dedcd8',
    line: 'Measured in fractions',
    description: 'Three recessed registers and a tachymeter bezel on a deep black dial, with a single red hand to mark elapsed time.',
    cases: ['black', 'steel'], straps: ['rubber', 'black'],
  }),
  watch('p03', {
    name: 'Aurel Heritage 03', price: 1490, tone: '#ece2d0',
    line: 'Warm gold, roman hours',
    description: 'A champagne dial framed by roman numerals and a gold tone case, finished on a stitched leather strap.',
    cases: ['gold', 'rose'], straps: ['brown', 'black'],
  }),
  watch('p04', {
    name: 'Aurel Minimal 04', price: 790, tone: '#eee9df',
    line: 'Only what is needed',
    description: 'An ivory dial, two slender hands and fine hour strokes. Nothing competes with the time.',
    cases: ['steel', 'rose'], straps: ['tan', 'black'],
  }),
  watch('p05', {
    name: 'Aurel Eclipse 05', price: 1150, tone: '#dfe3db',
    line: 'Deep forest green',
    description: 'A green sunburst dial that moves from near black to emerald as the light turns, set in polished steel.',
    cases: ['steel', 'black'], straps: ['bracelet', 'green'],
  }),
  watch('p06', {
    name: 'Aurel Skeleton 06', price: 1890, tone: '#dcd9d3',
    line: 'The movement, revealed',
    description: 'An open dial exposing the wheels, bridges and balance, with ruby coloured accents against a dark mainplate.',
    cases: ['steel', 'rose'], straps: ['black', 'brown'],
  }),
  watch('p07', {
    name: 'Aurel Royale 07', price: 2250, tone: '#eee0d8',
    line: 'For the evening',
    description: 'A slate dial set with bright hour accents, wrapped in a rose gold tone case and matching bracelet.',
    cases: ['rose', 'gold'], straps: ['bracelet', 'brown'],
  }),
  watch('p08', {
    name: 'Aurel Signature 08', price: 990, tone: '#e6e3dd',
    line: 'Black on black',
    description: 'A slim case, a black dial and black leather. The most restrained piece in the collection.',
    cases: ['steel', 'black'], straps: ['black', 'brown'],
  }),
];

export const money = (n) => '$' + n.toLocaleString('en-US');
