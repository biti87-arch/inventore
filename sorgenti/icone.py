"""Genera le icone dell'app da sorgenti/icona.jpg (immagine quadrata del medaglione) per Android, Windows e web.

- Android adattiva: primo piano = immagine intera, sfondo = colore medio dei bordi; il file xml
  mette i due livelli nei 72 dp visibili, quindi la maschera del telefono taglia solo gli angoli
  e il medaglione resta intero.
- Android classica: ic_launcher quadrata, ic_launcher_round rotonda.
- Splash: medaglione rotondo sfumato al centro, su fondo scuro.
- Windows: desktop/icon.png 512 px (se c'è desktop/). Web: www/icona.png 192 px.
"""
from PIL import Image, ImageDraw, ImageFilter
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = Image.open(os.path.join(R, 'sorgenti', 'icona.jpg')).convert('RGBA')

def colore_bordi():
    im = SRC.convert('RGB').resize((64, 64), Image.LANCZOS); px = im.load(); v = []
    for i in range(64):
        for p in ((i, 0), (i, 63), (0, i), (63, i), (i, 1), (i, 62), (1, i), (62, i)): v.append(px[p])
    return tuple(sum(c[k] for c in v) // len(v) for k in range(3)) + (255,)
BORDO = colore_bordi()

def icona(n, rotonda=False):
    im = SRC.resize((n, n), Image.LANCZOS)
    if rotonda:
        m = Image.new('L', (n * 4, n * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, n * 4 - 1, n * 4 - 1], fill=255)
        im.putalpha(m.resize((n, n), Image.LANCZOS))
    return im

def sfondo(n): return Image.new('RGBA', (n, n), BORDO)

def medaglione(n):
    """Immagine rotonda con bordo sfumato, per lo splash."""
    im = SRC.resize((n, n), Image.LANCZOS)
    m = Image.new('L', (n, n), 0); g = int(n * 0.04)
    ImageDraw.Draw(m).ellipse([g, g, n - 1 - g, n - 1 - g], fill=255)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(g / 2))); return im

SCURO = (22, 19, 14, 255)
def splash(w, h):
    im = Image.new('RGBA', (w, h), SCURO); f = medaglione(int(min(w, h) * 0.55))
    im.alpha_composite(f, ((w - f.size[0]) // 2, (h - f.size[1]) // 2)); return im

icona(1024).save(f'{R}/assets/icon-only.png'); icona(1024).save(f'{R}/assets/icon-foreground.png')
sfondo(1024).save(f'{R}/assets/icon-background.png')
splash(2732, 2732).save(f'{R}/assets/splash.png'); splash(2732, 2732).save(f'{R}/assets/splash-dark.png')
if os.path.isdir(f'{R}/desktop'): icona(512).save(f'{R}/desktop/icon.png')
icona(192).save(f'{R}/www/icona.png')
res = f'{R}/android/app/src/main/res'
for d in os.listdir(res):
    p = os.path.join(res, d)
    base = Image.open(os.path.join(p, 'ic_launcher.png')).size[0] if os.path.exists(os.path.join(p, 'ic_launcher.png')) else 0
    for fn in os.listdir(p):
        fp = os.path.join(p, fn)
        if not fn.endswith('.png'): continue
        w, h = Image.open(fp).size
        # i livelli adattivi stanno nei 72 dp visibili: si scrivono a 1,5 volte la misura classica (48 dp)
        if fn == 'ic_launcher.png': icona(w).save(fp)
        elif fn == 'ic_launcher_round.png': icona(w, True).save(fp)
        elif fn == 'ic_launcher_foreground.png': icona(base * 3 // 2).save(fp)
        elif fn == 'ic_launcher_background.png': sfondo(base * 3 // 2).save(fp)
        elif fn == 'splash.png': splash(w, h).save(fp)
print('ok')
