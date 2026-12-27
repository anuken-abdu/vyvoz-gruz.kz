# Картинки для соцсетей (1200x630) по src/og_list.json -> assets/img/og/<key>.jpg. Запуск: python3 src/render_brand.py
import asyncio, base64, hashlib, json, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"; OUT.mkdir(parents=True, exist_ok=True)
F = ROOT / "assets/fonts"
def ff(n): return base64.b64encode((F / n).read_bytes()).decode()
ICON = ROOT / "assets/icon-512.png"
CSS = f"""
@font-face{{font-family:U;src:url(data:font/woff2;base64,{ff('oswald-cyrillic-700-normal.woff2')})}}
@font-face{{font-family:O;src:url(data:font/woff2;base64,{ff('golos-text-cyrillic-600-normal.woff2')})}}
@font-face{{font-family:O;src:url(data:font/woff2;base64,{ff('golos-text-latin-600-normal.woff2')});unicode-range:U+0000-00FF}}
@font-face{{font-family:U;src:url(data:font/woff2;base64,{ff('oswald-latin-700-normal.woff2')});unicode-range:U+0000-00FF}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#1b1d1f;font-family:O;color:#fff;position:relative;overflow:hidden}}
.g{{position:absolute;right:0;top:0;width:330px;height:100%;background:#d6522a;clip-path:polygon(120px 0,100% 0,100% 100%,0 100%)}}
.p{{position:absolute;left:0;right:0;top:500px;height:12px;background:repeating-linear-gradient(90deg,#c8ef3c 0 70px,transparent 70px 118px)}}
.f{{display:none}}
.b{{position:absolute;left:72px;top:60px;display:flex;align-items:center;gap:18px;font-family:U;font-size:30px;text-transform:uppercase;line-height:1}}
.b img{{width:64px;height:64px;border-radius:16px}}
.b small{{display:block;font-family:U;font-size:30px;letter-spacing:.04em;color:#c8ef3c;line-height:1}}
h1{{position:absolute;left:72px;right:380px;top:180px;font-family:U;font-size:{{fs}}px;line-height:1.02;text-transform:uppercase}}
.t{{position:absolute;left:72px;bottom:44px;font-size:32px;font-weight:600}}
.t b{{color:#c8ef3c}}
"""
def html(title, icon):
    fs = 76 if len(title) <= 30 else 62 if len(title) <= 48 else 52
    return f"""<html><head><style>{CSS.replace('{fs}', str(fs))}</style></head><body><div class="g"></div><div class="p"></div><div class="f" style="left:860px"></div><div class="f" style="left:300px"></div>
<div class="b"><img src="data:image/png;base64,{icon}"><div>Вывоз<small>ГРУЗ</small></div></div><h1>{title}</h1><div class="t">8 708 825 56 90 <b>WhatsApp</b></div></body></html>"""
async def main():
    og = json.loads((ROOT / "src/og_list.json").read_text("utf-8"))
    icon = base64.b64encode(ICON.read_bytes()).decode()
    cache_f = OUT / ".cache.json"; cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    ih = hashlib.md5(ICON.read_bytes() + CSS.encode()).hexdigest()
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1200, "height": 630})
        n = 0
        for url, (key, title) in og.items():
            h = hashlib.md5((ih + title).encode()).hexdigest()
            if cache.get(key) == h and (OUT / f"{key}.jpg").exists(): continue
            await pg.set_content(html(title, icon)); await pg.wait_for_timeout(80)
            await pg.screenshot(path=str(OUT / f"{key}.jpg"), type="jpeg", quality=86); cache[key] = h; n += 1
        await b.close()
    cache_f.write_text(json.dumps(cache)); print("og rendered:", n)
asyncio.run(main())
