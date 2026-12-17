import { animate, inView, stagger, hover, press } from "motion";
import { cart, priceCart } from "./cart.js";

const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
const ease = [0.22, 1, 0.36, 1];
const CART_API = document.body.dataset.cartApi;
const CHECKOUT_URL = document.body.dataset.checkoutUrl;
const CURRENCY = document.body.dataset.currency || "Rs.";

const money = (n) => `${CURRENCY} ${Number(n).toLocaleString("en-IN")}`;
const escapeHtml = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const icon = (name) => $(`#icon-${name}`)?.innerHTML ?? "";

/* ------------------------------------------------------------------ */
/* Theme                                                               */
/* ------------------------------------------------------------------ */
function initTheme() {
  $$("[data-theme-toggle]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const dark = !document.documentElement.classList.contains("dark");
      document.documentElement.classList.toggle("dark", dark);
      localStorage.setItem("theme", dark ? "dark" : "light");
      window.dispatchEvent(new CustomEvent("theme:change", { detail: { dark } }));
      if (!reduceMotion) animate(btn, { rotate: [0, dark ? -90 : 90, 0] }, { duration: 0.5, ease });
    }),
  );
}

/* ------------------------------------------------------------------ */
/* Toasts                                                              */
/* ------------------------------------------------------------------ */
export function toast(message, { action, href } = {}) {
  const region = $("#toast-region");
  if (!region) return;
  const el = document.createElement("div");
  el.className = "toast";
  el.setAttribute("role", "status");
  el.innerHTML = `
    <span class="grid size-6 place-items-center rounded-full bg-success/15 text-success">${icon("check")}</span>
    <span class="flex-1">${escapeHtml(message)}</span>
    ${action ? `<a class="btn btn-outline btn-sm" href="${href}" data-open-cart>${escapeHtml(action)}</a>` : ""}`;
  region.appendChild(el);
  animate(el, { opacity: [0, 1], y: [16, 0], scale: [0.96, 1] }, { duration: 0.35, ease });
  setTimeout(async () => {
    await animate(el, { opacity: 0, y: 8, scale: 0.98 }, { duration: 0.25 }).finished;
    el.remove();
  }, 3200);
}

/* ------------------------------------------------------------------ */
/* Cart badge, drawer and buttons                                      */
/* ------------------------------------------------------------------ */
function renderBadge(bump = false) {
  const n = cart.count();
  $$("[data-cart-count]").forEach((el) => {
    el.textContent = n > 99 ? "99+" : String(n);
    el.hidden = n === 0;
    if (bump && !reduceMotion) animate(el, { scale: [1, 1.35, 1] }, { duration: 0.4, ease });
  });
}

let sheetOpen = false;
let lastFocus = null;

async function openSheet() {
  const overlay = $("#cart-overlay");
  const panel = $("#cart-panel");
  if (!overlay || sheetOpen) return;
  sheetOpen = true;
  lastFocus = document.activeElement;
  overlay.hidden = false;
  panel.hidden = false;
  document.documentElement.style.overflow = "hidden";
  animate(overlay, { opacity: [0, 1] }, { duration: 0.2 });
  animate(panel, { x: ["100%", "0%"] }, { duration: reduceMotion ? 0 : 0.45, ease });
  $("[data-close-cart]", panel)?.focus();
  await renderSheet();
}

async function closeSheet() {
  const overlay = $("#cart-overlay");
  const panel = $("#cart-panel");
  if (!sheetOpen) return;
  sheetOpen = false;
  animate(overlay, { opacity: 0 }, { duration: 0.2 });
  await animate(panel, { x: "100%" }, { duration: reduceMotion ? 0 : 0.3, ease }).finished;
  overlay.hidden = true;
  panel.hidden = true;
  document.documentElement.style.overflow = "";
  lastFocus?.focus?.();
}

