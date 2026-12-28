import * as THREE from "three";
import { MODELS } from "./models.js";

/* ====== CONFIGURA AQUÍ ====== */
const EMAIL = "contacto@3dparts.es";                                  // correo de pedidos
const WALLAPOP = "https://es.wallapop.com/user/shortsf-484387609";  // perfil de Wallapop
/* ============================ */

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const easeOut = (t) => 1 - Math.pow(1 - t, 3);
const seg = (t, a, b) => clamp((t - a) / (b - a));
const REDUCE = matchMedia("(prefers-reduced-motion: reduce)").matches;
const isMobile = () => innerWidth <= 820;

/* ---------------- enlaces Wallapop ---------------- */
$$("[data-wallapop]").forEach((a) => { a.href = WALLAPOP; a.target = "_blank"; a.rel = "noopener"; });

/* ---------------- scroll suave ---------------- */
gsap.registerPlugin(ScrollTrigger);
let lenis = null;
if (!REDUCE && window.Lenis) {
  lenis = new Lenis({ lerp: 0.09, wheelMultiplier: 0.9 });
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((t) => lenis.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);
}
$$('a[href^="#"]').forEach((a) =>
  a.addEventListener("click", (e) => {
    const id = a.getAttribute("href");
    const el = id.length > 1 ? $(id) : null;
    if (!el && id !== "#inicio") return;
    e.preventDefault();
    const target = id === "#inicio" ? 0 : el;
    lenis ? lenis.scrollTo(target, { duration: 1.6 }) : (target === 0 ? scrollTo(0, 0) : el.scrollIntoView({ behavior: "smooth" }));
  })
);
const top = $("#top");
addEventListener("scroll", () => top.classList.toggle("solid", scrollY > innerHeight * 0.6), { passive: true });

/* ---------------- cursor ---------------- */
const cur = $("#cursor");
let mx = innerWidth / 2, my = innerHeight / 2, cx = mx, cy = my;
addEventListener("pointermove", (e) => { mx = e.clientX; my = e.clientY; cur.style.opacity = 1; }, { passive: true });
$$("a,button,input,select,textarea").forEach((el) => {
  el.addEventListener("pointerenter", () => cur.classList.add("big"));
  el.addEventListener("pointerleave", () => cur.classList.remove("big"));
});
gsap.ticker.add(() => { cx += (mx - cx) * 0.2; cy += (my - cy) * 0.2; cur.style.transform = `translate(${cx}px,${cy}px) translate(-50%,-50%)`; });

/* ---------------- configurador de letrero ---------------- */
const LIGHTS = {
  warm: ["#fff3e0", "#ffb35c", "rgba(255,170,80,.45)", "LED cálido"],
  cold: ["#f3f9ff", "#93c6ff", "rgba(140,190,255,.42)", "LED frío"],
  orange: ["#ffe6d4", "#ff6a1a", "rgba(255,106,26,.5)", "LED naranja"],
  pink: ["#ffe6f1", "#ff5fa2", "rgba(255,95,162,.45)", "LED rosa"],
};
const sign = { text: "", light: "warm", size: 20, price: 29 };
let signOrderText = "";
const stage = $("#signStage"), signText = $("#signText");
function paintSign() {
  const [core, glow, soft, name] = LIGHTS[sign.light];
  stage.style.setProperty("--glow-core", core); stage.style.setProperty("--glow", glow); stage.style.setProperty("--glow-soft", soft);
  signText.textContent = sign.text.trim() || "TU NOMBRE";
  $("#signDims").textContent = `${sign.size} × 8 cm · ${name}`;
  $("#signPrice").textContent = `${sign.price} €`;
  // ajustar tamaño de letra para que quepa
  signText.style.fontSize = "";
  const box = stage.clientWidth - (innerWidth < 560 ? 70 : 120);
  let fs = parseFloat(getComputedStyle(signText).fontSize);
  while (signText.scrollWidth > box && fs > 16) { fs -= 2; signText.style.fontSize = fs + "px"; }
  signOrderText = `Hola, quiero un letrero luminoso: "${signText.textContent}", ${sign.size} cm, ${name} (${sign.price} €).`;
}
$("#signInput").addEventListener("input", (e) => { sign.text = e.target.value; paintSign(); });
$$("#lightChips .chip").forEach((b) => b.addEventListener("click", () => {
  $$("#lightChips .chip").forEach((x) => x.setAttribute("aria-pressed", x === b)); sign.light = b.dataset.light; paintSign();
}));
$$("#sizeChips .chip").forEach((b) => b.addEventListener("click", () => {
  $$("#sizeChips .chip").forEach((x) => x.setAttribute("aria-pressed", x === b)); sign.size = +b.dataset.size; sign.price = +b.dataset.price; paintSign();
}));
addEventListener("resize", paintSign);
paintSign();

