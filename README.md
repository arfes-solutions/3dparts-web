# 3dparts.es

Web de **3DPARTS**: piezas, repuestos y regalos impresos en 3D bajo pedido (Bizkaia). Se vende en Wallapop (perfil «3Dparts.es») y la web sirve de escaparate, para pedidos a medida y para captar búsquedas de Google con el blog.

## Estructura

```
site/            Web estática que se publica tal cual (raíz del dominio)
  index.html     Portada: historia 3D con scroll, catálogo, configurador de letreros, a medida, blog
  assets/app.js  Toda la lógica (three.js + GSAP ScrollTrigger + Lenis). Arriba: EMAIL y WALLAPOP
  assets/models.js  Geometría de las piezas (generada por tools/prep_models.py, no editar a mano)
  assets/vendor/ three 0.170, gsap, ScrollTrigger, lenis (autoalojados, sin CDN)
  blog/          Artículos SEO (generados por tools/build_blog.py)
  sitemap.xml, robots.txt
functions/api/pedido.js  Función de Pages: recibe el formulario de pedido y lo pasa al Worker
workers/pedidos/ Worker «3dparts-pedidos»: manda el pedido (con fotos) por correo
                 Desplegar: cd workers/pedidos && npx wrangler deploy
piezas/          Diseño paramétrico de las piezas que se venden
  geo.py         Geometría (trimesh + manifold3d): expositor, soporte mando, letrero, Gridfinity
  stl/           STL listos para imprimir en la Ender 3 (cama 220×220, sin soportes)
  img/           Renders para los anuncios de Wallapop
  generar_letrero.py  Letrero personalizado: python piezas/generar_letrero.py "Lucía" 180
  LEEME.md       Ajustes de impresión de cada pieza
tools/
  prep_models.py Regenera site/assets/models.js desde piezas/geo.py
  build_blog.py  Regenera site/blog/*.html, las 3 últimas guías de la portada, sitemap.xml y robots.txt (artículos nuevos en articulos_*.py)
  SEMANAL.md     Pasos de la tarea semanal que escribe y publica los artículos
  temas.md       Lista de temas pendientes y publicados del blog
```

Dependencias Python: `pip install trimesh manifold3d shapely matplotlib pillow numpy scipy fonttools brotli`

## Cómo funciona la portada

`#story` mide ~760vh con un canvas `sticky`. El progreso del scroll (0–1) mueve la escena:
- 0–0,07: «3DPARTS» se imprime solo al cargar (intro).
- 5 capítulos de 0,142 cada uno: expositor, soporte, letrero (se levanta, se monta y se enciende), Gridfinity (caen las cajas) y engranaje nuevo junto al roto.
- 0,78–1: la impresora sube y todas las piezas se colocan juntas.

La impresión capa a capa es un plano de recorte (`clippingPlanes`) + cara trasera naranja (sección «fundida») + banda emisiva en el shader. Móvil con encuadres y colocación final propios; `prefers-reduced-motion` muestra la escena final estática.

## Pendiente

- [x] Sin WhatsApp. Pedidos por formulario en la web (`#a-medida`): el cliente pone su correo y hasta 3 fotos; llega al correo `DESTINO` de `workers/pedidos/wrangler.toml` con las fotos adjuntas y «Responder» va al cliente. Los botones «Pedir» y el configurador de letreros rellenan el formulario. Antispam: campo trampa + mínimo 3 s. Envía con Cloudflare Email Routing (remitente web@3dparts.es).
- [x] Enlace al perfil de Wallapop (`WALLAPOP` en el mismo archivo).
- [x] Correo contacto@3dparts.es → tu Gmail (Cloudflare Email Routing, SPF de Cloudflare).
- [x] Probado en un móvil Android real: va bien.
- [x] Desplegar en Cloudflare Pages: proyecto `3dparts`, conectado a este repo de GitHub (salida `site/`, sin build). `main` → https://3dparts.pages.dev; cada rama tiene su vista previa en `<rama>.3dparts.pages.dev`.
- [x] Dominio 3dparts.es (registrado en DonDominio, DNS en Cloudflare) conectado al proyecto `3dparts`, www.3dparts.es redirige (301) a 3dparts.es con una Redirect Rule de Cloudflare.
- [ ] Sustituir los renders del catálogo por fotos reales cuando estén impresas.
- [x] Blog automático: tarea programada semanal que sigue `tools/SEMANAL.md` y saca los temas de `tools/temas.md` (2 artículos por semana). Para proponer temas, añádelos arriba en `tools/temas.md`.
- [x] Alta en Google Search Console (propiedad de dominio) y sitemap enviado.
- [x] Contador de clics (sin cookies): `site/assets/clics.js` → `functions/api/evento.js` → Analytics Engine (`clics_3dparts`). Cuenta «Pedir», letrero, «Pedir presupuesto», pedidos enviados, Wallapop y correo. Ver con `tools/clics.sh [días]`; sale también en el resumen semanal.

## Normas a recordar

- Wallapop prohíbe promocionar webs externas en los anuncios: no poner el enlace a 3dparts.es en las descripciones.
- No fabricar piezas de seguridad de coche (frenos, dirección, cinturones, airbags).
- Etsy solo admite diseños propios del vendedor; todas las piezas de `piezas/` son originales.