function lineHtml(line, compact = false) {
  const img = line.image
    ? `<img src="${escapeHtml(line.image)}" alt="" class="size-full object-cover">`
    : `<span class="text-lg font-semibold text-muted-foreground">${escapeHtml(line.name.charAt(0))}</span>`;
  return `
  <li class="flex gap-4 py-4" data-line="${line.id}">
    <a href="${escapeHtml(line.url)}" class="product-media grid size-20 shrink-0 place-items-center">${img}</a>
    <div class="flex min-w-0 flex-1 flex-col">
      <div class="flex items-start justify-between gap-3">
        <div class="min-w-0">
          <a href="${escapeHtml(line.url)}" class="block truncate text-sm font-medium hover:underline">${escapeHtml(line.name)}</a>
          <p class="text-xs text-muted-foreground">${escapeHtml(line.category || "")}</p>
        </div>
        <p class="text-sm font-medium tabular-nums">${money(line.line_total)}</p>
      </div>
      ${compact ? `<p class="mt-auto text-xs text-muted-foreground">Qty ${line.quantity} × ${money(line.price)}</p>` : `
      <div class="mt-auto flex items-center justify-between">
        <div class="inline-flex items-center rounded-md border">
          <button class="btn btn-ghost btn-icon-sm rounded-r-none" data-qty-dec="${line.id}" aria-label="Decrease quantity">${icon("minus")}</button>
          <span class="w-8 text-center text-sm tabular-nums">${line.quantity}</span>
          <button class="btn btn-ghost btn-icon-sm rounded-l-none" data-qty-inc="${line.id}" aria-label="Increase quantity">${icon("plus")}</button>
        </div>
        <button class="btn btn-ghost btn-sm text-muted-foreground" data-remove="${line.id}">${icon("trash-2")} Remove</button>
      </div>`}
    </div>
  </li>`;
}

function totalsHtml(data) {
  const remaining = data.free_shipping_threshold - data.subtotal;
  const pct = Math.min(100, (data.subtotal / data.free_shipping_threshold) * 100);
  return `
    <div class="space-y-1.5">
      <p class="text-xs text-muted-foreground">${
        remaining > 0
          ? `Add <span class="font-medium text-foreground">${money(remaining)}</span> more for free shipping`
          : `<span class="font-medium text-success">You've unlocked free shipping</span>`
      }</p>
      <div class="h-1.5 overflow-hidden rounded-full bg-muted"><div class="h-full rounded-full bg-foreground transition-[width] duration-500" style="width:${pct}%"></div></div>
    </div>
    <dl class="space-y-2 text-sm">
      <div class="flex justify-between"><dt class="text-muted-foreground">Subtotal</dt><dd class="tabular-nums">${money(data.subtotal)}</dd></div>
      <div class="flex justify-between"><dt class="text-muted-foreground">Shipping</dt><dd class="tabular-nums">${data.shipping ? money(data.shipping) : "Free"}</dd></div>
      <div class="separator"></div>
      <div class="flex justify-between text-base font-semibold"><dt>Total</dt><dd class="tabular-nums">${money(data.total)}</dd></div>
    </dl>`;
}

const emptyHtml = () => `
  <div class="flex h-full flex-col items-center justify-center gap-4 py-16 text-center">
    <span class="grid size-14 place-items-center rounded-full bg-muted text-muted-foreground [&_svg]:size-6">${icon("shopping-bag")}</span>
    <div><p class="font-medium">Your bag is empty</p><p class="text-sm text-muted-foreground">Good things are waiting in the shop.</p></div>
    <a href="/shop/" class="btn btn-outline">Browse products</a>
  </div>`;

async function renderSheet() {
  const body = $("#cart-lines");
  const footer = $("#cart-footer");
  if (!body) return;
  if (cart.count() === 0) {
    body.innerHTML = emptyHtml();
    footer.hidden = true;
    return;
  }
  if (!body.children.length) body.innerHTML = `<div class="space-y-4 py-4">${'<div class="flex gap-4"><div class="skeleton size-20"></div><div class="flex-1 space-y-2"><div class="skeleton h-4 w-2/3"></div><div class="skeleton h-3 w-1/3"></div></div></div>'.repeat(2)}</div>`;
  try {
    const data = await priceCart(CART_API);
    if (!data.lines.length) {
      body.innerHTML = emptyHtml();
      footer.hidden = true;
      return;
    }
    body.innerHTML = `<ul class="divide-y">${data.lines.map((l) => lineHtml(l)).join("")}</ul>`;
    $("#cart-totals").innerHTML = totalsHtml(data);
    footer.hidden = false;
  } catch (e) {
    body.innerHTML = `<p class="py-8 text-center text-sm text-muted-foreground">We couldn't load your bag. Please refresh and try again.</p>`;
  }
}