/* ---------------- formulario de pedido ---------------- */
// Los botones «Pedir» rellenan el formulario y bajan hasta él
function irAlFormulario(tipo, texto, origen) {
  $("#cType").value = tipo;
  $("#cDesc").value = texto;
  $("#cOrigen").value = origen;
  const f = $("#a-medida");
  lenis ? lenis.scrollTo(f, { duration: 1.4 }) : f.scrollIntoView({ behavior: "smooth" });
  setTimeout(() => $("#cEmail").focus({ preventScroll: true }), 1500);
}
$$("[data-mail]").forEach((a) => {
  a.href = "#a-medida";
  a.addEventListener("click", (e) => { e.preventDefault(); e.stopImmediatePropagation(); irAlFormulario("Pieza del catálogo", a.dataset.mail + ".", a.dataset.mail); });
});
$("#signOrder").addEventListener("click", (e) => { e.preventDefault(); e.stopImmediatePropagation(); irAlFormulario("Letrero luminoso", signOrderText, "Configurador de letreros"); });

const form = $("#customForm"), estado = $("#customStatus"), enviar = $("#customSend"), fotosIn = $("#cFotos");
const desdeWallapop = new URLSearchParams(location.search).get("desde") === "wallapop";
if (desdeWallapop) { $("#cOrigen").value = "Wallapop"; }
let abierto = Date.now();
const infoFotos = () => {
  const n = fotosIn.files.length;
  $("#cFotosInfo").textContent = n > 3 ? "Solo se enviarán las 3 primeras fotos." : n ? `${n} foto${n > 1 ? "s" : ""} lista${n > 1 ? "s" : ""}.` : "Hasta 3 fotos. Opcional, pero nos ayuda mucho.";
};
fotosIn.addEventListener("change", infoFotos);
// Reduce las fotos del móvil a 1600 px en JPEG para que el envío sea rápido
async function reducir(file) {
  try {
    const img = await createImageBitmap(file);
    const k = Math.min(1, 1600 / Math.max(img.width, img.height));
    const c = document.createElement("canvas");
    c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
    c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
    const blob = await new Promise((r) => c.toBlob(r, "image/jpeg", 0.85));
    return blob ? new File([blob], file.name.replace(/\.[^.]+$/, "") + ".jpg", { type: "image/jpeg" }) : file;
  } catch { return file; }
}
const aviso = (t, tipo = "") => { estado.textContent = t; estado.className = "note " + tipo; };
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!$("#cDesc").value.trim()) { aviso("Cuéntanos un poco qué pieza necesitas.", "err"); $("#cDesc").focus(); return; }
  if (!$("#cEmail").value.trim() || !$("#cEmail").checkValidity()) { aviso("Pon tu correo para que podamos contestarte.", "err"); $("#cEmail").focus(); return; }
  enviar.disabled = true; enviar.textContent = "Enviando…"; aviso("Enviando tu pedido…");
  try {
    const datos = new FormData(form);
    datos.set("t", String(abierto));
    for (const f of [...fotosIn.files].slice(0, 3)) datos.append("fotos", await reducir(f));
    const r = await fetch("/api/pedido", { method: "POST", body: datos });
    const res = await r.json().catch(() => ({}));
    if (!r.ok || !res.ok) throw new Error(res.error || "No se ha podido enviar.");
    const origenEnviado = $("#cOrigen").value;
    form.reset(); $("#cOrigen").value = desdeWallapop ? "Wallapop" : "Formulario a medida"; infoFotos(); abierto = Date.now();
    aviso("¡Recibido! Te contestamos por correo lo antes posible.", "ok");
    window.cuentaClic?.("pedido_enviado", origenEnviado);
  } catch (err) {
    aviso(`${err.message} Si sigue fallando, escríbenos a ${EMAIL}.`, "err");
  } finally {
    enviar.disabled = false; enviar.textContent = "Enviar pedido";
  }
});

/* ---------------- apariciones ---------------- */
if (!REDUCE) {
  $$(".reveal").forEach((el) => gsap.to(el, { opacity: 1, y: 0, duration: 1.1, ease: "power3.out", scrollTrigger: { trigger: el, start: "top 88%" } }));
} else $$(".reveal").forEach((el) => { el.style.opacity = 1; el.style.transform = "none"; });

/* =====================================================================
   ESCENA 3D: la impresora
   ===================================================================== */
const canvas = $("#gl");
let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
} catch (e) { renderer = null; }

