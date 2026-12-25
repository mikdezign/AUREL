import { useEffect, useRef, useState } from 'react';
import { PRODUCTS, money } from '../data/products.js';
import { dialogOpen } from '../hooks/useDialog.js';
import { reducedMotion } from '../motion.js';
import { Arrow } from './Icons.jsx';
import Reveal from './Reveal.jsx';

export default function Collection({ onOpen }) {
  const track = useRef(null);
  const section = useRef(null);
  const drag = useRef({ active: false, moved: false, raf: 0 });
  const [pos, setPos] = useState({ p: 0, size: 0.3, index: 0 });

  const step = () => {
    const items = track.current.children;
    return items[1].offsetLeft - items[0].offsetLeft;
  };

  const go = (dir) => {
    cancelAnimationFrame(drag.current.raf);
    const el = track.current;
    const s = step();
    el.classList.remove('dragging');
    el.scrollTo({ left: (Math.round(el.scrollLeft / s) + dir) * s, behavior: reducedMotion() ? 'auto' : 'smooth' });
  };

  const update = () => {
    const el = track.current;
    const max = el.scrollWidth - el.clientWidth;
    const p = max > 0 ? el.scrollLeft / max : 0;
    setPos({ p, size: el.clientWidth / el.scrollWidth, index: Math.round(p * (PRODUCTS.length - 1)) });
  };

  useEffect(() => {
    update();
    window.addEventListener('resize', update);
    // Arrow keys work whenever the collection fills a good part of the screen.
    const onKey = (e) => {
      if (dialogOpen() || !['ArrowLeft', 'ArrowRight'].includes(e.key) || e.altKey || e.metaKey || e.ctrlKey) return;
      if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
      const r = section.current.getBoundingClientRect();
      const visible = Math.min(r.bottom, window.innerHeight) - Math.max(r.top, 0);
      if (visible < window.innerHeight * 0.45) return;
      e.preventDefault();
      go(e.key === 'ArrowRight' ? 1 : -1);
    };
    window.addEventListener('keydown', onKey);
    return () => { window.removeEventListener('resize', update); window.removeEventListener('keydown', onKey); cancelAnimationFrame(drag.current.raf); };
  }, []);

  // Mouse drag with momentum. Touch and trackpad use native scrolling.
  const down = (e) => {
    if (e.pointerType !== 'mouse' || e.button !== 0) return;
    cancelAnimationFrame(drag.current.raf);
    Object.assign(drag.current, { active: true, moved: false, x: e.clientX, left: track.current.scrollLeft, last: e.clientX, t: e.timeStamp, v: 0 });
  };
  const move = (e) => {
    const d = drag.current;
    if (!d.active) return;
    if (!d.moved && Math.abs(e.clientX - d.x) > 6) {
      d.moved = true;
      track.current.setPointerCapture(e.pointerId);
      track.current.classList.add('dragging');
    }
    if (!d.moved) return;
    track.current.scrollLeft = d.left - (e.clientX - d.x);
    d.v = (e.clientX - d.last) / Math.max(1, e.timeStamp - d.t);
    d.last = e.clientX;
    d.t = e.timeStamp;
  };
  const up = (e) => {
    const d = drag.current;
    if (!d.active) return;
    d.active = false;
    if (!d.moved) return;
    let v = e.timeStamp - d.t > 80 || reducedMotion() ? 0 : -d.v * 16;
    const glide = () => {
      track.current.scrollLeft += v;
      v *= 0.94;
      if (Math.abs(v) > 0.6) d.raf = requestAnimationFrame(glide);
      else track.current.classList.remove('dragging');
    };
    glide();
  };

  return (
    <section className="collection" id="collection" ref={section} aria-labelledby="collection-title">
      <div className="section-head">
        <Reveal as="h2" id="collection-title">The Collection</Reveal>
        <Reveal as="p" delay={100}>Eight expressions of the same idea. Drag, swipe or use your arrow keys.</Reveal>
      </div>

      <ul className="track" ref={track} onScroll={update} onPointerDown={down} onPointerMove={move} onPointerUp={up}
        onPointerCancel={up} onDragStart={(e) => e.preventDefault()}
        onClickCapture={(e) => { if (drag.current.moved) { e.stopPropagation(); e.preventDefault(); drag.current.moved = false; } }}>
        {PRODUCTS.map((p) => (
          <li key={p.id} className="exhibit" style={{ '--tone': p.tone }}>
            <button onClick={() => onOpen(p.id)} aria-label={`View ${p.name}, ${money(p.price)}`}>
              <span className="plinth">
                <span className="numeral" aria-hidden="true">{p.number}</span>
                <img className="watch main" src={p.front(p.cases[0], p.straps[0])} alt="" loading="lazy" decoding="async" width="960" height="1200" />
                <img className="watch alt" src={p.views[0].src} alt="" loading="lazy" decoding="async" width="960" height="1200" />
                <span className="view-cue">View</span>
              </span>
              <span className="caption">
                <span className="line">{p.line}</span>
                <span className="title"><span className="name">{p.name}</span><span className="price">{money(p.price)}</span></span>
              </span>
            </button>
          </li>
        ))}
      </ul>

      <div className="controls">
        <span className="count">{String(pos.index + 1).padStart(2, '0')} / {String(PRODUCTS.length).padStart(2, '0')}</span>
        <div className="progress" role="progressbar" aria-label="Collection position" aria-valuemin="0" aria-valuemax="100" aria-valuenow={Math.round(pos.p * 100)}>
          <i style={{ width: `${pos.size * 100}%`, left: `${pos.p * (1 - pos.size) * 100}%` }} />
        </div>
        <div className="arrows">
          <button className="icon-btn" aria-label="Previous watch" onClick={() => go(-1)} disabled={pos.p <= 0.005}><Arrow flip /></button>
          <button className="icon-btn" aria-label="Next watch" onClick={() => go(1)} disabled={pos.p >= 0.995}><Arrow /></button>
        </div>
      </div>
    </section>
  );
}