function initCart() {
  renderBadge();
  window.addEventListener("cart:change", () => {
    renderBadge(true);
    if (sheetOpen) renderSheet();
    renderCheckout();
  });
  // Keep tabs in sync.
  window.addEventListener("storage", (e) => e.key === "hangar:cart" && window.dispatchEvent(new Event("cart:change")));

  document.addEventListener("click", (e) => {
    const t = e.target.closest("[data-open-cart], [data-close-cart], [data-add-to-cart], [data-qty-inc], [data-qty-dec], [data-remove]");
    if (!t) return;
    if (t.matches("[data-open-cart]")) { e.preventDefault(); openSheet(); return; }
    if (t.matches("[data-close-cart]")) { e.preventDefault(); closeSheet(); return; }
    if (t.matches("[data-add-to-cart]")) {
      e.preventDefault();
      const qtyInput = t.dataset.qtyFrom ? $(t.dataset.qtyFrom) : null;
      const qty = Math.max(1, parseInt(qtyInput?.value || "1", 10) || 1);
      cart.add(t.dataset.productId, qty);
      if (t.dataset.buyNow !== undefined) { window.location.href = CHECKOUT_URL; return; }
      toast(`${t.dataset.productName || "Item"} added to your bag`, { action: "View bag", href: "#" });
      if (!reduceMotion) animate(t, { scale: [1, 0.94, 1] }, { duration: 0.3, ease });
      return;
    }
    const id = t.dataset.qtyInc || t.dataset.qtyDec || t.dataset.remove;
    const current = Number(cart.get()[id] || 0);
    if (t.matches("[data-qty-inc]")) cart.set(id, current + 1);
    else if (t.matches("[data-qty-dec]")) cart.set(id, current - 1);
    else cart.remove(id);
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { closeSheet(); closeMenus(); }
  });
  $("#cart-overlay")?.addEventListener("click", closeSheet);

  if ($("[data-clear-cart]")) cart.clear();
}

/* ------------------------------------------------------------------ */
/* Checkout summary                                                    */
/* ------------------------------------------------------------------ */
async function renderCheckout() {
  const summary = $("#checkout-summary");
  if (!summary) return;
  const field = $("#id_items_json");
  const submit = $("#checkout-submit");
  if (field) field.value = JSON.stringify(cart.get());
  if (cart.count() === 0) {
    summary.innerHTML = emptyHtml();
    $("#checkout-totals").innerHTML = "";
    if (submit) submit.disabled = true;
    return;
  }
  try {
    const data = await priceCart(CART_API);
    if (field) field.value = JSON.stringify(cart.get());
    summary.innerHTML = `<ul class="divide-y">${data.lines.map((l) => lineHtml(l, true)).join("")}</ul>`;
    $("#checkout-totals").innerHTML = totalsHtml(data);
    if (submit) submit.disabled = data.lines.length === 0;
  } catch {
    summary.innerHTML = `<p class="text-sm text-muted-foreground">We couldn't load your bag.</p>`;
  }
}

/* ------------------------------------------------------------------ */
/* Menus, mobile nav, quantity steppers                                */
/* ------------------------------------------------------------------ */
function closeMenus(except) {
  $$("[data-menu]").forEach((m) => {
    if (m === except || m.hidden) return;
    m.hidden = true;
    m.previousElementSibling?.setAttribute("aria-expanded", "false");
  });
}

