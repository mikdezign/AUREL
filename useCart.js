import { useEffect, useMemo, useState } from 'react';
import { PRODUCTS } from '../data/products.js';

const KEY = 'aurel-bag-v1';

function load() {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) || '[]');
    // Drop anything that no longer matches the catalogue.
    return raw.filter((l) => {
      const p = PRODUCTS.find((x) => x.id === l.id);
      return p && p.cases.includes(l.case) && p.straps.includes(l.strap) && Number.isInteger(l.qty) && l.qty > 0;
    });
  } catch {
    return [];
  }
}

export const lineKey = (l) => `${l.id}|${l.case}|${l.strap}`;

export function useCart() {
  const [lines, setLines] = useState(load);

  useEffect(() => {
    try { localStorage.setItem(KEY, JSON.stringify(lines)); } catch { /* storage unavailable */ }
  }, [lines]);

  useEffect(() => {
    const sync = (e) => e.key === KEY && setLines(load());
    window.addEventListener('storage', sync);
    return () => window.removeEventListener('storage', sync);
  }, []);

  return useMemo(() => {
    const detailed = lines.map((l) => ({ ...l, key: lineKey(l), product: PRODUCTS.find((p) => p.id === l.id) }));
    return {
      lines: detailed,
      count: detailed.reduce((n, l) => n + l.qty, 0),
      subtotal: detailed.reduce((n, l) => n + l.qty * l.product.price, 0),
      add: (item) => setLines((ls) => {
        const k = lineKey(item);
        return ls.some((l) => lineKey(l) === k)
          ? ls.map((l) => (lineKey(l) === k ? { ...l, qty: Math.min(9, l.qty + 1) } : l))
          : [...ls, { ...item, qty: 1 }];
      }),
      setQty: (key, qty) => setLines((ls) => ls.map((l) => (lineKey(l) === key ? { ...l, qty: Math.max(1, Math.min(9, qty)) } : l))),
      remove: (key) => setLines((ls) => ls.filter((l) => lineKey(l) !== key)),
    };
  }, [lines]);
}
