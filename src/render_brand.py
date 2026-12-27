# Картинки для соцсетей (1200x630) по src/og_list.json -> assets/img/og/<key>.jpg. Запуск: python3 src/render_brand.py
import asyncio, base64, hashlib, json, pathlib
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/img/og"; OUT.mkdir(parents=True, exist_ok=True)
F = ROOT / "assets/fonts"
def ff(n): return base64.b64encode((F / n).read_bytes()).decode()
ICON = ROOT / "assets/icon-512.png"
CSS = f"""
@font-face{{font-family:U;src:url(data:font/woff2;base64,{ff('rubik-cyrillic-700-normal.woff2')})}}
@font-face{{font-family:U;src:url(data:font/woff2;base64,{ff('rubik-latin-700-normal.woff2')});unicode-range:U+0000-00FF}}
*{{margin:0;box-sizing:border-box}}
body{{width:1200px;height:630px;background:#f7f6f2;font-family:U;color:#16202a;position:relative;overflow:hidden}}
.o,.s{{position:absolute;right:0;width:300px;height:315px}}
.o{{top:0;background:#f2780c}}.s{{bottom:0;background:#2457e6}}
.b{{position:absolute;left:72px;top:60px;display:flex;align-items:center;gap:18px;font-size:38px;letter-spacing:-.02em;color:#f2780c}}
.b img{{width:68px;height:68px;border-radius:18px}}.b i{{font-style:normal;color:#2457e6}}
h1{{position:absolute;left:72px;right:360px;top:190px;font-size:{{fs}}px;line-height:1.1;letter-spacing:-.02em}}
.t{{position:absolute;left:72px;bottom:54px;font-size:38px}}
"""
def html(title, icon):
    fs = 70 if len(title) <= 30 else 60 if len(title) <= 48 else 50
    return f"""<html><head><style>{CSS.replace('{fs}', str(fs))}</style></head><body><div class="o"></div><div class="s"></div>
<div class="b"><img src="data:image/png;base64,{icon}"><div>Вывоз<i>Груз</i></div></div><h1>{title}</h1><div class="t">8 708 825 56 90</div></body></html>"""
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
