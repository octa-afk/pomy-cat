import sys, json
from PIL import Image
import numpy as np
from scipy import ndimage
src, outdir = sys.argv[1], sys.argv[2]
im = np.array(Image.open(src).convert('RGB')).astype(int)
H, W, _ = im.shape
cols = [(0, 341), (341, 682), (682, 1024)]
rows = [(180, 540), (560, 900)]
bands = [(462, 512), (824, 874)]
mx = im.max(-1); mn = im.min(-1); sat = mx - mn
info = []
k = 0
for ri, (y0, y1) in enumerate(rows):
    for (x0, x1) in cols:
        k += 1
        c = im[y0:y1, x0:x1]; s = sat[y0:y1, x0:x1]
        h, w = s.shape
        # buttons: saturated pixels in lower part of the cell
        low = np.zeros_like(s, bool); low[bands[ri][0]-y0:bands[ri][1]-y0] = True
        btn = (s > 45) & low
        # grow to catch the anti-aliased rims of the buttons, but only within the lower band
        btn = ndimage.binary_dilation(btn, iterations=2) & low & (s > 20)
        by, bx = np.nonzero(btn)
        # red button = leftmost saturated cluster with r dominant
        red = low & (c[..., 0] > 150) & (c[..., 1] < 110) & (c[..., 2] < 110)
        ry, rx = np.nonzero(red)
        anchor_x = (rx.min() + rx.max()) / 2
        btn_top = by.min()
        white = (c.min(-1) > 215) | btn
        lab, n = ndimage.label(white)
        border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        bg = np.isin(lab, list(border)) | btn
        alpha = np.where(bg, 0, 255)
        # drop tiny specks left over
        lab2, n2 = ndimage.label(alpha > 0)
        sizes = ndimage.sum(alpha > 0, lab2, range(1, n2+1))
        keep = np.isin(lab2, [i+1 for i, sz in enumerate(sizes) if sz > 400])
        alpha = np.where(keep, 255, 0)
        ys, xs = np.nonzero(alpha)
        feet = ys.max()
        rgba = np.dstack([c, alpha]).astype('uint8')
        info.append(dict(frame=k, anchor_x=float(anchor_x), feet=int(feet), btn_top=int(btn_top), x_min=int(xs.min()), x_max=int(xs.max()), y_min=int(ys.min())))
        Image.fromarray(rgba).save(f'{outdir}/raw_{k}.png')

# tight crops: image bottom = feet line, anchor = paw/button x relative to crop
meta = {}
for d in info:
    k = d['frame']
    img = Image.open(f'{outdir}/raw_{k}.png')
    box = (d['x_min'], d['y_min'], d['x_max'] + 1, d['feet'] + 1)
    img.crop(box).save(f'{outdir}/pomy_{k}.png', optimize=True)
    import os; os.remove(f'{outdir}/raw_{k}.png')
    meta[k] = dict(ax=d['anchor_x'] - d['x_min'], w=box[2]-box[0], h=box[3]-box[1])
json.dump(meta, open(f'{outdir}/pomy.json', 'w'), indent=1)
