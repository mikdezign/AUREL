import { useEffect, useRef, useState } from 'react';
import { CASES, STRAPS, money } from '../data/products.js';
import { useDialog } from '../hooks/useDialog.js';
import { flyToBag } from '../motion.js';
import { Close } from './Icons.jsx';
import BagButton from './BagButton.jsx';

function Options({ label, ids, map, value, onChange }) {
  return (
    <fieldset>
      <legend>{label}<span>{map[value].label}</span></legend>
      <div className="swatches">
        {ids.map((id) => (
          <label key={id} title={map[id].label}>
            <input type="radio" name={label} value={id} checked={value === id} onChange={() => onChange(id)} />
            <i style={{ background: map[id].swatch }} />
            <span className="sr">{map[id].label}</span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

export default function QuickView({ product: p, onClose, onAdd, count, onBag }) {
  const [caseId, setCase] = useState(p.cases[0]);
  const [strap, setStrap] = useState(p.straps[0]);
  const [view, setView] = useState('front');
  const [status, setStatus] = useState('idle');
  const [notice, setNotice] = useState('');
  const ref = useDialog(true, onClose);
  const stage = useRef(null);
  const timers = useRef([]);
  const alive = useRef(true);

  useEffect(() => {
    alive.current = true;
    // Warm the cache so finish changes crossfade without a flash.
    p.cases.forEach((c) => p.straps.forEach((s) => { new Image().src = p.front(c, s); }));
    return () => { alive.current = false; timers.current.forEach(clearTimeout); };
  }, [p]);

  const standard = caseId === p.cases[0] && strap === p.straps[0];
  const views = [{ key: 'front', label: 'Front', src: p.front(caseId, strap) }, ...p.views];
  const choose = (set) => (v) => { set(v); setView('front'); };

  const add = () => {
    if (status !== 'idle') return;
    const item = { id: p.id, case: caseId, strap };
    setStatus('loading');
    setNotice('');
    setView('front');
    timers.current.push(setTimeout(async () => {
      if (alive.current) await flyToBag(stage.current?.querySelector('img.on'), ref.current?.querySelector('[data-bag]'));
      onAdd(item); // the item is kept even if the view was closed mid-animation
      if (!alive.current) return;
      setStatus('done');
      setNotice(`${p.name} added to your bag`);
      timers.current.push(setTimeout(() => { setStatus('idle'); setNotice(''); }, 2400));
    }, 650));
  };

  return (
    <div className="quick" role="dialog" aria-modal="true" aria-labelledby="qv-name" ref={ref}>
      <div className="quick-bar">
        <span className="wordmark">AUREL</span>
        <div>
          <BagButton count={count} onClick={onBag} />
          <button className="icon-btn" aria-label="Close product view" onClick={onClose} data-autofocus><Close /></button>
        </div>
      </div>
      <div className="quick-body">
        <div className="gallery" style={{ '--tone': p.tone }}>
          <div className="stage" ref={stage}>
            {views.map((v) => (
              <img key={v.key} src={v.src} className={`${v.key === view ? 'on' : ''} ${v.cover ? 'cover' : ''}`}
                alt={v.key === view ? `${p.name}, ${v.label.toLowerCase()} view` : ''} aria-hidden={v.key !== view} />
            ))}
          </div>
          <div className="tabs" role="group" aria-label="Image views">
            {views.map((v) => (
              <button key={v.key} aria-pressed={view === v.key} onClick={() => setView(v.key)}>{v.label}</button>
            ))}
          </div>
          <p className="finish-note">{!standard && view !== 'front' ? 'This view shows the standard finish.' : '\u00a0'}</p>
        </div>

        <div className="info">
          <p className="eyebrow">No. {p.number} · {p.line}</p>
          <h2 id="qv-name">{p.name}</h2>
          <p className="qv-price">{money(p.price)}</p>
          <p className="desc">{p.description}</p>
          <Options label="Case material" ids={p.cases} map={CASES} value={caseId} onChange={choose(setCase)} />
          <Options label="Strap" ids={p.straps} map={STRAPS} value={strap} onChange={choose(setStrap)} />
          <button className="btn dark full" onClick={add} disabled={status === 'loading'} aria-busy={status === 'loading'}>
            {status === 'loading' ? <><span className="spinner" />Adding</> : status === 'done' ? 'Added ✓' : 'Add to Bag'}
          </button>
          <p className="notice" role="status">{notice}</p>
        </div>
      </div>
    </div>
  );
}
