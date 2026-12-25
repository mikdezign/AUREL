const S = ({ children }) => (
  <svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" strokeWidth="1.1" aria-hidden="true">{children}</svg>
);
export const Search = () => <S><circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5 21 21" /></S>;
export const Account = () => <S><circle cx="12" cy="8" r="4" /><path d="M4 21c1-4.5 4.2-6.5 8-6.5s7 2 8 6.5" /></S>;
export const Bag = () => <S><path d="M5 8h14l-1 13H6L5 8Z" /><path d="M9 10V6.5a3 3 0 0 1 6 0V10" /></S>;
export const Close = () => <S><path d="M5 5l14 14M19 5 5 19" /></S>;
export const Menu = () => <S><path d="M3 8h18M3 16h18" /></S>;
export const Arrow = ({ flip }) => <S><path d={flip ? 'M20 12H4m6-6-6 6 6 6' : 'M4 12h16m-6-6 6 6-6 6'} /></S>;
