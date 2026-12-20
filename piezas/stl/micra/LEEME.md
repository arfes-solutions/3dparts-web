# Maqueta Nissan Micra K11 3 puertas · escala 1:43 (8,7 cm)

Regalo, no para vender (sin logos ni letras de la marca). Se genera con `python3 piezas/micra.py scene.json --stl`.

## Piezas

| Archivo | Cuántas | Color de filamento | Cómo imprimir |
|---|---|---|---|
| `micra_1_carroceria.stl` | 1 | Blanco | De pie, apoyada en su borde de abajo. **Soportes en árbol** (por dentro, para el techo y la parte de arriba de las ventanillas). Brim de 3 mm. |
| `micra_2_chasis_interior.stl` | 1 | Blanco | Plano, con el suelo sobre la cama. Soportes solo donde el laminador los pida (volante). |
| `micra_3_rueda_x4.stl` | 4 | Negro | Con la cara lisa (la de dentro) sobre la cama. Sin soportes. |

- Boquilla de **0,2 mm** recomendada (con la de 0,4 sale, pero se pierden las líneas de puertas, capó y faros).
- Capa 0,08–0,1 mm, velocidad baja, ventilador al máximo.
- La carrocería tiene 1,2 mm de pared.

## Montaje

1. **Ejes**: dos trozos de **filamento de 1,75 mm** de **35,5 mm** de largo. Pasan por los agujeros del chasis (giran libres) y las ruedas entran a presión (si bailan, una gota de pegamento).
2. **Cristales**: imprime `micra_plantillas_cristales.pdf` al 100 %, recorta en plástico transparente (blíster) y pega por dentro con cola blanca o pegamento para cristales de maqueta (el cianocrilato empaña).
3. **Pintura** del interior (gris oscuro) **antes** de cerrar.
4. Mete el chasis por debajo de la carrocería y pega (el reborde encaja por dentro).

## Pintura (pincel fino)

- Faros: plata. Intermitentes laterales: naranja.
- Rejilla delantera, toma de aire del parachoques y tira del portón: negro.
- Pilotos traseros: rojo transparente (o rojo).
- Llantas: plata. Neumáticos: negro (si imprimes en negro, ya está).
- Escape: plata o gris.
