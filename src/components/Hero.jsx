import { useEffect, useRef } from 'react';
import { img } from '../data/products.js';
import { goTo, reducedMotion } from '../motion.js';

export default function Hero() {
  const stage = useRef(null);

  useEffect(() => {
    if (reducedMotion()) return;
    let raf = 0, px = 0, py = 0, x = 0, y = 0;
    const fine = window.matchMedia('(pointer: fine)').matches;
    const tick = () => {
      x += (px - x) * 0.06;
      y += (py - y) * 0.06;
      const s = Math.min(window.scrollY, window.innerHeight);
      stage.current.style.transform = `translate3d(${x}px, ${y + s * 0.18}px, 0) scale(1.04)`;
      raf = Math.abs(px - x) + Math.abs(py - y) > 0.1 ? requestAnimationFrame(tick) : 0;
    };
    const kick = () => { if (!raf) raf = requestAnimationFrame(tick); };
    const move = (e) => {
      if (!fine) return;
      px = (e.clientX / window.innerWidth - 0.5) * -18;
      py = (e.clientY / window.innerHeight - 0.5) * -12;
      kick();
    };
    window.addEventListener('pointermove', move, { passive: true });
    window.addEventListener('scroll', kick, { passive: true });
    kick();
    return () => { cancelAnimationFrame(raf); window.removeEventListener('pointermove', move); window.removeEventListener('scroll', kick); };
  }, []);

  return (
    <section className="hero" id="home">
      <div className="hero-stage" ref={stage}>
        <picture>
          <source media="(max-aspect-ratio: 1/1)" srcSet={img('hero_tall')} />
          <img src={img('hero_wide')} alt="Steel watch with a white dial and black leather strap resting on dark stone" fetchpriority="high" />
        </picture>
      </div>
      <div className="hero-light" aria-hidden="true" />
      <div className="hero-copy">
        <p className="eyebrow">The Art of Time</p>
        <h1><span>Time,</span> <span><em>Refined.</em></span></h1>
        <p className="lede">Discover a collection where timeless design meets the art of precision.</p>
        <div className="hero-cta">
          <button className="btn light" onClick={() => goTo('collection')}>Explore Collection</button>
          <button className="link" onClick={() => goTo('craft')}>Discover Our Craft</button>
        </div>
      </div>
    </section>
  );
}
