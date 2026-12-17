// Writes the Lucide icons the templates use to ../templates/icons/*.svg,
// where the {% icon %} template tag inlines them at render time.
// Add a name to ICONS and run `npm run icons` to make it available.
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { icons } from "lucide";

const ICONS = [
  "arrow-right", "arrow-left", "arrow-up-right", "check", "check-circle-2", "chevron-down",
  "chevron-left", "chevron-right", "circle", "credit-card", "log-in", "log-out", "mail",
  "map-pin", "menu", "minus", "moon", "package", "package-check", "package-search", "phone",
  "plus", "rotate-ccw", "search", "shield-check", "shopping-bag", "sparkles", "sun",
  "trash-2", "truck", "user", "user-round-pen", "x", "link", "clock", "sliders-horizontal",
  "image", "star", "badge-check", "globe", "headphones", "info", "triangle-alert",
];

const toPascal = (s) => s.replace(/(^|-)(\w)/g, (_, __, c) => c.toUpperCase());
const outDir = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "templates", "icons");
mkdirSync(outDir, { recursive: true });

for (const name of ICONS) {
  const node = icons[toPascal(name)];
  if (!node) throw new Error(`Unknown Lucide icon: ${name}`);
  const children = node
    .map(([tag, attrs]) => `<${tag} ${Object.entries(attrs).map(([k, v]) => `${k}="${v}"`).join(" ")}/>`)
    .join("");
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${children}</svg>\n`;
  writeFileSync(join(outDir, `${name}.svg`), svg);
}
console.log(`Wrote ${ICONS.length} icons to ${outDir}`);
