import { goTo } from '../motion.js';

export default function Footer({ onInfo }) {
  return (
    <footer>
      <div className="foot-top">
        <div>
          <p className="wordmark">AUREL</p>
          <p>The Art of Time. Watches designed with restraint, made to be kept.</p>
        </div>
        <nav aria-label="Footer">
          <button className="link" onClick={() => goTo('collection')}>Collection</button>
          <button className="link" onClick={() => onInfo('about')}>About AUREL</button>
          <button className="link" onClick={() => onInfo('contact')}>Contact</button>
          <button className="link" onClick={() => onInfo('instagram')}>Instagram</button>
        </nav>
      </div>
      <div className="foot-bottom">
        <span>© {new Date().getFullYear()} AUREL · Concept storefront. Watch imagery is 3D rendered for illustration.</span>
        <span>
          <button className="link" onClick={() => onInfo('privacy')}>Privacy Policy</button>
          <button className="link" onClick={() => onInfo('terms')}>Terms and Conditions</button>
        </span>
      </div>
    </footer>
  );
}
