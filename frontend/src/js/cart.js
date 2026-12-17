// Cart state lives in localStorage as { productId: quantity }.
// Prices are never stored here: the server prices the cart on every read.
const KEY = "hangar:cart";
const LEGACY_KEY = "cart";

function read() {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) || "null");
    if (raw && typeof raw === "object") return raw;
  } catch {}
  // Migrate the old { "pr3": [qty, name] } shape once.
  try {
    const legacy = JSON.parse(localStorage.getItem(LEGACY_KEY) || "null");
    if (legacy && typeof legacy === "object") {
      const migrated = {};
      for (const [k, v] of Object.entries(legacy)) {
        const id = String(k).replace(/^pr/, "");
        const qty = Array.isArray(v) ? v[0] : v;
        if (/^\d+$/.test(id) && Number(qty) > 0) migrated[id] = Number(qty);
      }
      localStorage.removeItem(LEGACY_KEY);
      write(migrated, false);
      return migrated;
    }
  } catch {}
  return {};
}

function write(cart, notify = true) {
  localStorage.setItem(KEY, JSON.stringify(cart));
  if (notify) window.dispatchEvent(new CustomEvent("cart:change", { detail: cart }));
}

export const cart = {
  get: read,
  count() {
    return Object.values(read()).reduce((a, b) => a + Number(b || 0), 0);
  },
  add(id, qty = 1) {
    const c = read();
    c[id] = Math.min(99, (Number(c[id]) || 0) + qty);
    write(c);
  },
  set(id, qty) {
    const c = read();
    if (qty <= 0) delete c[id];
    else c[id] = Math.min(99, qty);
    write(c);
  },
  remove(id) {
    const c = read();
    delete c[id];
    write(c);
  },
  clear() {
    write({});
  },
};

export async function priceCart(api) {
  const items = encodeURIComponent(JSON.stringify(read()));
  const res = await fetch(`${api}?items=${items}`, { headers: { Accept: "application/json" } });
  if (!res.ok) throw new Error(`Cart request failed: ${res.status}`);
  const data = await res.json();
  // Drop products that no longer exist so the badge stays honest.
  const known = new Set(data.lines.map((l) => String(l.id)));
  const c = read();
  let changed = false;
  for (const id of Object.keys(c)) if (!known.has(String(id))) { delete c[id]; changed = true; }
  if (changed) write(c);
  return data;
}
