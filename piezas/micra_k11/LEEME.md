# Micra K11: de las fotos a las piezas

Cómo se hizo la maqueta de `piezas/stl/micra/`. Es un regalo: no se publica en la web.

1. **Vistas limpias**: con fal.ai (nano-banana-pro/edit) se sacaron vistas sin matrícula ni fondo
   a partir de las dos fotos del coche: `fuente/lado.png`, `frente.png`, `detras.png` y `tres_cuartos_del.png`.
2. **Modelo 3D**: con fal.ai (Hunyuan3D v3, image-to-3d, 500 000 caras) a partir de esas vistas.
   El resultado está en `fuente/micra_k11_ia.glb`, con textura.
3. **Piezas** (`proceso/todo.sh`):
   - el modelo se pasa a milímetros reales (largo 3720, alto 1440);
   - se localizan los cristales por el color de la textura y se recortan como huecos limpios, perpendiculares al cristal;
   - la carrocería se vacía con 1,2 mm de pared y queda abierta por abajo; el techo y los marcos quedan macizos;
   - las ruedas se separan y los pasos de rueda se abren a 340 mm de radio;
   - la base lleva los bajos del coche, un reborde que encaja en la carrocería, los ejes y el interior
     (asientos, salpicadero, volante a la izquierda, palanca y banqueta trasera);
   - se exporta a escala 1:43 junto con el PDF de los cristales.

Para regenerarlo hace falta Python con `trimesh manifold3d shapely scikit-image scipy embreex fast-simplification matplotlib`.
Tarda unos 15–20 minutos y usa unos 6 GB de RAM.
