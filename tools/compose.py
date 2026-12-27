# Рендеры (папка с PNG) -> assets/img/3d/*.webp и src/scene.json. Запуск: python3 tools/compose.py /tmp/r3/f
import json, math, pathlib, sys
from PIL import Image
F = pathlib.Path(sys.argv[1]); R = pathlib.Path(__file__).resolve().parent.parent; O = R / "assets/img/3d"; O.mkdir(parents=True, exist_ok=True)
for f in O.glob("*.webp"): f.unlink()
def save(im, n, ws, q=84):
    out = []; al = im.getchannel("A").point(lambda v: 0 if v < 7 else v); im = im.copy(); im.putalpha(al)
    for w in ws:
        w = min(w, im.width); h = round(im.height * w / im.width); (im.resize((w, h), Image.LANCZOS) if w != im.width else im).save(O / f"{n}-{w}.webp", "WEBP", quality=q, alpha_quality=90, method=6); out.append(w)
    return sorted(set(out))
def fade(im, m):   # тень плавно сходит на нет у краёв кадра
    from PIL import ImageChops
    w, h = im.size; r = lambda n: [min(255, round(255 * min(i, n - 1 - i) / m)) for i in range(n)]
    a = Image.new("L", (w, 1)); a.putdata(r(w)); b = Image.new("L", (1, h)); b.putdata(r(h))
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel("A"), ImageChops.multiply(a.resize((w, h)), b.resize((w, h))))); return im
yard = Image.open(F / "dvor.png").convert("RGBA"); W, H = yard.size
from PIL import ImageDraw
for box in ((440, 931, 474, 945), (1536, 1152, 1568, 1168)):   # стык линий разметки: убираем чёрные треугольники
    c = yard.crop(box); q = c.load(); lt = max((q[i, j] for i in range(c.width) for j in range(c.height)), key=lambda v: sum(v[:3]))
    for i in range(c.width):
        for j in range(c.height):
            if sum(q[i, j][:3]) < 70: q[i, j] = lt
    yard.paste(c, box)
info = {"asp": round(W / H, 4), "yard": save(yard, "dvor", (900, 1400, 2000), 82), "size": [W, H], "items": {}, "svc": {}}
mask = Image.open(F / "kabina.png").convert("RGBA").getchannel("A"); cab = yard.copy(); cab.putalpha(mask)
def crop(im, pad=22):   # рамка по самой вещи и её тени, без слабого шума по всему двору
    k = 8; al = im.getchannel("A"); bb = al.resize((W // k, H // k), Image.BOX).point(lambda v: 255 if v > 34 else 0).getbbox()
    bb = (max(0, bb[0]*k-pad), max(0, bb[1]*k-pad), min(W, bb[2]*k+pad), min(H, bb[3]*k+pad)); c = im.crop(bb)
    if pad: c = fade(c, pad)
    return c, [round(bb[0]/W*100, 3), round(bb[1]/H*100, 3), round(c.width/W*100, 3), round(c.height/H*100, 3)]
c, b = crop(cab, 9); info["cab"] = dict(box=b, ws=save(c, "kabina", (round(c.width*.45), round(c.width*.7), c.width)))
mp = json.load(open(F / "map.json"))
for k in mp:
    d = dict(d=mp[k])
    for s in "ba":
        im = Image.open(F / f"{k}-{s}.png").convert("RGBA")
        if s == "b": c, b = crop(im)
        else:   # во дворе: рамка вещи из кузова, сдвинутая на место во дворе, и запас справа под тень
            x, y, w, h = b; x -= mp[k][0]; y -= mp[k][1]
            q = (max(0, round((x-.4)*W/100)), max(0, round((y-.2)*H/100)), min(W, round((x+w+5)*W/100)), min(H, round((y+h+1)*H/100))); c = fade(im.crop(q), 26)
            b = [round(q[0]/W*100, 3), round(q[1]/H*100, 3), round(c.width/W*100, 3), round(c.height/H*100, 3)]
        d[s] = dict(box=b, ws=save(c, f"{k}-{s}", (round(c.width*.45), round(c.width*.7), c.width)))
    info["items"][k] = d
for f in sorted(F.glob("svc-*.png")): n = f.stem[4:]; info["svc"][n] = save(fade(Image.open(f).convert("RGBA"), 60), "u-" + n, (440, 720, 1100))
if (F / "karta.png").exists(): info["karta"] = save(Image.open(F / "karta.png").convert("RGBA"), "karta", (800, 1300, 2000))
(R / "src/scene.json").write_text(json.dumps(info, indent=0)); print("KB:", sum(f.stat().st_size for f in O.glob("*.webp")) // 1024, "dvor", [(f.name, f.stat().st_size // 1024) for f in O.glob("dvor*")])
