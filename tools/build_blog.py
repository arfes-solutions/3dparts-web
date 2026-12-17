import os, json, html
SITE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"site")
HEADER='''<header class="top solid" id="top">
  <a class="brand" href="{root}"><i></i>3DPARTS</a>
  <nav class="nav"><a href="{root}#piezas">Piezas</a><a href="{root}#letrero">Letreros</a><a href="{root}#a-medida">A medida</a><a href="{root}blog/">Blog</a><a class="btn" href="{root}#a-medida">Pedir presupuesto</a></nav>
</header>'''
FOOTER='''<footer><div class="wrap">
  <div class="foot-big" aria-hidden="true">3DPARTS</div>
  <div class="foot-grid">
    <div><h4>3DPARTS</h4><p style="max-width:360px">Piezas, repuestos y regalos impresos en 3D bajo pedido. Hecho en Bizkaia, capa a capa.</p></div>
    <div><h4>Tienda</h4><a href="{root}#piezas">Piezas</a><a href="{root}#letrero">Letreros</a><a href="{root}#a-medida">A medida</a><a href="{root}blog/">Blog</a></div>
    <div><h4>Contacto</h4><a href="mailto:contacto@3dparts.es">contacto@3dparts.es</a><a href="https://es.wallapop.com/user/shortsf-484387609" target="_blank" rel="noopener">Wallapop</a><a href="{root}#a-medida">Pedir a medida</a></div>
  </div>
  <div class="legal"><span>© 2026 3DPARTS</span><span>Web de <a href="https://arfessolutions.com" target="_blank" rel="noopener">Arfes Solutions</a></span></div>
</div></footer>'''
def page(path, title, desc, canonical, body, root, jsonld=None, og_img="https://3dparts.es/assets/img/og.jpg"):
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    out=f'''<!DOCTYPE html>
<html lang="es"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{og_img}">
<meta name="theme-color" content="#0d0e10"><link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}assets/base.css">{ld}
</head><body>
{HEADER.format(root=root if root else '')}
<main>{body}</main>
{FOOTER.format(root=root)}
<script src="{root}assets/clics.js" defer></script>
</body></html>'''
    full=os.path.join(SITE,path); os.makedirs(os.path.dirname(full),exist_ok=True); open(full,'w').write(out)

