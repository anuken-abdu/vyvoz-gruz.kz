# Картинки для соцсетей (1200x630) по src/og_list.json -> assets/img/og/<key>.jpg. Запуск: python3 src/render_brand.py
import asyncio, base64, hashlib, json, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"; OUT.mkdir(parents=True, exist_ok=True)
F = ROOT / "assets/fonts"
def ff(n): return base64.b64encode((F / n).read_bytes()).decode()
ICON = ROOT / "assets/icon-512.png"
S3 = ROOT / "assets/img/3d"
import re
TRUCK = re.search(r"MARK = '(.*?)'\n", (ROOT / "src/build.py").read_text("utf-8")).group(1)
CSS = f"""
@font-face{{font-family:U;src:url(data:font/woff2;base64,{ff('geologica-cyrillic-800-normal.woff2')})}}
@font-face{{font-family:U;src:url(data:font/woff2;base64,{ff('geologica-latin-800-normal.woff2')});unicode-range:U+0000-00FF}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#eef3f7;font-family:U;color:#13202d;position:relative;overflow:hidden}}
.p{{position:absolute;right:-10px;bottom:0;width:620px}}
.b{{position:absolute;left:60px;top:48px;display:flex;align-items:center;gap:18px;font-size:44px;line-height:1;letter-spacing:-.04em}}
.b svg{{width:96px}}.b i{{font-style:normal;color:#f5811f;display:block}}
h1{{position:absolute;left:60px;width:640px;top:168px;font-size:{{fs}}px;line-height:1.02;letter-spacing:-.045em}}
.t{{position:absolute;left:60px;bottom:52px;font-size:42px;letter-spacing:-.04em;background:#f5811f;color:#13202d;padding:14px 24px 16px;border-radius:4px}}
"""
SC = json.loads((ROOT / "src/scene.json").read_text())["svc"]
def pic(key):
    k = "mezhgorod" if key.startswith("mezhgorod") else "bort" if key.startswith("rajony") else "ofisnyj-pereezd" if "pereezdu" in key else "stroitelnyj-musor" if "stroitelnyj" in key else "stroitelnyj-musor" if key == "vyvoz-musora" else re.sub("^(vyvoz-musora|gruzoperevozki)-", "", key)
    k = {"vyvoz-tehniki": "tehnika", "gruzoviki": "mezhgorod"}.get(k, k)
    if k not in SC: k = "pereezd"
    return base64.b64encode((S3 / f"u-{k}-{SC[k][-1]}.webp").read_bytes()).decode()
nb = lambda t: re.sub(r"(?<![А-Яа-я])([А-Яа-я]{1,3}) ", "\\1\u00a0", t).replace(" —", "\u00a0—").replace("Усть-Каменогорск", "<span style='white-space:nowrap'>Усть-Каменогорск</span>")
def html(title, key):
    fs = 88
    return f"""<html><head><style>{CSS.replace('{fs}', str(fs))}</style></head><body><img class="p" src="data:image/webp;base64,{pic(key)}">
<div class="b">{TRUCK}<div>Вывоз Груз</div></div><h1>{nb(title)}</h1><div class="t">8 702 472 04 20</div></body></html>"""
# Самый крупный заголовок, который не касается картинки (по непрозрачным пикселям) и номера телефона
FIT = """async () => { const im = document.querySelector('.p'), h = document.querySelector('h1'); await im.decode(); await document.fonts.ready;
 const r = im.getBoundingClientRect(), c = document.createElement('canvas'); c.width = 1200; c.height = 630;
 const x = c.getContext('2d'); x.drawImage(im, r.left, r.top, r.width, r.height); const d = x.getImageData(0, 0, 1200, 630).data;
 const hit = (a, b, e, f) => { for (let j = Math.max(0, b | 0); j < Math.min(630, f); j += 2) for (let i = Math.max(0, a | 0); i < Math.min(1200, e); i += 2) if (d[(j * 1200 + i) * 4 + 3] > 12) return true; return false };
 for (let fs = 88; fs >= 40; fs--) { h.style.fontSize = fs + 'px'; const g = document.createRange(); g.selectNodeContents(h);
  const L = [...g.getClientRects()]; if (h.getBoundingClientRect().bottom > 455) continue;
  if (L.every(q => q.right < 1140 && !hit(q.left - 34, q.top - 10, q.right + 34, q.bottom + 10))) return fs } return 0 }"""
async def main():
    og = json.loads((ROOT / "src/og_list.json").read_text("utf-8"))
    cache_f = OUT / ".cache.json"; cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    ih = hashlib.md5(CSS.encode()).hexdigest()
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1200, "height": 630})
        n = 0
        for url, (key, title) in og.items():
            h = hashlib.md5((ih + "8" + key + title).encode()).hexdigest()
            if cache.get(key) == h and (OUT / f"{key}.jpg").exists(): continue
            await pg.set_content(html(title, key)); fs = await pg.evaluate(FIT)
            if fs < 48: print("мелко:", key, fs)
            await pg.screenshot(path=str(OUT / f"{key}.jpg"), type="jpeg", quality=86); cache[key] = h; n += 1
        await b.close()
    cache_f.write_text(json.dumps(cache)); print("og rendered:", n)
asyncio.run(main())
