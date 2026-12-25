import { useState } from 'react';
import Nav from './components/Nav.jsx';
import Hero from './components/Hero.jsx';
import Collection from './components/Collection.jsx';
import QuickView from './components/QuickView.jsx';
import CartDrawer from './components/CartDrawer.jsx';
import { Craftsmanship, Story } from './components/Editorial.jsx';
import Footer from './components/Footer.jsx';
import { INFO, SearchPanel, Sheet } from './components/Panels.jsx';
import { useCart } from './hooks/useCart.js';
import { PRODUCTS } from './data/products.js';
import { goTo } from './motion.js';

export default function App() {
  const cart = useCart();
  const [productId, setProduct] = useState(null);
  const [bag, setBag] = useState(false);
  const [panel, setPanel] = useState(null); // 'search' | key of INFO
  const product = PRODUCTS.find((p) => p.id === productId);
  const openBag = () => setBag(true);

  return (
    <>
      <a className="skip" href="#collection" onClick={(e) => { e.preventDefault(); goTo('collection'); }}>Skip to collection</a>
      <Nav count={cart.count} onBag={openBag} onSearch={() => setPanel('search')} onAccount={() => setPanel('account')} />
      <main>
        <Hero />
        <Collection onOpen={setProduct} />
        <Craftsmanship />
        <Story />
      </main>
      <Footer onInfo={setPanel} />

      {product && <QuickView key={product.id} product={product} onClose={() => setProduct(null)} onAdd={cart.add} count={cart.count} onBag={openBag} />}
      <CartDrawer open={bag} cart={cart} onClose={() => setBag(false)}
        onBrowse={() => { setBag(false); setProduct(null); setTimeout(() => goTo('collection'), 80); }} />
      {panel === 'search' && <SearchPanel onClose={() => setPanel(null)} onPick={(id) => { setPanel(null); setTimeout(() => setProduct(id), 30); }} />}
      {INFO[panel] && (
        <Sheet label={INFO[panel][0]} onClose={() => setPanel(null)}>
          <h2>{INFO[panel][0]}</h2>
          <p>{INFO[panel][1]}</p>
        </Sheet>
      )}
    </>
  );
}
