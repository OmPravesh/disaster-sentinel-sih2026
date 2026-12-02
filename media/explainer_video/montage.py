"""Contact sheet: Blender -b --python montage.py -- out.png cols img1.png img2.png ...
Images are scaled to the first image's size and labelled by file order."""
import bpy, sys, numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
out, cols, files = args[0], int(args[1]), args[2:]
imgs = []
for f in files:
    im = bpy.data.images.load(f)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    imgs.append(a)
h, w = imgs[0].shape[:2]
rows = (len(imgs) + cols - 1) // cols
pad = 6
sheet = np.ones(((h + pad) * rows + pad, (w + pad) * cols + pad, 4), dtype=np.float32) * 0.1
sheet[..., 3] = 1
for i, a in enumerate(imgs):
    if a.shape[:2] != (h, w):  # nearest-neighbour resize
        yi = (np.arange(h) * a.shape[0] / h).astype(int)
        xi = (np.arange(w) * a.shape[1] / w).astype(int)
        a = a[yi][:, xi]
    r, c = divmod(i, cols)
    r = rows - 1 - r  # Blender images are bottom-up
    y0, x0 = pad + r * (h + pad), pad + c * (w + pad)
    sheet[y0:y0 + h, x0:x0 + w] = a
img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=True)
img.pixels = sheet.ravel()
img.filepath_raw = out
img.file_format = "PNG"
img.save()
print("SHEET", out)
