// Recibe los pedidos del formulario de 3dparts.es y los manda por correo a Gmail con las fotos adjuntas.
// Lo llama la función de Pages /api/pedido a través de un service binding (no tiene URL pública).
import { EmailMessage } from "cloudflare:email";

const DE = "web@3dparts.es";
const MAX_FOTOS = 3;
const MAX_FOTO = 5 * 1024 * 1024;   // por foto (el navegador ya las reduce)
const MAX_TOTAL = 12 * 1024 * 1024;

const json = (data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8" } });

const limpia = (v, max) => String(v ?? "").replace(/\r/g, "").trim().slice(0, max);
const b64 = (bytes) => {
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s).replace(/.{76}/g, "$&\r\n");
};
const b64txt = (t) => b64(new TextEncoder().encode(t));
const cabecera = (t) => `=?UTF-8?B?${b64txt(t).replace(/\r\n/g, "")}?=`;
const nombreArchivo = (n, i) => (n || `foto-${i + 1}.jpg`).replace(/[^\w.\-]+/g, "_").slice(-60);

export default {
  async fetch(request, env) {
    if (request.method !== "POST") return json({ ok: false, error: "Método no permitido" }, 405);

    let f;
    try { f = await request.formData(); } catch { return json({ ok: false, error: "Formulario no válido" }, 400); }

    // Antispam: campo trampa vacío y al menos 3 segundos rellenando el formulario
    if (limpia(f.get("web"), 200)) return json({ ok: true });
    const t = Number(f.get("t"));
    if (!t || Date.now() - t < 3000) return json({ ok: false, error: "Espera un momento y vuelve a enviarlo." }, 400);

    const d = {
      origen: limpia(f.get("origen"), 120) || "Formulario a medida",
      tipo: limpia(f.get("tipo"), 80),
      modelo: limpia(f.get("modelo"), 160),
      desc: limpia(f.get("desc"), 3000),
      nombre: limpia(f.get("nombre"), 80),
      zona: limpia(f.get("zona"), 80),
      wallapop: limpia(f.get("wallapop"), 80),
      email: limpia(f.get("email"), 120),
    };
    if (!/^[^\s@<>"]+@[^\s@<>"]+\.[a-z]{2,}$/i.test(d.email)) return json({ ok: false, error: "Revisa tu correo: hace falta para contestarte." }, 400);
    if (d.desc.length < 5) return json({ ok: false, error: "Cuéntanos un poco qué pieza necesitas." }, 400);

    const fotos = f.getAll("fotos").filter((x) => typeof x === "object" && x.size > 0).slice(0, MAX_FOTOS);
    let total = 0;
    for (const x of fotos) {
      if (!/^image\//.test(x.type)) return json({ ok: false, error: "Solo se pueden adjuntar fotos." }, 400);
      if (x.size > MAX_FOTO) return json({ ok: false, error: "Alguna foto es demasiado grande." }, 400);
      total += x.size;
    }
    if (total > MAX_TOTAL) return json({ ok: false, error: "Las fotos ocupan demasiado." }, 400);

    const texto =
`Pedido desde la web 3dparts.es

Desde: ${d.origen}
Tipo: ${d.tipo || "-"}
Marca y modelo: ${d.modelo || "-"}

${d.desc}

Nombre: ${d.nombre || "-"}
Localidad: ${d.zona || "-"}
Wallapop: ${d.wallapop || "-"}
Correo: ${d.email}
Fotos adjuntas: ${fotos.length}

Para contestar, dale a «Responder»: va directo al correo del cliente.`;

    const frontera = "3dp-" + crypto.randomUUID();
    const partes = [
      `--${frontera}\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Transfer-Encoding: base64\r\n\r\n${b64txt(texto)}\r\n`,
    ];
    for (const [i, x] of fotos.entries()) {
      const bytes = new Uint8Array(await x.arrayBuffer());
      const n = nombreArchivo(x.name, i);
      partes.push(`--${frontera}\r\nContent-Type: ${x.type}; name="${n}"\r\nContent-Disposition: attachment; filename="${n}"\r\nContent-Transfer-Encoding: base64\r\n\r\n${b64(bytes)}\r\n`);
    }
    const asunto = `Pedido web: ${d.tipo || d.origen}${d.nombre ? " · " + d.nombre : ""}${d.wallapop ? " · Wallapop " + d.wallapop : ""}`;
    const raw = [
      `From: ${cabecera("Web 3DPARTS")} <${DE}>`,
      `To: <${env.DESTINO}>`,
      `Reply-To: <${d.email}>`,
      `Subject: ${cabecera(asunto)}`,
      `Date: ${new Date().toUTCString()}`,
      `Message-ID: <${crypto.randomUUID()}@3dparts.es>`,
      "MIME-Version: 1.0",
      `Content-Type: multipart/mixed; boundary="${frontera}"`,
      "",
      partes.join("") + `--${frontera}--\r\n`,
    ].join("\r\n");

    try {
      await env.CORREO.send(new EmailMessage(DE, env.DESTINO, raw));
    } catch (e) {
      console.error("send_email", e && e.message);
      return json({ ok: false, error: "No se ha podido enviar. Escríbenos a contacto@3dparts.es." }, 502);
    }
    return json({ ok: true });
  },
};
