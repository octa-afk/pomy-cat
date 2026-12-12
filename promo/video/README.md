# Video de temas (30 s)

Pomy entra caminando sobre una pantalla lila con los seis botones de tema
(lavanda, menta, durazno, cielo, tomate, noche, con los colores de
`popup.css`). Al pisar el lila aparece el temporizador en lila; cada botón
siguiente cambia el fondo y los elementos juntos. Al final Pomy se va y el
temporizador arranca.

- `index.html`: la animación. Abrila en el navegador para verla en vivo.
- `render.mjs`: la graba cuadro por cuadro a mp4 (1920x1080, 30 fps, sin audio).
- `sprites/`: cuadros de Pomy recortados de `pomy_botones_hoja.png`.
- `tools/extract_sprites.py`: recorta la hoja, quita el fondo blanco y los
  botones de ejemplo, y alinea los pies (necesita Pillow, numpy y scipy).

```sh
node promo/video/render.mjs pomy-temas.mp4          # video completo
node promo/video/render.mjs prueba.mp4 --stills 5,12 # capturas sueltas
```

Necesita Playwright con Chromium y ffmpeg.
