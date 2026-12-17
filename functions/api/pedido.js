// /api/pedido: pasa el formulario al Worker 3dparts-pedidos, que manda el correo.
const PERMITIDOS = /^https:\/\/((www\.)?3dparts\.es|([a-z0-9-]+\.)?3dparts\.pages\.dev)$/;

export async function onRequestPost({ request, env }) {
  const origen = request.headers.get("origin") || "";
  if (!PERMITIDOS.test(origen)) return new Response(JSON.stringify({ ok: false, error: "Origen no permitido" }), { status: 403, headers: { "content-type": "application/json" } });
  const largo = Number(request.headers.get("content-length") || 0);
  if (largo > 14 * 1024 * 1024) return new Response(JSON.stringify({ ok: false, error: "Las fotos ocupan demasiado." }), { status: 413, headers: { "content-type": "application/json" } });
  return env.PEDIDOS.fetch(new Request("https://pedidos.interno/", { method: "POST", headers: request.headers, body: request.body }));
}
