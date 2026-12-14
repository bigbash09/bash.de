import sys, glob, os
from PIL import Image, ImageDraw
key, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(f'out/stills/{key}_*.png'), key=lambda f: float(os.path.basename(f)[2:-4]))
ims = [Image.open(f).resize((432, 540)) for f in fs]
cols = 4; rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (432 * cols, 560 * rows), 'white'); d = ImageDraw.Draw(sheet)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * 432, (i // cols) * 560
    sheet.paste(im, (x, y + 20)); d.text((x + 6, y + 4), os.path.basename(f)[2:-4] + 's', fill='black')
sheet.save(out)
