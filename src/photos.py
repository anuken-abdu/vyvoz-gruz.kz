# -*- coding: utf-8 -*-
"""Фото сайта: images/photos/<имя>.jpg|png|webp → assets/img/ph/<имя>-<ширина>.webp + sizes.json.
Все фото режутся по центру до 3:2, чтобы в каждом ряду были одинаковые пропорции. Пока фото нет, сайт показывает графитовую заглушку."""
import json, pathlib
from PIL import Image, ImageOps
R = pathlib.Path(__file__).resolve().parent.parent; SRC = R / "images" / "photos"; OUT = R / "assets" / "img" / "ph"; OUT.mkdir(parents=True, exist_ok=True)
AR = 3 / 2
SPEC = {"hero": [640, 1000, 1500], "mezhgorod": [640, 1000, 1500],
        **{n: [480, 800, 1200] for n in ["stroitelnyj-musor", "vyvoz-mebeli", "vyvoz-hlama", "sadovyj-musor", "demontazh", "tehnika", "gazel", "pereezd", "ofisnyj-pereezd", "perevozka-mebeli", "gruzchiki"]}}
for f in OUT.glob("*.webp"): f.unlink()
sizes = {}
for name, ws in SPEC.items():
    src = next((p for p in [SRC / f"{name}.{e}" for e in ("jpg", "jpeg", "png", "webp")] if p.exists()), None)
    if not src: continue
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    tw, th = im.size; cur = tw / th
    if cur > AR: nw = round(th * AR); im = im.crop(((tw - nw) // 2, 0, (tw - nw) // 2 + nw, th))
    elif cur < AR: nh = round(tw / AR); im = im.crop((0, (th - nh) // 2, tw, (th - nh) // 2 + nh))
    ws2 = [w for w in ws if w <= im.width] or [im.width]
    for w in ws2: im.resize((w, round(w / AR)), Image.LANCZOS).save(OUT / f"{name}-{w}.webp", "WEBP", quality=80, method=6)
    sizes[name] = {"w": ws2, "size": [ws2[-1], round(ws2[-1] / AR)]}
(OUT / "sizes.json").write_text(json.dumps(sizes, indent=1))
print("photos:", len(sizes), "of", len(SPEC), "missing:", [n for n in SPEC if n not in sizes])
