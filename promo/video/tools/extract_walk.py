"""Recorta la hoja de Pomy caminando (3x2 cuadros, fondo blanco, sin botones).
Uso: python3 extract_walk.py hoja.png carpeta_salida
Guarda camina_{1..6}.png (el borde de abajo es la línea de los pies) y
camina.json con ax: un punto fijo de la celda, para que el gato no tiemble."""
import sys, json
from PIL import Image
import numpy as np
from scipy import ndimage

src, outdir = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGB')).astype(int)
cols = [(0, 341), (341, 682), (682, 1024)]
rows = [(150, 530), (530, 910)]
CELL_AX = 150  # x del anclaje dentro de cada celda (igual en todas)
meta = {}
k = 0
for (y0, y1) in rows:
    for (x0, x1) in cols:
        k += 1
        c = im[y0:y1, x0:x1]
        white = c.min(-1) > 215
        lab, n = ndimage.label(white)
        border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        alpha = np.where(np.isin(lab, list(border)), 0, 255)
        lab2, n2 = ndimage.label(alpha > 0)
        sizes = ndimage.sum(alpha > 0, lab2, range(1, n2 + 1))
        alpha = np.where(np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s > 400]), 255, 0)
        ys, xs = np.nonzero(alpha)
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        rgba = Image.fromarray(np.dstack([c, alpha]).astype('uint8')).crop(box)
        rgba.save(f'{outdir}/camina_{k}.png', optimize=True)
        meta[k] = dict(ax=CELL_AX - int(box[0]), w=rgba.width, h=rgba.height)
json.dump(meta, open(f'{outdir}/camina.json', 'w'), indent=1)
print(json.dumps(meta))
