import { useEffect, useRef } from 'react';

const stack = [];

/** Modal behaviour: scroll lock, Escape, focus trap, focus restore. Only the top dialog reacts. */
export function useDialog(open, onClose) {
  const ref = useRef(null);
  const close = useRef(onClose);
  close.current = onClose;

  useEffect(() => {
    if (!open) return;
    const token = {};
    stack.push(token);
    const previous = document.activeElement;
    document.documentElement.classList.add('locked');
    const focusables = () =>
      [...ref.current.querySelectorAll('button:not([disabled]),a[href],input,[tabindex="0"]')].filter((el) => el.offsetParent);
    const t = setTimeout(() => (ref.current?.querySelector('[data-autofocus]') || focusables()[0])?.focus({ preventScroll: true }), 60);

    const onKey = (e) => {
      if (stack[stack.length - 1] !== token) return;
      if (e.key === 'Escape') close.current();
      if (e.key === 'Tab') {
        const f = focusables();
        if (!f.length) return;
        const first = f[0], last = f[f.length - 1];
        if (!ref.current.contains(document.activeElement)) { e.preventDefault(); first.focus(); }
        else if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    };
    document.addEventListener('keydown', onKey);
    return () => {
      clearTimeout(t);
      document.removeEventListener('keydown', onKey);
      stack.splice(stack.indexOf(token), 1);
      if (!stack.length) document.documentElement.classList.remove('locked');
      previous?.focus?.({ preventScroll: true });
    };
  }, [open]);

  return ref;
}

export const dialogOpen = () => stack.length > 0;