function initMenus() {
  $$("[data-menu-trigger]").forEach((trigger) => {
    const menu = trigger.nextElementSibling;
    trigger.addEventListener("click", (e) => {
      e.stopPropagation();
      const open = menu.hidden;
      closeMenus(menu);
      menu.hidden = !open;
      trigger.setAttribute("aria-expanded", String(open));
      if (open) animate(menu, { opacity: [0, 1], scale: [0.96, 1], y: [-4, 0] }, { duration: 0.18, ease });
    });
  });
  document.addEventListener("click", (e) => { if (!e.target.closest("[data-menu]")) closeMenus(); });

  const toggle = $("[data-mobile-toggle]");
  const nav = $("#mobile-nav");
  toggle?.addEventListener("click", () => {
    const open = nav.hidden;
    nav.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
    toggle.querySelector("[data-icon-open]").hidden = open;
    toggle.querySelector("[data-icon-close]").hidden = !open;
    if (open) animate($$("a, form", nav), { opacity: [0, 1], y: [-6, 0] }, { delay: stagger(0.03), duration: 0.25, ease });
  });

  $$("[data-stepper]").forEach((root) => {
    const input = $("input", root);
    $("[data-step-dec]", root).addEventListener("click", () => (input.value = Math.max(1, (+input.value || 1) - 1)));
    $("[data-step-inc]", root).addEventListener("click", () => (input.value = Math.min(99, (+input.value || 1) + 1)));
  });

  // Auto-submit filter selects.
  $$("[data-autosubmit]").forEach((el) => el.addEventListener("change", () => el.form.requestSubmit()));
}

/* ------------------------------------------------------------------ */
/* Motion: reveals and micro-interactions                              */
/* ------------------------------------------------------------------ */
function initMotion() {
  if (reduceMotion) return;

  $$("[data-hero-text] > *").forEach((el, i) =>
    animate(el, { opacity: [0, 1], y: [24, 0], filter: ["blur(8px)", "blur(0px)"] }, { delay: 0.1 + i * 0.08, duration: 0.8, ease }),
  );

  inView("[data-reveal]", (el) => {
    animate(el, { opacity: [0, 1], y: [24, 0] }, { duration: 0.7, ease });
  }, { margin: "0px 0px -10% 0px" });

  inView("[data-reveal-group]", (group) => {
    animate(Array.from(group.children), { opacity: [0, 1], y: [24, 0] }, { delay: stagger(0.06), duration: 0.6, ease });
  }, { margin: "0px 0px -10% 0px" });

  hover(".product-card", (el) => {
    const media = el.querySelector(".product-media");
    animate(media, { y: -4 }, { duration: 0.3, ease });
    return () => animate(media, { y: 0 }, { duration: 0.3, ease });
  });

  press(".btn-primary, .btn-outline", (el) => {
    animate(el, { scale: 0.97 }, { duration: 0.1 });
    return () => animate(el, { scale: 1 }, { type: "spring", stiffness: 500, damping: 20 });
  });

  // Animated counters: <span data-count-to="1200">
  inView("[data-count-to]", (el) => {
    const target = Number(el.dataset.countTo);
    animate(0, target, { duration: 1.4, ease, onUpdate: (v) => (el.textContent = Math.round(v).toLocaleString("en-IN")) });
  });
}

/* ------------------------------------------------------------------ */
/* Boot                                                                */
/* ------------------------------------------------------------------ */
initTheme();
initCart();
initMenus();
initMotion();
renderCheckout();

// Django messages become toasts.
$$("[data-flash]").forEach((el) => toast(el.dataset.flash));

// The 3D hero loads only on pages that have it, as a separate chunk.
const heroCanvas = $("[data-hero-canvas]");
if (heroCanvas) {
  import("./hero.js").then((m) => m.mountHero(heroCanvas)).catch((err) => console.warn("3D hero unavailable:", err));
}
