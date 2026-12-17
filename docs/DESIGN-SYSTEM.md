# Design system

The UI follows [shadcn/ui](https://ui.shadcn.com): a neutral palette, generous whitespace, 1px borders, soft shadows and a 0.75rem radius. shadcn ships React components, so Hangar ports its **tokens and component styles** to Tailwind CSS v4 classes that Django templates can use directly.

Source: [`frontend/src/styles/app.css`](../frontend/src/styles/app.css)

## Tokens

CSS variables on `:root` and `.dark`, exposed to Tailwind through `@theme inline`:

| Token | Use |
| --- | --- |
| `background` / `foreground` | Page and text |
| `card`, `popover` | Raised surfaces |
| `primary` / `primary-foreground` | Main buttons, badges |
| `secondary`, `muted`, `accent` | Quiet fills, hovers |
| `muted-foreground` | Secondary text |
| `border`, `input`, `ring` | Lines, fields, focus rings |
| `destructive`, `success` | Errors, confirmations |
| `brand` | The single accent colour (indigo), used sparingly in glows and the hero |

Use them as Tailwind utilities: `bg-background`, `text-muted-foreground`, `border-border`, `ring-ring/50`, `bg-brand/15`.

## Components

| Class | Equivalent shadcn component |
| --- | --- |
| `.btn` + `.btn-primary` `.btn-secondary` `.btn-outline` `.btn-ghost` `.btn-destructive` `.btn-link` | Button variants |
| `.btn-sm` `.btn-lg` `.btn-icon` `.btn-icon-sm` | Button sizes |
| `.input` `.textarea` `.select` `.label` `.field` `.field-error` `.field-help` | Input, Textarea, Select, Label, Form |
| `.card` | Card |
| `.badge` `.badge-secondary` `.badge-outline` | Badge |
| `.separator` | Separator |
| `.skeleton` | Skeleton |
| `.alert` `.alert-destructive` | Alert |
| `.sheet-overlay` `.sheet-panel` | Sheet (the cart drawer) |
| `.menu` `.menu-item` | Dropdown Menu |
| `.toast` `.toast-region` | Sonner toast |
| `.kbd` | Kbd |

Form fields get the right class automatically through `StyledFormMixin` (`shop/forms.py`) and render with `{% include "partials/field.html" with field=form.email %}`, which adds the label, help text, errors and `aria-invalid`.

## Typography and icons

- **Geist** (variable, self-hosted) for all text. Headings use tight tracking (`tracking-tight` / `tracking-tighter`).
- **Lucide** icons are inlined at render time: `{% icon "shopping-bag" "size-5" %}`. To add one, put its name in `ICONS` in `frontend/scripts/icons.mjs` and run `npm run icons`.

## Dark mode

The `.dark` class on `<html>` switches every token. A tiny inline script in `base.html` applies the saved choice (or the OS preference) before the first paint, so there is no flash. The toggle stores the choice in `localStorage.theme`.

## Motion

Built with [Motion](https://motion.dev) in `frontend/src/js/app.js`:

| Hook | Effect |
| --- | --- |
| `data-hero-text` | Children fade up with a blur, staggered, on load |
| `data-reveal` | Fades up when scrolled into view |
| `data-reveal-group` | Its children fade up one after another |
| `data-count-to="48"` | Number counts up when visible |
| `.product-card` | Image lifts on hover |
| `.btn-primary`, `.btn-outline` | Spring press feedback |
| Cart sheet, menus, toasts | Slide, scale and fade transitions |

Durations are 0.2 to 0.8s with an ease-out curve (`[0.22, 1, 0.36, 1]`). When the visitor prefers reduced motion, reveals are skipped and content is shown immediately.

## 3D hero

`frontend/src/js/hero.js` renders a three.js scene behind the home page headline: an iridescent torus knot surrounded by floating spheres, a rounded cube, a ring and a capsule, lit by a `RoomEnvironment`. It:

- loads as a separate chunk, only on the home page
- follows the pointer with a gentle parallax
- pauses when off-screen or when the tab is hidden
- renders a single still frame for reduced-motion visitors
- removes itself if WebGL isn't available

## Writing new pages

1. Extend `base.html` and fill `{% block title %}` and `{% block body %}`.
2. Wrap content in `.container-page`. Use `.eyebrow`, `.heading-1` / `.heading-2` and `text-muted-foreground` for hierarchy.
3. Prefer existing component classes over new CSS. Add new shared styles to `@layer components` in `app.css`.
4. Run `npm run build:css` (or keep `npm run dev:css` running) so Tailwind picks up new classes.
