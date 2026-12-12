# Video de temas (30 s)

Pomy entra caminando sobre una pantalla lila con los seis botones de tema
(lavanda, menta, durazno, cielo, tomate, noche, con los colores de
`popup.css`). Al pisar el lila aparece el temporizador en lila; cada botón
siguiente cambia el fondo y los elementos juntos. Al final Pomy se va y el
temporizador arranca.

- `index.html`: la animación. Abrila en el navegador para verla en vivo.
- `render.mjs`: la graba cuadro por cuadro a mp4 (30 fps, sin audio): 1920x1080, o 1080x1920 con `--vertical` (en el navegador, `index.html?vertical`).
- `sprites/`: cuadros de Pomy. Caminar: `camina_*.png`, de `pomy_camina_hoja.png`. Pisar botones: `pomy_*.png`, de `pomy_botones_hoja.png`.
- `tools/extract_walk.py`: recorta la hoja de caminar y alinea los pies.
- `tools/extract_sprites.py`: recorta la hoja de botones, quita el fondo blanco y los
  botones de ejemplo, y alinea los pies (necesita Pillow, numpy y scipy).

```sh
node promo/video/render.mjs pomy-temas.mp4          # video horizontal
node promo/video/render.mjs vertical.mp4 --vertical  # video vertical (9:16)
node promo/video/render.mjs prueba.mp4 --stills 5,12 # capturas sueltas
```

Necesita Playwright con Chromium y ffmpeg.
