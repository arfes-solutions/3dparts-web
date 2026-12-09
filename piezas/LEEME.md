# Piezas para vender — archivos de impresión (Ender 3)

Todas las piezas caben en la cama de 220 × 220 mm y se imprimen **sin soportes** en la orientación en la que vienen los STL.
Los gramos son aproximados (con filamento a ~20 €/kg). Antes de vender, imprime una de cada y comprueba que encaja bien.

| Pieza | Archivos | Material | Ajustes | Peso aprox. |
|---|---|---|---|---|
| Expositor escalonado 3 niveles (180 × 160 × 105 mm) | expositor_1_cuerpo + tapa_izquierda + tapa_derecha | PLA | Cuerpo tumbado tal cual viene (perfil sobre la cama), 0,2 mm, 5 perímetros, brim de 5 mm. Las tapas encajan a presión. | ~330 g |
| Soporte de pared para mando | soporte_pared_mando | PLA o PETG | Tumbado tal cual, 4 perímetros, 30 % de relleno. Tornillos de 4 mm avellanados + tacos de 6. | ~35 g |
| Letrero luminoso (200 × 80 × 33 mm) | letrero_PLAY_1_frente_NEGRO, _2_difusor_BLANCO, _3_trasera_NEGRO | PLA negro + PLA blanco | Frente con las letras sobre la cama. Difusor blanco al 100 %. Trasera con el reborde hacia arriba. | ~150 g + tira LED |
| Gridfinity: base 4×4 y cajas | gridfinity_base_4x4, caja_1x1x6, caja_2x1x6, caja_2x2x3 | PLA | 0,2 mm, 3 perímetros, tal cual. | Base ~26 g · cajas de 20 a 55 g |

## Montaje del letrero
1. El difusor blanco va a presión por dentro del frente, pegado a las letras. Si queda suelto, pon unas gotas de pegamento en las esquinas.
2. Pega una tira LED USB de 5 V (blanco cálido, ~50 cm) en zigzag, en 3 filas, sobre la cara interior de la trasera. Saca el cable por el agujero de abajo.
3. La trasera encaja a presión con un juego de 0,2 mm. Tiene dos ojales para colgarla en la pared.
4. Las letras con hueco (A, O, P, R, a, e…) llevan un puente fino, de estilo plantilla, para que el centro de la letra no se caiga.

## Letreros con otro texto
Necesitas Python 3 y `pip install trimesh manifold3d shapely matplotlib pillow numpy`.

    python generar_letrero.py "Lucía" 180

Genera los 3 STL y 2 imágenes de vista previa para enseñárselas al cliente antes de imprimir. El ancho máximo es de 210 mm.

## Código fuente
- geo.py: geometría paramétrica de todas las piezas. Puedes cambiar medidas en las funciones, por ejemplo `expositor(steps=4)` o `gf_caja(3, 2, 4)`.
- raster.py y render2.py: generan las imágenes de muestra.
