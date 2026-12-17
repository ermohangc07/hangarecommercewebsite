// The landing page's 3D centrepiece: a cluster of glossy "objects" floating
// around an iridescent knot. Loaded on demand, paused when off-screen, and
// rendered as a single still frame when the visitor prefers reduced motion.
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

export function mountHero(canvas) {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
  } catch {
    canvas.remove();
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
  camera.position.set(0, 0, 9);

  const rig = new THREE.Group();
  scene.add(rig);

  // Centre piece.
  const knot = new THREE.Mesh(
    new THREE.TorusKnotGeometry(1, 0.34, 256, 48, 2, 3),
    new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      metalness: 0.25,
      roughness: 0.12,
      clearcoat: 1,
      clearcoatRoughness: 0.08,
      iridescence: 1,
      iridescenceIOR: 1.6,
      iridescenceThicknessRange: [180, 620],
    }),
  );
  rig.add(knot);

  // Orbiting objects, each with its own float rhythm.
  const palette = {
    chrome: new THREE.MeshPhysicalMaterial({ color: 0xdedede, metalness: 1, roughness: 0.18 }),
    ink: new THREE.MeshPhysicalMaterial({ color: 0x18181b, metalness: 0.2, roughness: 0.35, clearcoat: 1, clearcoatRoughness: 0.2 }),
    brand: new THREE.MeshPhysicalMaterial({ color: 0x6366f1, metalness: 0.1, roughness: 0.25, clearcoat: 1 }),
    pearl: new THREE.MeshPhysicalMaterial({ color: 0xf1f1f4, metalness: 0.1, roughness: 0.18, clearcoat: 1, iridescence: 1, iridescenceIOR: 1.3, iridescenceThicknessRange: [300, 900] }),
    sand: new THREE.MeshPhysicalMaterial({ color: 0xe7d8c9, metalness: 0, roughness: 0.6, sheen: 1, sheenColor: 0xffffff }),
  };
  const floaters = [
    { mesh: new THREE.Mesh(new THREE.SphereGeometry(0.42, 64, 64), palette.chrome), pos: [-2.6, 1.3, -0.5] },
    { mesh: new THREE.Mesh(new RoundedBoxGeometry(0.8, 0.8, 0.8, 6, 0.16), palette.ink), pos: [2.5, 1.5, -1] },
    { mesh: new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.14, 48, 96), palette.brand), pos: [2.3, -1.5, 0.4] },
    { mesh: new THREE.Mesh(new THREE.SphereGeometry(0.55, 64, 64), palette.pearl), pos: [-2.2, -1.4, 0.8] },
    { mesh: new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.6, 12, 32), palette.sand), pos: [0.2, 2.25, -1.4] },
    { mesh: new THREE.Mesh(new THREE.IcosahedronGeometry(0.3, 0), palette.ink), pos: [-0.6, -2.3, -0.6] },
  ];
  floaters.forEach((f, i) => {
    f.mesh.position.set(...f.pos);
    f.base = new THREE.Vector3(...f.pos);
    f.phase = i * 1.37;
    f.speed = 0.6 + (i % 3) * 0.18;
    f.spin = new THREE.Vector3(0.3 + i * 0.07, 0.4 - i * 0.05, 0.1);
    rig.add(f.mesh);
  });

  const key = new THREE.DirectionalLight(0xffffff, 1.6);
  key.position.set(3, 4, 5);
  scene.add(key, new THREE.AmbientLight(0xffffff, 0.25));

  // Layout.
  function resize() {
    const { clientWidth: w, clientHeight: h } = canvas.parentElement;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    // Pull the camera back on narrow screens so the cluster still fits.
    camera.position.z = w < 640 ? 12 : 9;
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(canvas.parentElement);
  resize();

  // Pointer parallax.
  const pointer = new THREE.Vector2();
  const target = new THREE.Vector2();
  window.addEventListener("pointermove", (e) => {
    target.set((e.clientX / window.innerWidth) * 2 - 1, (e.clientY / window.innerHeight) * 2 - 1);
  }, { passive: true });

  const clock = new THREE.Clock();
  function frame() {
    const t = clock.getElapsedTime();
    pointer.lerp(target, 0.05);
    rig.rotation.y = pointer.x * 0.35;
    rig.rotation.x = pointer.y * 0.2;
    knot.rotation.x = t * 0.18;
    knot.rotation.y = t * 0.24;
    for (const f of floaters) {
      f.mesh.position.y = f.base.y + Math.sin(t * f.speed + f.phase) * 0.18;
      f.mesh.position.x = f.base.x + Math.cos(t * f.speed * 0.7 + f.phase) * 0.08;
      f.mesh.rotation.x = t * f.spin.x;
      f.mesh.rotation.y = t * f.spin.y;
    }
    renderer.render(scene, camera);
  }

  // Fade in once the first frame is ready.
  canvas.style.opacity = "0";
  canvas.style.transition = "opacity 1.2s cubic-bezier(.22,1,.36,1)";
  frame();
  requestAnimationFrame(() => (canvas.style.opacity = "1"));

  if (reduceMotion) return;

  let running = false;
  let onScreen = false;
  const loop = () => {
    if (!running) return;
    frame();
    requestAnimationFrame(loop);
  };
  const update = () => {
    const shouldRun = onScreen && document.visibilityState === "visible";
    if (shouldRun && !running) { running = true; loop(); }
    else if (!shouldRun) running = false;
  };
  new IntersectionObserver(([entry]) => { onScreen = entry.isIntersecting; update(); }).observe(canvas);
  document.addEventListener("visibilitychange", update);
}
