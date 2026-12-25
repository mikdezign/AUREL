export const reducedMotion = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

export const goTo = (id) =>
  document.getElementById(id)?.scrollIntoView({ behavior: reducedMotion() ? 'auto' : 'smooth', block: 'start' });

/** Sends a copy of the product image along an arc into the bag icon. */
export function flyToBag(source, target) {
  if (!source || !target || reducedMotion() || !source.animate) return Promise.resolve();
  const a = source.getBoundingClientRect();
  const b = target.getBoundingClientRect();
  const ghost = source.cloneNode();
  ghost.removeAttribute('class');
  ghost.alt = '';
  Object.assign(ghost.style, {
    position: 'fixed', left: `${a.left}px`, top: `${a.top}px`, width: `${a.width}px`, height: `${a.height}px`,
    objectFit: getComputedStyle(source).objectFit, zIndex: 200, pointerEvents: 'none',
  });
  document.body.appendChild(ghost);
  const dx = b.left + b.width / 2 - (a.left + a.width / 2);
  const dy = b.top + b.height / 2 - (a.top + a.height / 2);
  const anim = ghost.animate(
    [
      { transform: 'translate(0,0) scale(1)', opacity: 1 },
      { transform: `translate(${dx * 0.45}px,${dy * 0.7}px) scale(.45)`, opacity: 0.95, offset: 0.55 },
      { transform: `translate(${dx}px,${dy}px) scale(.04)`, opacity: 0.2 },
    ],
    { duration: 850, easing: 'cubic-bezier(.55,0,.25,1)' },
  );
  return anim.finished.catch(() => {}).then(() => ghost.remove());
}
