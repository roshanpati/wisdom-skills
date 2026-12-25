import sys, os
from PIL import Image, ImageDraw
d, out, ids = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
w, h = 300, 650
sheet = Image.new('RGB', (len(ids) * (w + 12) + 12, h + 40), (40, 40, 40))
dr = ImageDraw.Draw(sheet)
for i, n in enumerate(ids):
    im = Image.open(os.path.join(d, n + '.png')).convert('RGB').resize((w, h))
    sheet.paste(im, (12 + i * (w + 12), 30))
    dr.text((12 + i * (w + 12), 8), n, fill=(255, 255, 255))
sheet.save(out)
