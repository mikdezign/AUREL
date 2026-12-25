import { img } from '../data/products.js';
import Reveal from './Reveal.jsx';

const BLOCKS = [
  ['engineering', 'Precision Engineering', 'Wheels, bridges and balance arranged so that every part has room to do its work, and nothing more than that.', 'Close view of an open watch movement with gears and ruby accents'],
  ['materials', 'Refined Materials', 'Polished and brushed surfaces, warm metal tones and stitched leather, chosen for how they wear over years.', 'Close view of a gold tone case and knurled crown'],
  ['design', 'Timeless Design', 'Clear dials and balanced proportions. We remove what will date and keep what will not.', 'Close view of an ivory dial with slender hands'],
];

export function Craftsmanship() {
  return (
    <section className="craft" id="craft" aria-labelledby="craft-title">
      <div className="craft-head">
        <Reveal as="h2" id="craft-title">Precision in <em>Every Detail.</em></Reveal>
        <Reveal as="p" delay={120}>Every AUREL timepiece represents a balance of engineering, craftsmanship and timeless design.</Reveal>
      </div>
      <div className="blocks">
        {BLOCKS.map(([key, title, text, alt], i) => (
          <article key={key}>
            <Reveal className="frame" delay={i * 90}><img src={img('craft_' + key)} alt={alt} loading="lazy" width="1000" height="1250" /></Reveal>
            <Reveal delay={i * 90 + 100}>
              <h3>{title}</h3>
              <p>{text}</p>
            </Reveal>
          </article>
        ))}
      </div>
    </section>
  );
}

export function Story() {
  return (
    <section className="story" id="story" aria-labelledby="story-title">
      <Reveal className="frame story-img"><img src={img('story')} alt="Green dial watch on dark stone in low light" loading="lazy" width="1200" height="1500" /></Reveal>
      <div className="story-text">
        <Reveal as="h2" id="story-title">Beyond <em>Measuring Time.</em></Reveal>
        <Reveal as="p" delay={100} className="pull">A watch is read in a second and worn for decades.</Reveal>
        <Reveal as="p" delay={160}>AUREL began with that difference. If the glance is brief and the ownership long, every line has to earn its place: the curve of a lug, the weight of a hand, the space between two markers.</Reveal>
        <Reveal as="p" delay={220}>We design for precision first and then take things away until what remains feels inevitable. The result is meant to sit quietly on the wrist, and to still look right long after the season that produced it.</Reveal>
      </div>
    </section>
  );
}
