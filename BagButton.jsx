import { Bag } from './Icons.jsx';

export default function BagButton({ count, onClick }) {
  return (
    <button className="icon-btn bag" data-bag onClick={onClick} aria-label={`Shopping bag, ${count} ${count === 1 ? 'item' : 'items'}`}>
      <Bag />
      {count > 0 && <span key={count} className="badge">{count}</span>}
    </button>
  );
}