const preTemp = $("#preTemp"), preBar = $("#preBar");
function finishPreloader(cb) {
  const o = { v: 0 };
  gsap.to(o, { v: 1, duration: REDUCE ? 0.1 : 1.3, ease: "power2.inOut",
    onUpdate: () => { preTemp.textContent = Math.round(20 + o.v * 195) + " °C"; preBar.style.width = o.v * 100 + "%"; },
    onComplete: () => { $("#pre").classList.add("done"); cb && cb(); } });
}
function introText() {
  if (REDUCE) { $$(".hero-copy h1 em").forEach((e) => (e.style.transform = "none")); $("#heroP").style.opacity = 1; $("#hint").style.opacity = 1; return; }
  gsap.fromTo(".hero-copy h1 em", { y: 0, yPercent: 105 }, { y: 0, yPercent: 0, duration: 1.2, ease: "expo.out", stagger: 0.09, delay: 0.1 });
  gsap.to("#heroP", { opacity: 1, duration: 1, delay: 0.6 });
  gsap.to("#hint", { opacity: 1, duration: 1, delay: 0.9 });
}

if (!renderer) {
  document.documentElement.classList.add("no-gl");
  $("#story").style.height = "auto";
  finishPreloader(introText);
} else {
  initScene();
}

function initScene() {
  const DPR = Math.min(devicePixelRatio, isMobile() ? 1.5 : 1.75);
  renderer.setPixelRatio(DPR);
  renderer.localClippingEnabled = true;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = !isMobile();
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const INK = new THREE.Color("#0d0e10");
  renderer.setClearColor(INK);

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(INK, 7, 17);
  const camera = new THREE.PerspectiveCamera(34, 1, 0.05, 60);

  /* luces */
  scene.add(new THREE.HemisphereLight("#cfd6ff", "#1a1410", 0.55));
  const key = new THREE.DirectionalLight("#fff1e0", 2.4);
  key.position.set(-3.2, 5.5, 3.6);
  key.castShadow = true; key.shadow.mapSize.set(1024, 1024);
  Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 16 });
  key.shadow.bias = -0.0008; key.shadow.normalBias = 0.02;
  scene.add(key);
  const rim = new THREE.DirectionalLight("#7aa2ff", 1.3); rim.position.set(4, 2.5, -4); scene.add(rim);
  const hotLight = new THREE.PointLight("#ff6a1a", 0, 1.6, 2); scene.add(hotLight);
  const signLight = new THREE.PointLight("#ffb35c", 0, 3, 2); scene.add(signLight);

  /* suelo y cama */
  const floor = new THREE.Mesh(new THREE.CircleGeometry(14, 64), new THREE.MeshStandardMaterial({ color: "#111216", roughness: 1 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.045; floor.receiveShadow = true; scene.add(floor);
  const plateTex = (() => {
    const c = document.createElement("canvas"); c.width = c.height = 1024; const g = c.getContext("2d");
    g.fillStyle = "#1c1d22"; g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(255,255,255,${Math.random() * 0.035})`; g.fillRect(Math.random() * 1024, Math.random() * 1024, 2, 2); }
    g.strokeStyle = "rgba(255,255,255,.06)"; g.lineWidth = 1;
    for (let i = 0; i <= 16; i++) { const p = 32 + i * 60; g.beginPath(); g.moveTo(p, 32); g.lineTo(p, 992); g.stroke(); g.beginPath(); g.moveTo(32, p); g.lineTo(992, p); g.stroke(); }
    g.strokeStyle = "#ff6a1a"; g.lineWidth = 4;
    [[32, 32, 1, 1], [992, 32, -1, 1], [32, 992, 1, -1], [992, 992, -1, -1]].forEach(([x, y, sx, sy]) => { g.beginPath(); g.moveTo(x + 50 * sx, y); g.lineTo(x, y); g.lineTo(x, y + 50 * sy); g.stroke(); });
    g.fillStyle = "rgba(255,106,26,.55)"; g.font = "bold 22px monospace"; g.fillText("3DPARTS · 220 × 220", 56, 975);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
  })();
  const plate = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.04, 3.2),
    [0, 1, 2, 3, 4, 5].map((i) => new THREE.MeshStandardMaterial(i === 2 ? { map: plateTex, roughness: 0.75, metalness: 0.1 } : { color: "#15161a", roughness: 0.6 })));
  plate.position.y = -0.02; plate.receiveShadow = true; scene.add(plate);

  /* impresora: guías, travesaño y hotend */
  const printer = new THREE.Group(); scene.add(printer);
  const alu = new THREE.MeshStandardMaterial({ color: "#2a2c31", roughness: 0.45, metalness: 0.6 });
  const railGeo = new THREE.BoxGeometry(0.07, 3.2, 0.07);
  const frameZ = new THREE.Group(); printer.add(frameZ);
  [-2.1, 2.1].forEach((x) => { const r = new THREE.Mesh(railGeo, alu); r.position.set(x, 1.55, 0); r.castShadow = true; frameZ.add(r); });
  const gantry = new THREE.Mesh(new THREE.BoxGeometry(4.3, 0.06, 0.06), alu); gantry.castShadow = true; frameZ.add(gantry);
  const hotend = new THREE.Group(); printer.add(hotend);
  {
    const dark = new THREE.MeshStandardMaterial({ color: "#1b1c20", roughness: 0.5, metalness: 0.3 });
    const orangeM = new THREE.MeshStandardMaterial({ color: "#ff6a1a", roughness: 0.5 });
    const brass = new THREE.MeshStandardMaterial({ color: "#d2a54a", roughness: 0.3, metalness: 0.9 });
    const alumi = new THREE.MeshStandardMaterial({ color: "#9aa0a8", roughness: 0.35, metalness: 0.8 });
    const add = (geo, mat, x, y, z) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; hotend.add(m); return m; };
    add(new THREE.ConeGeometry(0.032, 0.06, 20).rotateX(Math.PI), brass, 0, 0.03, 0);
    add(new THREE.BoxGeometry(0.15, 0.08, 0.13), alumi, 0, 0.1, 0);
    for (let i = 0; i < 6; i++) add(new THREE.CylinderGeometry(0.07, 0.07, 0.012, 24), alumi, 0, 0.17 + i * 0.03, 0);
    add(new THREE.BoxGeometry(0.34, 0.36, 0.05), dark, 0, 0.24, -0.11);
    add(new THREE.BoxGeometry(0.2, 0.2, 0.06), orangeM, 0, 0.24, 0.11);
    add(new THREE.BoxGeometry(0.06, 0.16, 0.12), dark, 0.15, 0.1, 0.02);
  }

  /* ---------- piezas ---------- */
  const decode = (m) => {
    const raw = Uint8Array.from(atob(m.p), (c) => c.charCodeAt(0));
    const q = new Int16Array(raw.buffer);
    const pos = new Float32Array(q.length);
    for (let i = 0; i < q.length; i++) pos[i] = ((q[i] + 32500) * m.s + m.o[i % 3]) * 0.01;
    const ir = Uint8Array.from(atob(m.i), (c) => c.charCodeAt(0));
    const idx = m.i32 ? new Uint32Array(ir.buffer) : new Uint16Array(ir.buffer);
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeVertexNormals(); g.computeBoundingBox();
    return g;
  };
  const GEO = {}; for (const k in MODELS) GEO[k] = decode(MODELS[k]);

  const HOT = new THREE.Color("#ff6a1a");
  function printable(name, color, opts = {}) {
    const u = { uH: { value: 100 }, uHot: { value: 0 } };
    const plane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 100);
    const mat = new THREE.MeshStandardMaterial({ color, roughness: opts.rough ?? 0.55, metalness: 0.02, flatShading: true, clippingPlanes: [plane], clipShadows: true });
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uH = u.uH; sh.uniforms.uHot = u.uHot;
      sh.vertexShader = "varying vec3 vWP;\n" + sh.vertexShader.replace("#include <project_vertex>", "#include <project_vertex>\n vWP = (modelMatrix * vec4(transformed,1.0)).xyz;");
      sh.fragmentShader = "uniform float uH; uniform float uHot; varying vec3 vWP;\n" + sh.fragmentShader.replace("#include <emissivemap_fragment>",
        "#include <emissivemap_fragment>\n float band = smoothstep(uH-0.05, uH-0.001, vWP.y) * uHot;\n totalEmissiveRadiance += vec3(1.0,0.36,0.07) * band * 2.2;");
    };
    const front = new THREE.Mesh(GEO[name], mat); front.castShadow = true; front.receiveShadow = true;
    const back = new THREE.Mesh(GEO[name], new THREE.MeshBasicMaterial({ color: HOT, side: THREE.BackSide, clippingPlanes: [plane], toneMapped: false }));
    const g = new THREE.Group(); g.add(front, back);
    g.userData = { plane, u, mats: [mat, back.material] };
    return g;
  }
  const setClip = (g, h) => { g.userData.plane.constant = h; g.userData.u.uH.value = h; };
  const setHot = (g, v) => { g.userData.u.uHot.value = v; g.userData.mats[1].color.copy(HOT).multiplyScalar(0.4 + 0.8 * v); };

  // logo
  const logo = printable("logo", "#ff6a1a", { rough: 0.4 });
  // expositor
  const expo = printable("expositor", "#ecebe5");
  // soporte
  const sop = printable("soporte", "#25262b", { rough: 0.45 });
  // letrero
  const letF = printable("letrero_f", "#1d1d21", { rough: 0.5 });
  const letGlowMat = new THREE.MeshBasicMaterial({ color: "#151517", toneMapped: false });
  const letGlow = new THREE.Mesh(GEO.letrero_glow, letGlowMat); letGlow.position.y = 0.0025; letGlow.scale.y = 2.8; letF.add(letGlow);
  const letD = new THREE.Mesh(GEO.letrero_d, new THREE.MeshStandardMaterial({ color: "#f6f4ee", roughness: 0.9, emissive: "#ffb35c", emissiveIntensity: 0 }));
  const letB = new THREE.Mesh(GEO.letrero_b, new THREE.MeshStandardMaterial({ color: "#1d1d21", roughness: 0.5, flatShading: true }));
  letB.rotation.x = Math.PI; letD.castShadow = letB.castShadow = true;
  letF.add(letD, letB);
  const letrero = new THREE.Group(); letrero.add(letF);
  // gridfinity
  const gfBase = printable("gf_base", "#3b4047", { rough: 0.6 });
  const binMat = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.5, flatShading: true });
  const bins = [
    ["gf_2x2", "#ff6a1a", -0.42, -0.42], ["gf_2x1", "#f2c14e", 0.42, -0.63], ["gf_2x1", "#f2c14e", -0.42, 0.63],
    ["gf_1x1", "#5aa9e6", 0.21, 0.63], ["gf_1x1", "#5aa9e6", 0.63, 0.63], ["gf_1x1", "#7bc47f", 0.21, 0.21], ["gf_1x1", "#7bc47f", 0.63, 0.21],
  ].map(([n, c, x, z]) => { const m = new THREE.Mesh(GEO[n], binMat(c)); m.position.set(x, 0.003, z); m.castShadow = true; m.receiveShadow = true; m.userData.home = new THREE.Vector3(x, 0.003, z); return m; });
  const grid = new THREE.Group(); grid.add(gfBase, ...bins);
  // engranajes
  const gearOld = new THREE.Mesh(GEO.gear_roto, new THREE.MeshStandardMaterial({ color: "#7d8089", roughness: 0.7, flatShading: true }));
  gearOld.castShadow = true;
  const gearNew = printable("gear_nuevo", "#f3efe6", { rough: 0.5 });
  const gears = new THREE.Group(); gears.add(gearOld, gearNew);

  [logo, expo, sop, letrero, grid, gears].forEach((g) => { g.visible = false; scene.add(g); });

  const H = (k) => MODELS[k].size[1] * 0.01; // altura de impresión (unidades)
  const SZ = (k) => MODELS[k].size.map((v) => v * 0.01);

  /* estantería (mientras se imprime lo siguiente) y colocación final */
  const T = (p, r = 0, s = 1) => ({ p, r, s });
  const ORIGIN = T([0, 0, 0]);
  let SHELF, FINAL;
  function buildSlots() {
    SHELF = {
      logo: T([0, 1.2, -7.5], 0, 1.2), expo: T([-3.2, 0, -6.2], 0.3), sop: T([-1.4, 0, -5.6], -Math.PI / 2 + 0.3, 1.2),
      letrero: T([0.4, 0, -6.6]), grid: T([3.0, 0, -6.0], -0.3), gears: T([1.6, 0, -5.4], 0.2),
    };
    FINAL = isMobile() ? {
      logo: T([0, 1.55, -2.2], 0, 0.85), letrero: T([0, 0, -0.95], 0, 0.9), expo: T([-0.58, 0, 0.3], 0.35, 0.58),
      grid: T([0.7, 0, 0.32], -0.35, 0.55), sop: T([-0.55, 0, 1.4], -Math.PI / 2 + 0.35, 1.1), gears: T([0.6, 0, 1.45], 0.2, 0.75),
    } : {
      logo: T([0, 1.3, -1.25], 0, 1.1), letrero: T([0, 0, -0.55]), expo: T([-2.25, 0, -0.2], 0.35),
      grid: T([2.25, 0, -0.1], -0.35), sop: T([-0.95, 0, 0.95], -Math.PI / 2 + 0.35, 1.2), gears: T([0.95, 0, 1.0], 0.2),
    };
  }
  buildSlots();
  const tmpV = new THREE.Vector3();
  function move(g, a, b, k, hop = 0.35) {
    const e = ease(k);
    g.position.set(lerp(a.p[0], b.p[0], e), lerp(a.p[1], b.p[1], e) + Math.sin(e * Math.PI) * hop, lerp(a.p[2], b.p[2], e));
    g.rotation.y = lerp(a.r, b.r, e);
    g.scale.setScalar(lerp(a.s, b.s, e));
  }
  function stage2(g, key, kOut, kFinal, base = ORIGIN) {
    if (kFinal > 0) move(g, SHELF[key], FINAL[key], kFinal, 0.25);
    else move(g, base, SHELF[key], kOut, 0.5);
  }

  /* ---------- cámara ---------- */
  let W = 1, Hh = 1;
  const fit = (w, h, aspect) => { const t = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)); return Math.max((h / 2) / t, (w / 2) / (t * aspect)); };
  function frame(center, w, h, dir, mode) {
    const a = W / Hh, mob = isMobile();
    let ww = w, hh = h;
    if (mode === "side" && !mob) ww = w / 0.54;
    if (mob && mode !== "hero") hh = h / (mode === "final" ? 0.5 : 0.52);
    if (mode === "hero") hh = h / (mob ? 0.5 : 0.62);
    const d = fit(ww * 1.3, hh * 1.3, a) + 0.35;
    const tgt = new THREE.Vector3(...center);
    const t = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    const visH = 2 * t * d, visW = visH * a;
    if (mode === "side" && !mob) tgt.x -= visW * 0.2;
    if (mob && mode !== "hero") tgt.y -= visH * 0.2;
    if (mode === "hero") tgt.y -= visH * (mob ? 0.2 : 0.27);
    if (mode === "final") tgt.y -= visH * (mob ? 0.17 : 0.2);
    const dv = new THREE.Vector3(...dir).normalize().multiplyScalar(d);
    return { pos: tgt.clone().add(dv), tgt };
  }
  let KEYS = [];
  function buildKeys() {
    KEYS = [
      frame([0, 0.16, 0], isMobile() ? 2.6 : 3.3, 0.5, [0, 0.3, 1], "hero"),
      frame([0, 0.5, 0], 1.85, 1.1, [0.45, 0.5, 1], "side"),
      frame([0, 0.48, 0], 1.1, 1.0, [1, 0.35, 0.65], "side"),
      frame([0, 0.38, -0.15], 2.05, 0.85, [0.22, 0.42, 1], "side"),
      frame([0, 0.1, 0], 1.75, 1.0, [0.35, 1.05, 1], "side"),
      frame([-0.2, 0.06, 0], 2.1, 0.7, [0.3, 1.0, 1], "side"),
      isMobile() ? frame([0, 0.55, 0.1], 2.3, 2.6, [0, 0.95, 1], "final") : frame([0, 0.6, 0.05], 6.3, 2.2, [0, 0.45, 1], "final"),
    ];
  }

  /* ---------- texto / HUD ---------- */
  const chaps = $$(".chap"), hud = $("#hud"), dots = $$("#dots i"), heroCopy = $("#heroCopy");
  const hLayer = $("#hLayer"), hTemp = $("#hTemp"), hBed = $("#hBed"), hPct = $("#hPct"), hBar = $("#hBar");
  const LAYERS = [H("logo"), H("expositor"), H("soporte"), H("letrero_f"), H("gf_base"), H("gear_nuevo")].map((h) => Math.round((h * 100) / 0.2));

  /* ---------- línea de tiempo ---------- */
  const HERO_END = 0.07, CH = 0.142, FINAL_START = HERO_END + CH * 5; // 0.78
  let P = 0, Pt = 0, intro = REDUCE ? 1 : 0, started = false, time = 0;
  const st = ScrollTrigger.create({ trigger: "#story", start: "top top", end: "bottom bottom", onUpdate: (s) => (Pt = s.progress) });
  if (REDUCE) { $("#story").style.height = "100vh"; }

  const nozzle = new THREE.Vector3(1.2, 1.2, 0.6), nozzleT = new THREE.Vector3();
  let printing = false, temp = 215;

  function update(dt) {
    time += dt;
    P = REDUCE ? 1 : lerp(P, Pt, 1 - Math.pow(0.0001, dt));
    if (started && intro < 1) intro = Math.min(1, intro + dt / 2.8);
    const introK = Math.max(intro, seg(P, 0, HERO_END));
    let camFrom, camTo, camK = 1, hudPct = 0, hudLayers = 0, hudIdx = -1;
    printing = false;
    nozzleT.set(1.25, 1.35, 0.7);

    // ---- logo (intro) ----
    logo.visible = true;
    const logoPrint = clamp(introK);
    const kLogoOut = seg(P, HERO_END, HERO_END + CH * 0.16);
    setClip(logo, logoPrint < 1 ? logoPrint * H("logo") + 0.0005 : 100);
    setHot(logo, logoPrint < 1 ? 1 : clamp(1 - seg(P, 0, HERO_END) * 2));
    const kFinal = seg(P, FINAL_START, FINAL_START + 0.1);
    stage2(logo, "logo", kLogoOut, kFinal);
    if (logoPrint < 1) { printing = true; tmpV.set(Math.sin(time * 5.5) * 0.95, logoPrint * H("logo"), Math.sin(time * 9.0) * 0.05); nozzleT.copy(tmpV); hudPct = logoPrint; hudLayers = Math.round(logoPrint * LAYERS[0]); hudIdx = 0; }

    // ---- capítulos ----
    const pieces = [
      { g: expo, k: "expositor", slot: "expo", half: [0.88, 0.8] },
      { g: sop, k: "soporte", slot: "sop", half: [0.28, 0.14], printRot: -0.6 },
      { g: letrero, k: "letrero_f", slot: "letrero", half: [0.95, 0.38] },
      { g: grid, k: "gf_base", slot: "grid", half: [0.8, 0.8] },
      { g: gears, k: "gear_nuevo", slot: "gears", half: [0.38, 0.38] },
    ];
    let active = -1, tAct = 0;
    pieces.forEach((pc, i) => {
      const s0 = HERO_END + i * CH, t = (P - s0) / CH;
      const g = pc.g;
      if (t < 0) { g.visible = false; return; }
      g.visible = true;
      const tc = clamp(t);
      if (t <= 1) { active = i; tAct = tc; }
      const pr = seg(tc, 0.12, i === 3 ? 0.45 : 0.7);
      const target = i === 2 ? letF : i === 4 ? gearNew : i === 3 ? gfBase : g;
      setClip(target, pr < 1 ? pr * H(pc.k) + 0.0005 : 100);
      setHot(target, pr < 1 ? (pr > 0 ? 1 : 0) : clamp(1 - seg(tc, 0.7, 0.85)));
      if (pr > 0 && pr < 1) {
        printing = true; hudPct = pr; hudLayers = Math.round(pr * LAYERS[i + 1]); hudIdx = i + 1;
        const [hx, hz] = pc.half;
        nozzleT.set(Math.sin(time * 6.1) * hx, pr * H(pc.k), Math.sin(time * 3.3 + 1) * hz);
        if (i === 1) { const c = Math.cos(-0.6), s = Math.sin(-0.6); const x = nozzleT.x, z = nozzleT.z; nozzleT.x = x * c + z * s; nozzleT.z = -x * s + z * c; }
      } else if (t <= 1 && pr >= 1) { hudPct = 1; hudLayers = LAYERS[i + 1]; hudIdx = i + 1; }

      // animaciones propias
      if (i === 2) {
        const up = ease(seg(tc, 0.7, 0.82));
        letF.rotation.order = "ZYX"; letF.rotation.set(-Math.PI / 2 * up, 0, Math.PI * up); letF.position.y = 0.4 * up + Math.sin(up * Math.PI) * 0.25;
        const fly = easeOut(seg(tc, 0.74, 0.86));
        letD.visible = letB.visible = tc > 0.72;
        letD.position.y = lerp(1.2, 0.0205, fly); letB.position.y = lerp(1.8, 0.325, easeOut(seg(tc, 0.77, 0.9)));
        const on = seg(tc, 0.86, 0.94) * (0.85 + 0.15 * Math.sin(time * 3));
        letGlowMat.color.set("#151517").lerp(new THREE.Color("#ffd9a8").multiplyScalar(2.2), on);
        letD.material.emissiveIntensity = on * 0.6;
        signLight.intensity = on * 2.5; signLight.position.set(g.position.x, g.position.y + 0.45, g.position.z + 0.5);
      }
      if (i === 3) {
        bins.forEach((b, j) => {
          const k = easeOut(seg(tc, 0.48 + j * 0.035, 0.6 + j * 0.035));
          b.visible = k > 0; b.position.y = b.userData.home.y + (1 - k) * 1.4;
          b.rotation.y = (1 - k) * 0.6;
        });
      }
      if (i === 4) {
        const k = easeOut(seg(tc, 0.0, 0.14));
        gearOld.position.set(-0.95, (1 - k) * 0.8, 0.05); gearOld.rotation.y = (1 - k) * 1.2 + 0.3;
        gearNew.position.set(0, 0, 0);
        if (tc > 0.72) { const sp = seg(tc, 0.72, 0.85); gearNew.rotation.y = sp * Math.PI * 0.5; gearNew.position.y = Math.sin(sp * Math.PI) * 0.12; }
        else gearNew.rotation.y = 0;
      }
      // salida a su sitio
      const kOut = seg(t, 0.86, 1.0);
      stage2(g, pc.slot, kOut, kFinal, T([0, 0, 0], pc.printRot ?? 0, 1));
      if (i === 4 && kOut > 0) { gearOld.position.x = lerp(-0.95, -0.75, kOut); }
    });

    // ---- cámara ----
    const cr = THREE.MathUtils;
    if (P < HERO_END) { camFrom = KEYS[0]; camTo = KEYS[0]; camK = 1; }
    else if (P < FINAL_START) {
      const i = active < 0 ? 0 : active;
      camFrom = KEYS[i]; camTo = KEYS[i + 1]; camK = ease(seg(tAct, 0, 0.16));
    } else { camFrom = KEYS[5]; camTo = KEYS[6]; camK = ease(seg(P, FINAL_START, FINAL_START + 0.12)); }
    const cp = camFrom.pos.clone().lerp(camTo.pos, camK), ct = camFrom.tgt.clone().lerp(camTo.tgt, camK);
    // pequeña órbita y parallax
    const orb = (P >= FINAL_START ? Math.sin(time * 0.25) * 0.35 : (P - 0.5) * 0.25);
    const off = cp.clone().sub(ct).applyAxisAngle(new THREE.Vector3(0, 1, 0), REDUCE ? 0 : orb);
    camera.position.copy(ct).add(off);
    if (!isMobile() && !REDUCE) { camera.position.x += (mx / innerWidth - 0.5) * 0.18; camera.position.y += (my / innerHeight - 0.5) * -0.1; }
    camera.lookAt(ct);
    const cd = camera.position.distanceTo(ct);
    const fin = seg(P, FINAL_START, FINAL_START + 0.08);
    scene.fog.near = cd * lerp(0.9, 1.05, fin); scene.fog.far = cd * lerp(1.7, 2.6, fin);

    // ---- impresora ----
    const lift = ease(seg(P, FINAL_START - 0.02, FINAL_START + 0.08));
    printer.position.y = lift * 3.5;
    printer.visible = lift < 0.999;
    nozzle.lerp(nozzleT, 1 - Math.pow(0.0005, dt));
    hotend.position.copy(nozzle);
    gantry.position.set(0, nozzle.y + 0.34, -0.08);
    frameZ.position.z = nozzle.z;
    hotLight.position.copy(nozzle).add(tmpV.set(0, 0.02, 0));
    hotLight.intensity = lerp(hotLight.intensity, printing ? 1.6 + Math.random() * 0.4 : 0, 0.2);
    temp = lerp(temp, printing ? 215 : 60, printing ? 0.2 : 0.02);

    // ---- textos ----
    const heroO = 1 - seg(P, 0.01, 0.05);
    heroCopy.style.opacity = heroO; heroCopy.style.transform = `translateY(${(1 - heroO) * -40}px)`;
    chaps.forEach((c, i) => {
      let o;
      if (i < 5) { const t = (P - (HERO_END + i * CH)) / CH; o = seg(t, 0.06, 0.16) * (1 - seg(t, 0.84, 0.95)); }
      else o = seg(P, FINAL_START + 0.06, FINAL_START + 0.12);
      if (REDUCE) o = i === 5 ? 1 : 0;
      c.style.opacity = o;
      c.style.pointerEvents = o > 0.5 ? "auto" : "none";
      const y = (1 - o) * 30;
      if (isMobile() || i === 5) c.style.transform = (i === 5 && !isMobile() ? "translateX(-50%) " : "") + `translateY(${y}px)`;
      else c.style.transform = `translateY(calc(-50% + ${y}px))`;
    });
    const showHud = P > 0.01 && P < FINAL_START + 0.02 ? 1 : (intro < 1 && started ? 1 : 0);
    hud.style.opacity = showHud; $("#dots").style.opacity = P > 0.03 ? 1 : 0;
    const idx = P >= FINAL_START ? 5 : active;
    dots.forEach((d, i) => d.classList.toggle("on", i === idx));
    if (hudIdx >= 0) {
      const tot = LAYERS[hudIdx];
      hLayer.textContent = `${String(hudLayers).padStart(3, "0")} / ${String(tot).padStart(3, "0")}`;
      hPct.textContent = Math.round(hudPct * 100) + " %"; hBar.style.width = hudPct * 100 + "%";
    }
    hTemp.textContent = Math.round(temp) + " °C"; hTemp.classList.toggle("hot", temp > 150);
    hBed.textContent = "60 °C";
  }

  /* ---------- tamaño y bucle ---------- */
  const stageEl = $(".stage");
  function resize() {
    W = stageEl.clientWidth; Hh = stageEl.clientHeight;
    renderer.setSize(W, Hh, false);
    camera.aspect = W / Hh; camera.updateProjectionMatrix();
    buildSlots(); buildKeys();
  }
  addEventListener("resize", resize); resize();

  let visible = true;
  new IntersectionObserver(([e]) => (visible = e.isIntersecting), { rootMargin: "100px" }).observe($("#story"));
  let last = performance.now();
  function loop(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (visible) { update(dt); renderer.render(scene, camera); }
    requestAnimationFrame(loop);
  }
  // primer render y arranque
  update(0.016); renderer.render(scene, camera);
  requestAnimationFrame(loop);
  finishPreloader(() => { started = true; introText(); });
  window.__3dp = { scene, camera, setP: (v) => { Pt = v; P = v; } };
}
