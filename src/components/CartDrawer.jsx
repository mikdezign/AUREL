import { useEffect, useState } from 'react';
import { CASES, CHECKOUT_URL, STRAPS, money } from '../data/products.js';
import { useDialog } from '../hooks/useDialog.js';
import { Close } from './Icons.jsx';

export default function CartDrawer({ open, cart, onClose, onBrowse }) {
  const ref = useDialog(open, onClose);
  const [demo, setDemo] = useState(false);
  useEffect(() => { if (!open) setDemo(false); }, [open]);

  const checkout = () => (CHECKOUT_URL ? window.location.assign(CHECKOUT_URL) : setDemo(true));

  return (
    <div className={`drawer-wrap ${open ? 'open' : ''}`} inert={open ? undefined : ''}>
      <div className="scrim" onClick={onClose} />
      <aside className="drawer" role="dialog" aria-modal="true" aria-label="Shopping bag" ref={ref}>
        <div className="drawer-head">
          <h2>Your Bag <span>({cart.count})</span></h2>
          <button className="icon-btn" aria-label="Close bag" onClick={onClose}><Close /></button>
        </div>

        {cart.lines.length === 0 ? (
          <div className="empty">
            <p>Your bag is empty.</p>
            <button className="btn outline" onClick={onBrowse}>Explore Collection</button>
          </div>
        ) : (
          <>
            <ul className="lines">
              {cart.lines.map((l) => (
                <li key={l.key}>
                  <span className="thumb" style={{ '--tone': l.product.tone }}>
                    <img src={l.product.front(l.case, l.strap)} alt="" />
                  </span>
                  <div>
                    <h3>{l.product.name}</h3>
                    <p>{CASES[l.case].label}<br />{STRAPS[l.strap].label}</p>
                    <div className="qty">
                      <button aria-label={`Decrease quantity of ${l.product.name}`} disabled={l.qty <= 1} onClick={() => cart.setQty(l.key, l.qty - 1)}>−</button>
                      <span aria-label="Quantity">{l.qty}</span>
                      <button aria-label={`Increase quantity of ${l.product.name}`} disabled={l.qty >= 9} onClick={() => cart.setQty(l.key, l.qty + 1)}>+</button>
                    </div>
                  </div>
                  <div className="end">
                    <span>{money(l.product.price * l.qty)}</span>
                    <button className="link" onClick={() => cart.remove(l.key)} aria-label={`Remove ${l.product.name}`}>Remove</button>
                  </div>
                </li>
              ))}
            </ul>
            <div className="drawer-foot">
              <p className="subtotal"><span>Subtotal</span><strong>{money(cart.subtotal)}</strong></p>
              <p className="small">Taxes and shipping are not calculated in this demo.</p>
              <button className="btn dark full" onClick={checkout}>Checkout</button>
              {demo && <p className="demo" role="status">This is a demo boutique. No payment is taken and no order is placed. Your bag stays saved.</p>}
            </div>
          </>
        )}
      </aside>
    </div>
  );
}
