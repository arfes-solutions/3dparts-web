# Blog semanal de 3dparts.es

Pasos que sigue la tarea programada cada semana. Se trabaja en la rama `main` del repositorio
`arfes-solutions/3dparts-web`. La web se publica en Cloudflare Pages (proyecto `3dparts`, carpeta `site/`).

## Qué es 3DPARTS

Piezas, repuestos y regalos impresos en 3D bajo pedido desde Bizkaia (Iñigo). Entrega en mano en Bizkaia
o envío a toda España por Wallapop. Contacto: contacto@3dparts.es. Impresora Ender 3, base de unos
22 × 22 cm, PLA y PETG. El blog sirve para que Google traiga a gente que busca un repuesto concreto.

## 1. Escoger los temas

- Lee `tools/temas.md`. Coge los **2 primeros** de «Pendientes».
- Comprueba que no se repiten con nada publicado (mira los `slug` de `tools/build_blog.py` y de `tools/articulos_*.py`).
- Haz 2 o 3 búsquedas web por tema para ver cómo lo busca la gente y qué dudas tiene
  (preguntas frecuentes, nombres que usa: «regatón», «contera», «taco»…). No copies texto de ninguna web.
- Si en las búsquedas aparecen temas buenos que no están en la lista, añádelos al final de «Pendientes»
  (máximo 3 por semana). Que sean piezas concretas que se puedan imprimir y que no sean de seguridad.

## 2. Escribir los artículos

Crea `tools/articulos_AAAA-MM-DD.py` (fecha de hoy; si ya existe, `tools/articulos_AAAA-MM-DD-b.py`) con una lista `ARTS` igual que
`tools/articulos_2026-12-15.py`. Cada artículo tiene:

- `slug`: minúsculas, sin tildes, con guiones, que contenga lo que la gente busca.
- `cat`: Electrodomésticos, Hogar, Coche, Organización, Regalos, Simracing, Guías o Servicio.
- `date`: la fecha de hoy, `AAAA-MM-DD`.
- `title`: lo que escribiría alguien en Google. Máximo unos 65 caracteres.
- `desc`: 140–160 caracteres; el problema y qué va a encontrar en el artículo.
- `img` y `alt`: una de las imágenes de `site/assets/img/` (`repuestos.webp` para electrodomésticos y hogar,
  `coche.webp`, `gridfinity.webp`, `letrero.webp`, `expositor.webp`, `soporte.webp`).
- `lead`: 1–2 frases que vayan al grano.
- `body`: HTML con `<h2>`, `<p>`, `<ul>`/`<ol>`. Entre 400 y 700 palabras.

Cómo escribirlos:

- En castellano de España, claro y cercano, de tú. Frases cortas. Sin relleno ni frases de anuncio.
- Estructura que funciona: qué se rompe y por qué → cómo saber si es eso → opciones (recambio original,
  universal, imprimirla a medida; con honestidad: si el universal vale, se dice) → qué medir y qué fotos mandar
  → material (PLA o PETG y por qué).
- **No inventes**: ni precios (solo «desde 8 €», que ya está en la caja final), ni plazos, ni referencias
  de recambio, ni datos técnicos de marcas, ni testimonios, ni cifras. Si no estás seguro de algo, no lo pongas.
- **Nunca** piezas de seguridad: frenos, dirección, cinturones, airbags, anclajes de sillas infantiles,
  nada de gas ni de electricidad de red. Nada que vaya dentro de un horno o en contacto con mucho calor.
- No copies diseños de otras marcas ni hables mal de nadie.
- La caja final de «¿Tienes la pieza rota?» la pone `build_blog.py`; no la repitas en el `body`.

## 3. Generar y revisar

```
python3 tools/build_blog.py
```

- Abre cada artículo nuevo con Playwright en un móvil (390 px de ancho) y mira la captura: título, imagen, texto.
- Comprueba que `site/sitemap.xml` incluye los artículos nuevos y que el índice `site/blog/index.html` los muestra primero.
- Mueve los temas escritos de «Pendientes» a «Publicados» en `tools/temas.md` (`AAAA-MM-DD · slug`).

## 4. Publicar

- Commit en `main` con el mensaje `Blog: <títulos cortos>` y push.
- Lanza el despliegue (el push a veces no lo lanza solo):

```
ACC=$(curl -s https://api.cloudflare.com/client/v4/accounts | python3 -c "import sys,json;print(json.load(sys.stdin)['result'][0]['id'])")
curl -s -X POST https://api.cloudflare.com/client/v4/accounts/$ACC/pages/projects/3dparts/deployments --form-string branch=main
```

- Comprueba cada artículo nuevo por su **título**, no por el código 200: la web devuelve la portada con 200
  para cualquier dirección que no existe. Las direcciones van sin `.html` (Cloudflare redirige el `.html`).
  Espera como mucho unos 5 minutos:

```
curl -sL "https://3dparts.es/blog/<slug>?v=$RANDOM" | grep -o "<title>[^<]*"
```

## 5. Resumen final

En español, corto:

- Los títulos publicados, con sus enlaces.
- Los temas que se han añadido a la lista.
- Cuántos temas quedan en «Pendientes». Si quedan menos de 6, dilo para que Iñigo añada ideas.
- Clics de la semana en la web: ejecuta `CLOUDFLARE_ACCOUNT_ID=<id de la cuenta> bash tools/clics.sh 7` (el id sale de `GET /accounts`). Di en una línea cuántos «Pedir», pedidos enviados, Wallapop y correo hubo, y qué producto o artículo destaca. Si no hubo ninguno, dilo sin más.
- Cualquier problema (no se pudo publicar, falló Cloudflare…), al principio del resumen.

Si falla algo antes de publicar, no dejes nada a medias en `main`: o se publica todo bien o no se sube nada.
