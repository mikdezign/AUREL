import { useEffect, useState } from 'react';
import { Account, Close, Menu, Search } from './Icons.jsx';
import BagButton from './BagButton.jsx';
import { useDialog } from '../hooks/useDialog.js';
import { goTo } from '../motion.js';

const LINKS = [['home', 'Home'], ['collection', 'Collection'], ['story', 'Our Story'], ['craft', 'Craftsmanship']];

export default function Nav({ count, onBag, onSearch, onAccount }) {
  const [solid, setSolid] = useState(false);
  const [menu, setMenu] = useState(false);
  const menuRef = useDialog(menu, () => setMenu(false));

  useEffect(() => {
    const on = () => setSolid(window.scrollY > window.innerHeight * 0.75);
    on();
    window.addEventListener('scroll', on, { passive: true });
    return () => window.removeEventListener('scroll', on);
  }, []);

  const nav = (id) => (e) => {
    e.preventDefault();
    setMenu(false);
    setTimeout(() => goTo(id), 30);
  };

  return (
    <header className={`nav ${solid ? 'solid' : ''}`}>
      <button className="icon-btn menu-btn" aria-label="Open menu" aria-expanded={menu} onClick={() => setMenu(true)}><Menu /></button>
      <a href="#home" className="wordmark" onClick={nav('home')}>AUREL</a>
      <nav aria-label="Main" className="nav-links">
        {LINKS.map(([id, label]) => <a key={id} href={`#${id}`} onClick={nav(id)}>{label}</a>)}
      </nav>
      <div className="nav-icons">
        <button className="icon-btn wide-only" aria-label="Search" onClick={onSearch}><Search /></button>
        <button className="icon-btn wide-only" aria-label="Account" onClick={onAccount}><Account /></button>
        <BagButton count={count} onClick={onBag} />
      </div>
      {menu && (
        <div className="mobile-menu" role="dialog" aria-modal="true" aria-label="Menu" ref={menuRef}>
          <button className="icon-btn close" aria-label="Close menu" onClick={() => setMenu(false)}><Close /></button>
          <nav aria-label="Mobile">
            {LINKS.map(([id, label]) => <a key={id} href={`#${id}`} onClick={nav(id)}>{label}</a>)}
          </nav>
          <div className="mobile-extra">
            <button className="link" onClick={() => { setMenu(false); onSearch(); }}>Search</button>
            <button className="link" onClick={() => { setMenu(false); onAccount(); }}>Account</button>
          </div>
        </div>
      )}
    </header>
  );
}
