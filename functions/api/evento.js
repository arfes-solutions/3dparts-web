// /api/evento: cuenta clics en los botones importantes (Pedir, Wallapop, correo...).
// Se guardan en Workers Analytics Engine (dataset clics_3dparts, binding CLICS del proyecto de Pages).
// No guarda IPs ni nada que identifique a la persona: solo qué botón, en qué página y el país.
const PERMITIDOS = /^https:\/\/((www\.)?3dparts\.es|([a-z0-9-]+\.)?3dparts\.pages\.dev)$/;
const EVENTOS = new Set(["pedir", "letrero", "ir_a_pedido", "pedido_enviado", "wallapop", "correo"]);
const corta = (v, n) => String(v ?? "").replace(/\s+/g, " ").trim().slice(0, n);

export async function onRequestPost({ request, env }) {
  if (!PERMITIDOS.test(request.headers.get("origin") || "")) return new Response(null, { status: 403 });
  let d;
  try { d = JSON.parse((await request.text()).slice(0, 2000)); } catch { return new Response(null, { status: 400 }); }
  const evento = corta(d.e, 30);
  if (!EVENTOS.has(evento)) return new Response(null, { status: 400 });
  env.CLICS?.writeDataPoint({
    indexes: [evento],
    blobs: [evento, corta(d.d, 120), corta(d.p, 120), corta(request.cf?.country, 4)],
    doubles: [1],
  });
  return new Response(null, { status: 204 });
}
