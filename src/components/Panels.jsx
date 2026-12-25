import { useState } from 'react';
import { PRODUCTS, money } from '../data/products.js';
import { useDialog } from '../hooks/useDialog.js';
import { Close } from './Icons.jsx';

export function Sheet({ label, onClose, children }) {
  const ref = useDialog(true, onClose);
  return (
    <div className="sheet-wrap">
      <div className="scrim" onClick={onClose} />
      <div className="sheet" role="dialog" aria-modal="true" aria-label={label} ref={ref}>
        <button className="icon-btn close" aria-label="Close" onClick={onClose}><Close /></button>
        {children}
      </div>
    </div>
  );
}

export function SearchPanel({ onClose, onPick }) {
  const [q, setQ] = useState('');
  const hits = PRODUCTS.filter((p) => `${p.name} ${p.line} ${p.description}`.toLowerCase().includes(q.trim().toLowerCase()));
  return (
    <Sheet label="Search" onClose={onClose}>
      <label className="sr" htmlFor="q">Search watches</label>
      <input id="q" type="search" placeholder="Search watches" value={q} onChange={(e) => setQ(e.target.value)} data-autofocus autoComplete="off" />
      <ul className="results">
        {hits.map((p) => (
          <li key={p.id}>
            <button onClick={() => onPick(p.id)}>
              <img src={p.front(p.cases[0], p.straps[0])} alt="" loading="lazy" />
              <span>{p.name}</span><em>{money(p.price)}</em>
            </button>
          </li>
        ))}
      </ul>
      {!hits.length && <p>No watches match “{q}”. Try “green”, “gold” or “skeleton”.</p>}
    </Sheet>
  );
}

export const INFO = {
  account: ['Account', 'Customer accounts are not connected yet. Your bag is saved in this browser.'],
  about: ['About AUREL', 'AUREL is a contemporary watch house concept built around precision, restraint and objects made to be kept.'],
  contact: ['Contact', 'Contact details will appear here. Add your email, telephone and boutique address before launch.'],
  instagram: ['Instagram', 'The AUREL Instagram account is not linked yet. Add its address before launch.'],
  privacy: ['Privacy Policy', 'Placeholder. This demo stores only your bag contents, in your own browser. Replace this with a reviewed privacy policy before launch.'],
  terms: ['Terms and Conditions', 'Placeholder. No sales are made through this demo. Replace this with reviewed terms before launch.'],
};