ARTS=[
 dict(slug="rueda-cesta-lavavajillas-rota", cat="Electrodomésticos",
  title="Rueda de la cesta del lavavajillas rota: cómo conseguir el repuesto",
  desc="Se ha partido la rueda de la cesta del lavavajillas y no encuentras el recambio. Qué medir, qué opciones tienes y cómo imprimirla en 3D a medida.",
  img="repuestos.webp", alt="Repuestos impresos en 3D: engranaje y ruedas",
  lead="La rueda de la cesta inferior es de las piezas que más se rompen en un lavavajillas. La buena noticia: casi nunca hace falta cambiar la cesta entera.",
  body='''
<h2>Por qué se rompen las ruedas de la cesta</h2>
<p>Trabajan en el peor entorno posible para un plástico: calor, humedad, detergente y el peso de la vajilla cada vez que sacas la cesta. Con los años, el eje o la pestaña que la sujeta se vuelve quebradiza y acaba partiéndose. Lo normal es que la cesta esté perfecta y solo falle esa pieza de pocos gramos.</p>
<h2>Tus tres opciones</h2>
<ol>
<li><strong>El recambio original.</strong> Busca el modelo exacto en la placa de características (suele estar en el canto de la puerta) y pide la rueda por esa referencia. Es la opción más segura, pero en aparatos con años puede estar descatalogada o venderse solo con la cesta completa.</li>
<li><strong>Ruedas universales.</strong> Son baratas, pero el diámetro, el ancho y el tipo de anclaje varían mucho entre marcas. Si no coinciden, la cesta se descarrila o roza.</li>
<li><strong>Imprimirla en 3D a medida.</strong> Reproducimos tu rueda con las medidas de la original o de la que tienes rota. Sirve justo cuando las otras dos opciones fallan.</li>
</ol>
<h2>Qué medir antes de pedirla</h2>
<ul>
<li>El diámetro exterior de la rueda y su ancho.</li>
<li>El diámetro del eje o del agujero central.</li>
<li>Cómo se sujeta a la cesta: con un clip, con un eje pasante o encajada a presión.</li>
<li>Una foto de la rueda (o de los trozos) con una regla al lado, y otra del sitio de la cesta donde va.</li>
</ul>
<p>Si tienes otra rueda sana igual en la misma cesta, mejor todavía: es la referencia perfecta.</p>
<h2>El material importa</h2>
<p>Para el lavavajillas imprimimos en PETG, que aguanta mejor el calor y la humedad que el PLA, el plástico más habitual en impresión 3D. El PLA se reblandece con el calor del lavado y no lo usamos para esto.</p>
'''),
 dict(slug="clips-tapizado-coche-descatalogados", cat="Coche",
  title="Clips y embellecedores de coche descatalogados: repuesto impreso en 3D",
  desc="Clips de tapizado, tapas y embellecedores de coche que ya no se fabrican o que solo venden en conjunto. Cómo conseguir la pieza impresa en 3D a medida.",
  img="coche.webp", alt="Clips de tapizado y embellecedor de coche impresos en 3D",
  lead="Un clip de tapizado o la tapa de un embellecedor cuesta céntimos de fabricar, pero cuando se rompe puede ser imposible de encontrar o venderse dentro de un conjunto carísimo.",
  body='''
<h2>Las piezas que más se rompen</h2>
<ul>
<li>Clips de los paneles de puerta y del techo.</li>
<li>Tapas de la caja de fusibles, del gancho de remolque o del depósito del limpiaparabrisas.</li>
<li>Guías y soportes del parasol, de la bandeja trasera o de las alfombrillas.</li>
<li>Pequeños embellecedores y tapas de tornillos.</li>
</ul>
<p>Con los años, el calor del habitáculo y el sol vuelven quebradizo el plástico, y basta desmontar un panel para que salten varios clips.</p>
<h2>Antes de imprimir: tus opciones</h2>
<ol>
<li><strong>La referencia original.</strong> Muchas piezas llevan el número grabado por dentro. Con él puedes preguntar en el concesionario o en tiendas de recambios.</li>
<li><strong>Un desguace.</strong> Útil para piezas grandes, pero los clips pequeños suelen estar tan castigados como el tuyo.</li>
<li><strong>Clips universales.</strong> Valen si la medida coincide. Si no, el panel queda flojo o vibra.</li>
<li><strong>Impresión 3D a medida.</strong> Cuando no existe, cuando solo lo venden en conjunto o cuando quieres varias unidades iguales.</li>
</ol>
<h2>Qué necesitamos para hacerla</h2>
<ul>
<li>Marca, modelo y año del coche.</li>
<li>Una foto de la pieza, rota o entera, con una regla al lado. Si tienes calibre, el diámetro del vástago del clip y el grosor del panel.</li>
<li>Una foto del hueco donde va.</li>
</ul>
<h2>Material y límites</h2>
<p>Imprimimos estas piezas en PETG, que aguanta mejor el calor del coche que el PLA. Para zonas que se calientan mucho, como la parte alta del salpicadero al sol, te diremos si conviene otra solución.</p>
<p><strong>No fabricamos piezas de seguridad</strong>: nada de frenos, dirección, cinturones, airbags ni anclajes de sillas infantiles. Eso siempre tiene que ser recambio homologado.</p>
'''),
 dict(slug="que-es-gridfinity", cat="Organización",
  title="Qué es Gridfinity y cómo ordenar tus cajones con él",
  desc="Gridfinity es un sistema de organización modular de rejilla de 42 mm creado por Zack Freedman. Qué es, cómo funciona y cómo calcular cuántas casillas caben en tu cajón.",
  img="gridfinity.webp", alt="Organizador Gridfinity con base y cajas de colores",
  lead="Gridfinity es un sistema de organización modular que se ha convertido en un estándar entre la gente que imprime en 3D: una base con rejilla y cajas que encajan donde quieras.",
  body='''
<h2>De dónde sale</h2>
<p>Lo presentó el creador Zack Freedman en un vídeo de YouTube en abril de 2022, partiendo de un sistema anterior de Alexandre Chappel. Lo publicó como diseño abierto y la comunidad lo adoptó enseguida: hoy hay miles de cajas y accesorios compatibles.</p>
<h2>Cómo funciona</h2>
<ul>
<li><strong>La base</strong> es una rejilla de casillas de 42 × 42 mm.</li>
<li><strong>Las cajas</strong> ocupan una o varias casillas (1×1, 2×1, 2×2…) y encajan en la base gracias a un perfil en el fondo.</li>
<li><strong>La altura</strong> va en unidades de 7 mm, así que cajas de distintas alturas quedan alineadas.</li>
</ul>
<p>La gracia es que reorganizar el cajón no cuesta nada: levantas una caja y la pones en otra casilla.</p>
<h2>Cuántas casillas caben en tu cajón</h2>
<ol>
<li>Mide el ancho y el fondo interiores del cajón en milímetros.</li>
<li>Divide cada medida entre 42 y redondea hacia abajo.</li>
<li>El resultado es tu base. Por ejemplo, un cajón de 380 × 450 mm admite una rejilla de 9 × 10 casillas.</li>
</ol>
<p>Si la base es más grande que la cama de la impresora, se imprime en varias piezas que se colocan juntas.</p>
<h2>Para qué sirve</h2>
<p>Tornillería y brocas en el taller, componentes de electrónica, material de oficina, maquillaje, piezas de LEGO o el cajón de los cables. Cada caja guarda una cosa y siempre está en el mismo sitio.</p>
'''),
]

