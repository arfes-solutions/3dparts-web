// Cuenta clics en los botones importantes (se ven con tools/clics.sh). No usa cookies.
(() => {
  const cuenta = (e, d = "") => {
    try {
      const datos = JSON.stringify({ e, d: String(d).slice(0, 120), p: location.pathname });
      if (!(navigator.sendBeacon && navigator.sendBeacon("/api/evento", datos)))
        fetch("/api/evento", { method: "POST", body: datos, keepalive: true }).catch(() => {});
    } catch {}
  };
  window.cuentaClic = cuenta;
  document.addEventListener("click", (ev) => {
    const a = ev.target.closest("a,button");
    if (!a) return;
    const href = a.getAttribute("href") || "";
    if (a.hasAttribute("data-mail")) cuenta("pedir", a.dataset.mail.replace(/^Hola, quiero (el |la )?/, ""));
    else if (a.id === "signOrder") cuenta("letrero", document.getElementById("signText")?.textContent || "");
    else if (a.hasAttribute("data-wallapop") || href.includes("wallapop.com")) cuenta("wallapop");
    else if (href.startsWith("mailto:")) cuenta("correo");
    else if (href.endsWith("#a-medida")) cuenta("ir_a_pedido", a.textContent.trim());
  }, true);
})();
