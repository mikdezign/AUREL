# AUREL — The Art of Time

React + Vite concept storefront.

    npm install
    npm run dev       # local development
    npm run build     # production build in dist/

## Replacing imagery
All image paths come from `src/data/products.js`. Drop new files into `public/img/`.

| File | Use | Format |
|---|---|---|
| `p01_front_<case>_<strap>.webp` | collection, quick view, bag | transparent cut-out, 4:5 |
| `p01_angle_…`, `p01_side_…` | quick view tabs | transparent, 4:5 |
| `p01_macro_…` | detail tab | full-bleed, 4:5 |
| `hero_wide`, `hero_tall` | hero (landscape, portrait) | 16:10, 2:3 |
| `craft_engineering`, `craft_materials`, `craft_design`, `story` | editorial | 4:5 |

The current images are original 3D renders (`render/watch.py`, Blender's `bpy` module).
They are illustrations, not photographs of real products.
To re-render: `pip install bpy pillow`, run `npm install`, then
`cd render && python3 watch.py p01:front:steel:bracelet && python3 export.py`.
`render/jobs.txt` lists every image.

## Before launch
- Set `CHECKOUT_URL` in `src/data/products.js` to a hosted checkout. A real integration should receive
  the bag contents and price them on the server; a bare URL redirect does neither.
- Replace placeholder contact, Instagram, privacy and terms text (`src/components/Panels.jsx`).
- Check product descriptions and finishes against the real watches.