MESES=["ENERO","FEBRERO","MARZO","ABRIL","MAYO","JUNIO","JULIO","AGOSTO","SEPTIEMBRE","OCTUBRE","NOVIEMBRE","DICIEMBRE"]
def fecha(d):
    y,m,dd=d.split("-"); return f"{int(dd)} DE {MESES[int(m)-1]} DE {y}"
# Artículos nuevos: cada archivo tools/articulos_*.py define una lista ARTS
import glob, importlib.util
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),"articulos_*.py"))):
    spec=importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    ARTS += m.ARTS
slugs=[a["slug"] for a in ARTS]
assert len(slugs)==len(set(slugs)), "slug repetido"
ARTS.sort(key=lambda a:a.get("date","2026-12-09"), reverse=True)

cards=[]
for a in ARTS:
    url=f"https://3dparts.es/blog/{a['slug']}"
    d=a.get("date","2026-12-09")
    ld={"@context":"https://schema.org","@type":"Article","headline":a["title"],"description":a["desc"],"datePublished":d,"dateModified":d,
        "author":{"@type":"Organization","name":"3DPARTS","url":"https://3dparts.es/"},"publisher":{"@type":"Organization","name":"3DPARTS"},
        "image":f"https://3dparts.es/assets/img/{a['img'].replace('.webp','.webp')}","mainEntityOfPage":url}
    body=f'''<article class="article"><div class="wrap">
<div class="crumbs"><a href="../">Inicio</a> / <a href="./">Blog</a> / {a["cat"]}</div>
<h1>{a["title"]}</h1>
<div class="meta">{a["cat"].upper()} · {fecha(d)} · 3DPARTS</div>
<p class="lead" style="margin-top:22px">{a["lead"]}</p>
<img src="../assets/img/{a["img"]}" alt="{a["alt"]}" width="760" height="600" loading="lazy">
{a["body"]}
<div class="cta-box"><span class="label">A medida · desde 8 €</span><h3 style="margin-top:10px">¿Tienes la pieza rota?</h3>
<p>Mándanos una foto con una regla al lado y la marca y el modelo. Te confirmamos medidas y precio antes de imprimir.</p>
<a class="btn" href="../#a-medida">Pedir presupuesto</a></div>
</div></article>'''
    page(f"blog/{a['slug']}.html", a["title"]+" · 3DPARTS", a["desc"], url, body, "../", ld)
    cards.append(f'<a class="card" href="{a["slug"]}"><span class="label">{a["cat"]}</span><h3>{a["title"]}</h3><p>{a["desc"]}</p><span class="go">Leer guía →</span></a>')

idx=f'''<section class="article"><div class="wrap" style="max-width:var(--wrap)">
<div class="crumbs"><a href="../">Inicio</a> / Blog</div>
<h1>Guías y repuestos</h1><p class="lead">Cómo conseguir piezas que ya no se venden y cómo sacarle partido a la impresión 3D en casa.</p>
<div class="cards" style="margin-top:40px">{"".join(cards)}</div></div></section>'''
page("blog/index.html","Blog de repuestos e impresión 3D · 3DPARTS","Guías para conseguir repuestos descatalogados de electrodomésticos y coche, y para organizar tu casa con piezas impresas en 3D.","https://3dparts.es/blog/",idx,"../")

# Portada: las 3 últimas guías
INI, FIN = "<!-- ULTIMOS-ARTICULOS: lo rellena tools/build_blog.py -->", "<!-- /ULTIMOS-ARTICULOS -->"
home_path = os.path.join(SITE, "index.html"); home = open(home_path).read()
assert INI in home and FIN in home, "faltan las marcas ULTIMOS-ARTICULOS en site/index.html"
ult3 = "".join(f'        <a class="card reveal" href="blog/{a["slug"]}"><span class="label">{a["cat"]}</span><h3>{a["title"]}</h3><p>{a["desc"]}</p><span class="go">Leer guía →</span></a>\n' for a in ARTS[:3])
home = home[:home.index(INI)+len(INI)] + "\n" + ult3 + "        " + home[home.index(FIN):]
open(home_path, "w").write(home)

ult=max(a.get("date","2026-12-09") for a in ARTS)
urls=[("https://3dparts.es/",ult),("https://3dparts.es/blog/",ult)]+[(f"https://3dparts.es/blog/{a['slug']}",a.get("date","2026-12-09")) for a in ARTS]
open(os.path.join(SITE,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u,d in urls)+"</urlset>\n")
open(os.path.join(SITE,"robots.txt"),"w").write("User-agent: *\nAllow: /\nSitemap: https://3dparts.es/sitemap.xml\n")
print("ok")
