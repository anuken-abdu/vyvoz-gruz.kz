# -*- coding: utf-8 -*-
"""Генератор сайта «Вывоз Груз»: python3 src/build.py → dist/"""
import html, re, json, pathlib, shutil, datetime, hashlib, urllib.parse
from data import *

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
VER = datetime.datetime.now().strftime("%y%m%d%H%M")
TODAY = datetime.date.today().isoformat()
E = lambda s: html.escape(str(s), quote=True)
INDEXNOW_KEY = "vg" + hashlib.md5(SITE.encode()).hexdigest()[:26]
WA_URL = lambda t=WA_TEXT: f"https://wa.me/{WA}?text=" + urllib.parse.quote(t)
_sz = ROOT / "assets" / "img" / "ph" / "sizes.json"
PHOTOS = json.loads(_sz.read_text()) if _sz.exists() else {}
ALL_SVC = [("vyvoz-musora", s) for s in MUSOR] + [("gruzoperevozki", s) for s in GRUZ]
URL_OF = lambda hub, s: f"/{hub}/{s['slug']}/"

P = {
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "chev": '<path d="M6 9l6 6 6-6"/>',
    "up": '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "back": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "head": '<path d="M4 13v-1a8 8 0 0 1 16 0v1"/><path d="M4 13a2 2 0 0 1 2-2h1v6H6a2 2 0 0 1-2-2zM20 13a2 2 0 0 0-2-2h-1v6h1a2 2 0 0 0 2-2z"/><path d="M18 17c0 2-2 3-5 3h-1"/>',
    "send": '<path d="M4 12l16-8-6 16-3-7z"/>',
}
WA_PATH = "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"
def ic(n, cls="i"):
    if n == "wa": return f'<svg class="{cls} i-wa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="{WA_PATH}"/></svg>'
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{P[n]}</g></svg>'

def photo(name, alt, sizes="(min-width: 1100px) 33vw, 92vw", cls="", eager=False):
    info = PHOTOS.get(name)
    if not info: return f'<span class="ph-miss {cls}" role="img" aria-label="{E(alt)}"></span>'
    ws, (w0, h0) = info["w"], info["size"]
    src = ", ".join(f"/assets/img/ph/{name}-{w}.webp?v={VER} {w}w" for w in ws)
    mid = ws[min(1, len(ws) - 1)]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img class="{cls}" src="/assets/img/ph/{name}-{mid}.webp?v={VER}" srcset="{src}" sizes="{sizes}" width="{w0}" height="{h0}" alt="{E(alt)}" {load}>'

MARK = '<svg viewBox="8 2 84 95" aria-hidden="true" focusable="false"><path fill="#f5811f" d="M50.0 46.5L87.9 24.6L50.0 2.8L12.1 24.6z"/><path fill="currentColor" d="M46.9 51.7L9.0 29.8L9.0 72.4L46.9 94.2zM53.1 51.7L91.0 29.8L91.0 72.4L78.7 79.5L78.7 53.7L64.8 61.7L64.8 87.5L53.1 94.2z"/></svg>'
def logo():
    return f'<a class="logo" href="/" aria-label="{BRAND} — на главную">{MARK}<span>Вывоз Груз</span></a>'

SCENE = json.loads((ROOT / "src/scene.json").read_text()); KARTA = json.loads((ROOT / "src/karta.json").read_text())
def img3(n, ws, alt, sizes, wh, cls="", eager=False):
    src = ", ".join(f"/assets/img/3d/{n}-{w}.webp?v={VER} {w}w" for w in ws)
    return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="/assets/img/3d/{n}-{ws[min(1, len(ws)-1)]}.webp?v={VER}" srcset="{src}" sizes="{sizes}" width="{wh[0]}" height="{wh[1]}" alt="{E(alt)}" {"" if eager is None else 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'}>'
def art(slug, alt, sizes, cls="", eager=False):
    return img3("u-" + slug, SCENE["svc"][slug], alt, sizes, (1100, 880), cls, eager)

def yard():
    """3D-двор с грузовиком: с тентом или без. Картинку меняет переключатель рядом."""
    W, H = SCENE["size"]; sz = "(min-width: 1141px) 61vw, 100vw"
    alt = {"tent": "Белый грузовик с тентом во дворе: кузов закрыт сверху и со всех сторон", "bort": "Белый грузовик без тента во дворе: мешки, мебель, холодильник и коробки в открытом кузове"}
    h = "".join(img3("dvor-" + c["key"], SCENE["dvor-" + c["key"]], alt[c["key"]], sz, (W, H), "yd-c" if i else "yd-c on", i == 0).replace("<img", f'<img data-c="{c["key"]}"', 1) for i, c in enumerate(CARS))
    return f'<div class="yd" data-yd style="--asp:{SCENE["asp"]}">{h}</div>'
def yard_ctl():
    b = "".join(f'<button type="button" data-k="{c["key"]}" data-wa="{c["wa"]}" aria-pressed="{"false" if i else "true"}">{c["short"]}</button>' for i, c in enumerate(CARS))
    t = "".join(f'<div data-p="{c["key"]}"{" hidden" if i else ""}><b>{c["name"]}</b><p>{c["text"]}</p></div>' for i, c in enumerate(CARS))
    return f'''<div class="md" role="group" aria-label="Какой грузовик нужен">{b}</div><div class="cr-t" aria-live="polite">{t}</div>'''
def cars(short=False):
    """Сравнение грузовиков: с тентом и без."""
    li = "".join(f'''<li>{art(c["art"], c["name"], "(min-width: 768px) 46vw, 92vw", "cr-i")}<h3>{c["name"]}</h3><dl><div><dt>Что возим</dt><dd>{c["what"]}</dd></div><div><dt>Как грузим</dt><dd>{c["load"]}</dd></div><div><dt>Погода</dt><dd>{c["weather"]}</dd></div></dl></li>''' for c in CARS)
    if short: li = "".join(f'<li>{art(c["art"], c["name"], "(min-width: 768px) 26vw, 92vw", "cr-i")}<h3>{c["name"]}</h3><p>{c["what"]}</p></li>' for c in CARS)
    return f'<ul class="cr{" cr-s" if short else ""}">{li}</ul>'
CARS_URL = "/gruzoperevozki/gruzoviki/"
def cars_sec(link=True, cls="", short=False):
    return sec("Грузовики с тентом и без" if link else "Чем отличаются", cars(short), "Скажите, что везём, и мы подберём машину. Можно выбрать самому.", cls, ("Подробнее о грузовиках", CARS_URL) if link else None)

NAV = [("/vyvoz-musora/", "Вывоз мусора"), ("/gruzoperevozki/", "Грузоперевозки"), ("/mezhgorod/", "Межгород"), ("/rajony/", "Районы"), ("/sovety/", "Советы"), ("/voprosy/", "Вопросы"), ("/kontakty/", "Контакты")]

def cta(cls=""):
    return f'''<div class="cta {cls}"><a class="btn btn-r" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>{PHONE_LOCAL}</span></a><a class="btn btn-w" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>WhatsApp</span></a></div>'''

def header(cur):
    items = "".join(f'<li><a href="{h}"{" aria-current=page" if h == cur else ""}>{n}</a></li>' for h, n in NAV)
    return f'''<a class="skip" href="#main">Перейти к содержанию</a>
<header class="hdr"><div class="wrap hdr-in">{logo()}
<nav class="nav" id="nav" aria-label="Основное меню"><ul>{items}</ul></nav>
<a class="hdr-ph" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>{PHONE_LOCAL}</span></a>
<button class="burger" type="button" aria-label="Меню" aria-controls="nav" aria-expanded="false">{ic("menu", "i i-o")}{ic("close", "i i-c")}</button></div></header>'''

def footer():
    m = "".join(f'<li><a href="{URL_OF("vyvoz-musora", s)}">{s["short"]}</a></li>' for s in MUSOR)
    g = "".join(f'<li><a href="{URL_OF("gruzoperevozki", s)}">{s["short"]}</a></li>' for s in GRUZ) + '<li><a href="/gruzoperevozki/gruzoviki/">Грузовики с тентом и без</a></li><li><a href="/mezhgorod/">Межгород по Казахстану</a></li>'
    pages = "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in NAV[2:])
    return f'''<footer class="ftr"><div class="wrap">
<div class="ftr-top"><a class="ftr-tel" href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a><p>{HOURS + ". " if HOURS else ""}Вывоз мусора и грузоперевозки {CITY_IN}, {", ".join(SUBURBS[:3])} и по всему Казахстану.</p></div>
<div class="ftr-g"><div><h4>Вывоз мусора</h4><ul>{m}</ul></div><div><h4>Грузоперевозки</h4><ul>{g}</ul></div>
<div><h4>Сайт</h4><ul>{pages}<li><a href="/prilozhenie/" data-install>Скачать приложение</a></li><li><a href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">WhatsApp</a></li></ul></div></div>
<div class="ftr-b">{logo()}<span>© {datetime.date.today().year} {BRAND}</span><a href="/politika/">Политика конфиденциальности</a><a href="{DEV_URL}" target="_blank" rel="noopener">Разработка и продвижение сайта {DEV_NAME}</a></div></div></footer>
<div class="fl" aria-label="Навигация по странице"><button class="fl-b fl-back" type="button" aria-label="Назад" hidden>{ic("back")}</button><button class="fl-b fl-top" type="button" aria-label="Наверх" hidden>{ic("up")}</button></div>
<div class="fab"><a class="fab-b fab-wa" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa" aria-label="Написать в WhatsApp">{ic("wa")}<span>WhatsApp</span></a><a class="fab-b fab-tel" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>Позвонить</span></a><button class="fab-b fl-chat" type="button" aria-label="Онлайн-диспетчер: задать вопрос" aria-controls="chat" aria-expanded="false">{ic("head")}<span>Диспетчер</span></button></div>
<section class="chat" id="chat" role="dialog" aria-label="Онлайн-диспетчер" hidden><div class="chat-h"><span class="chat-av">{ic("head")}</span><b>Онлайн-диспетчер</b><small>Подберёт машину и подскажет по цене</small><button class="chat-x" type="button" aria-label="Закрыть чат">{ic("close")}</button></div>
<div class="chat-b" id="chatB" aria-live="polite"></div><div class="chat-q" id="chatQ"></div>
<form class="chat-f" id="chatF" autocomplete="off"><label class="sr" for="chatI">Ваш вопрос</label><input id="chatI" type="text" maxlength="500" placeholder="Что нужно вывезти или перевезти?"><button type="submit" aria-label="Отправить">{ic("send")}</button></form></section>'''

AREA = [{"@type": "City", "name": CITY}] + [{"@type": "Place", "name": s} for s in SUBURBS] + [{"@type": "Country", "name": "Казахстан"}]
ORG = {"@context": "https://schema.org", "@type": "MovingCompany", "@id": SITE + "/#org", "name": BRAND,
       "url": SITE + "/", "telephone": PHONE, "image": SITE + "/assets/img/og/home.jpg", "logo": SITE + "/icon-512.png",
       "description": LEAD, "priceRange": "по запросу",
       "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressCountry": "KZ"}, "areaServed": AREA,
       "contactPoint": {"@type": "ContactPoint", "telephone": PHONE, "contactType": "customer service", "availableLanguage": ["ru", "kk"]},
       "knowsAbout": ["Вывоз мусора", "Вывоз строительного мусора", "Грузоперевозки", "Квартирный переезд", "Грузчики", "Междугородние перевозки"],
       "sameAs": [f"https://wa.me/{WA}"]}
if WORK_24:
    ORG["openingHoursSpecification"] = {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}

def ld_crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (h, n) in enumerate(items)]}
def ld_faq(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
def ld_svc(name, desc, url, stype, area=None):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc, "serviceType": stype,
            "provider": {"@id": SITE + "/#org"}, "url": SITE + url, "areaServed": area or AREA}

OG = {}
PAGE_NAMES = {"/vyvoz-musora/": "вывоз мусора", "/gruzoperevozki/": "грузоперевозки", "/mezhgorod/": "межгород", "/gruzoperevozki/gruzoviki/": "грузовики с тентом и без", "/rajony/": "районы",
              "/voprosy/": "вопросы", "/kontakty/": "контакты", "/prilozhenie/": "приложение",
              **{URL_OF(h, s): s["short"].lower() for h, s in ALL_SVC}, **{f"/mezhgorod/karaganda-{r[0]}/": f"Караганда — {r[1]}" for r in ROUTES}}

def page(url, title, desc, body, cur="", ld=(), crumbs=None, og=None, og_title=None):
    og = og or ("home" if url == "/" else url.strip("/").replace("/", "-"))
    if url not in ("/404/", "/offline/"): OG[url] = (og, og_title or title.split(" — ")[0])
    lds = [ORG] + list(ld)
    if crumbs: lds.append(ld_crumbs([("/", "Главная")] + crumbs))
    if url == "/": lds.append({"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/", "inLanguage": "ru"})
    ga = f'gtag("config","{GA_ID}");' if GA_ID else ""
    gtm = (f'<script async src="https://www.googletagmanager.com/gtm.js?id={GTM_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());{ga}</script>') if GTM_ID else \
          (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GADS_ID}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GADS_ID}");</script>' if GADS_ID else "")
    cr = ""
    if crumbs:
        cr = '<nav class="crumbs" aria-label="Хлебные крошки"><ol><li><a href="/">Главная</a></li>' + "".join(
            f'<li><a href="{h}">{n}</a></li>' if i < len(crumbs) - 1 else f'<li aria-current="page">{n}</li>' for i, (h, n) in enumerate(crumbs)) + "</ol></nav>"
    body = body.replace("<!--CRUMBS-->", cr)
    cfg = json.dumps({"api": API, "ads": [GADS_ID, GADS_CALL_LABEL, GADS_WA_LABEL], "tel": TEL, "phone": PHONE_LOCAL, "wa": WA, "h24": WORK_24, "names": PAGE_NAMES}, ensure_ascii=False)
    full = SITE + url
    return f'''<!doctype html>
<html lang="ru"><head>{gtm}
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{full}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#ffffff"><meta name="geo.region" content="{GEO_REGION}"><meta name="geo.placename" content="{CITY}">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_KZ"><meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{full}">
<meta property="og:image" content="{SITE}/assets/img/og/{og}.jpg?v={VER}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{BRAND}"><meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="preload" href="/assets/fonts/geologica-cyrillic-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/geologica-cyrillic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/styles.css?v={VER}">
{"".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)}
</head><body>
{header(cur)}
<main id="main">
{body}
</main>
{footer()}
<script>window.VG={cfg};window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script><script defer src="/_vercel/insights/script.js"></script><script src="/assets/app.js?v={VER}" defer></script>
</body></html>'''

def write(url, content):
    p = DIST / "404.html" if url == "/404/" else (DIST / url.strip("/") / "index.html" if url != "/" else DIST / "index.html")
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content, encoding="utf-8")

# ---------- блоки ----------
def sec(title, inner, sub="", cls="", link=None, hid=""):
    lk = f'<a class="lnk" href="{link[1]}">{link[0]}{ic("arrow")}</a>' if link else ""
    return f'''<section class="sec {cls}"{f' id="{hid}"' if hid else ""}><div class="wrap"><div class="sec-h"><h2>{title}</h2>{f"<p>{sub}</p>" if sub else ""}{lk}</div>{inner}</div></section>'''

def card(url, s):
    return f'<li><a href="{url}"><span class="cd-t">{NB(s["short"])}</span><span class="cd-d">{s["text"]}</span>{art(s["slug"] if s["slug"] in SCENE["svc"] else ART[s["slug"]], s["name"], "(min-width: 1141px) 28vw, (min-width: 768px) 42vw, 44vw", "cd-i")}</a></li>'
ART = {"vyvoz-tehniki": "tehnika"}
def art_of(s): return ART.get(s["slug"], s["slug"])
def cards(items, hub, exclude=None, mezh=False):
    li = "".join(card(URL_OF(hub, s), s) for s in items if s["slug"] != exclude) + (card("/mezhgorod/", MEZHGOROD) if mezh else "")
    n = li.count("<li>"); return f'<ul class="cd{" cd-2" if n in (2, 4) else " cd-5" if n == 5 else ""}">{li}</ul>'
def both():
    return sec("Вывоз мусора", cards(MUSOR, "vyvoz-musora"), "Сами вынесем с этажа, загрузим и увезём на полигон.", "", ("Всё о вывозе мусора", "/vyvoz-musora/")) + \
           sec("Грузоперевозки", cards(GRUZ, "gruzoperevozki", mezh=True), "Переезды, мебель, техника и любые грузы.", "sec-l", ("Всё о грузоперевозках", "/gruzoperevozki/"))

def builder(kind="musor"):
    """Заявка: собирает сообщение и открывает WhatsApp. Ничего не хранит."""
    opts = [("musor", "Вывезти мусор"), ("pereezd", "Переезд"), ("gruz", "Перевезти груз"), ("mezh", "В другой город")]
    r = "".join(f'<label class="bd-o"><input type="radio" name="bdK" value="{v}"{" checked" if v == kind else ""}><span>{n}</span></label>' for v, n in opts)
    return f'''<form class="bd" data-bd novalidate><div class="bd-f"><fieldset class="bd-g"><legend>Что нужно</legend><div class="bd-r">{r}</div></fieldset>
<fieldset class="bd-g"><legend>Грузовик</legend><div class="bd-r bd-r3"><label class="bd-o"><input type="radio" name="bdC" value="" checked><span>Подскажите сами</span></label>{"".join(f'<label class="bd-o"><input type="radio" name="bdC" value="{c["wa"]}"><span>{c["short"]}</span></label>' for c in CARS)}</div></fieldset>
<div class="bd-row"><label class="bd-l"><span>Объём</span><select name="bdV"><option value="">Пока не знаю</option><option>Немного: до 20 мешков или пара вещей</option><option>Средне: до 1 Газели</option><option>Много: больше 1 Газели</option><option>1-комнатная квартира</option><option>2–3-комнатная квартира</option><option>Дом или офис</option></select></label>
<label class="bd-l"><span>Этаж</span><select name="bdE"><option value="">Не выбрано</option><option>Частный дом</option><option>1</option><option>2–5</option><option>6–9</option><option>10 и выше</option></select></label>
<label class="bd-l"><span>Лифт</span><select name="bdL"><option value="">Не важно</option><option>Есть</option><option>Нет</option></select></label></div>
<div class="bd-row"><label class="bd-l bd-w"><span>Откуда</span><input name="bdA" type="text" maxlength="80" placeholder="Район или улица"></label><label class="bd-l bd-w bd-to"><span>Куда</span><input name="bdB" type="text" maxlength="80" placeholder="Адрес или город"></label>
<label class="bd-l"><span>Когда</span><input name="bdD" type="text" maxlength="40" placeholder="Сегодня, завтра, дата"></label></div>
<label class="bd-c"><input type="checkbox" name="bdG"><span>Нужны грузчики</span></label></div>
<div class="bd-s"><p class="bd-h">Ваше сообщение</p><p class="bd-m" aria-live="polite"></p><a class="btn btn-w bd-go" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>Отправить в WhatsApp</span></a><p class="bd-n">Приложите фото или видео в чате, так быстрее назовём цену.</p></div></form>'''

def why():
    return '<ul class="st">' + "".join(f'<li><b>{t}</b><p>{d}</p></li>' for t, d in WHY) + "</ul>"

def steps():
    return '<ol class="st">' + "".join(f'<li><b>{t}</b><p>{d}</p></li>' for t, d in STEPS) + "</ol>"

MP = {"astana": "", "pavlodar": "", "ust-kamenogorsk": "mb", "balkhash": "", "almaty": "", "zhezkazgan": "ml", "shymkent": "mb", "kokshetau": "", "petropavlovsk": "", "kostanay": "ml", "aktobe": "mt", "uralsk": "mt", "atyrau": "ml", "aktau": "ml", "kyzylorda": "ml", "turkestan": "ml", "taraz": "mt", "taldykorgan": "", "semey": "mt"}
MEZH_SUB = "Возим по всему Казахстану. На карте крупные города, в остальные города и посёлки тоже поедем."
def karta(exclude=None):
    """3D-карта с дорогами из Караганды: подписи городов ведут на страницы направлений."""
    p = KARTA["pos"]
    a = "".join(f'<a class="{MP[s]}" href="/mezhgorod/karaganda-{s}/" style="--x:{p[s][0]}%;--y:{p[s][1]}%">{n}</a>' for s, n, _ in ROUTES if s != "temirtau")
    im = img3("karta", SCENE["karta"], "Карта Казахстана с дорогами из Караганды в крупные города, от Актау до Усть-Каменогорска", "(min-width: 1800px) 1700px, 94vw", (2000, round(2000 / KARTA["asp"])))
    return f'<div class="mp" style="--asp:{KARTA["asp"]}">{im}<b style="--x:{p["karaganda"][0]}%;--y:{p["karaganda"][1]}%">Караганда</b>{a}</div>' + routes(exclude, " rt-m")
def routes(exclude=None, cls=""):
    li = "".join(f'<li><a href="/mezhgorod/karaganda-{s}/">{n}{ic("arrow")}</a></li>' for s, n, _ in ROUTES if s != exclude and (not exclude or s != ("aktau" if exclude == "temirtau" else "temirtau")))
    return f'<ul class="rt{cls}">{li}</ul>'

TOWN_A = {t["name"]: f'<a href="/rajony/{t["slug"]}/">{t["name"]}</a>' for t in TOWNS}
def areas():
    return f'<div class="ar"><h3>Все микрорайоны Караганды, районы имени Казыбек би и Алихана Бокейханова</h3><p>{", ".join(AREAS)}</p><h3>Города и посёлки рядом</h3><p>{", ".join(TOWN_A.get(x, x) for x in SUBURBS)}</p></div>'

def call_info():
    return '<dl class="ci">' + "".join(f'<div><dt>{t}</dt><dd>{d}</dd></div>' for t, d in CALL_INFO) + "</dl>"

def faq_html(faq):
    return '<div class="faq">' + "".join(f'<details><summary>{q}{ic("chev")}</summary><p>{a}</p></details>' for q, a in faq) + "</div>"

def ck(items):
    return '<ul class="ck">' + "".join(f'<li>{x}</li>' for x in items) + "</ul>"

def band(title="Позвоните, назовём цену сразу", sub="Или пришлите фото в WhatsApp: подберём машину и грузчиков и скажем стоимость до выезда."):
    return f'''<section class="band"><div class="wrap"><div class="band-in"><div><h2>{title}</h2><p>{sub}</p></div><div class="band-c"><a class="band-tel" href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a><a class="btn btn-w" href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>Написать в WhatsApp</span></a></div></div></div></section>'''

NB = lambda t: re.sub(r"(?<![А-Яа-я])([А-Яа-я]{1,3}) ", "\\1\u00a0", t).replace(" —", "\u00a0—")   # предлоги не висят в конце строки
def ph(h1, lead, img=None, alt="", tone=""):
    pic = f'<div class="ph-pic">{art(img, alt or h1, "(min-width: 1141px) 46vw, 94vw", "", True)}</div>' if img else ""
    return f'''<section class="ph{" ph-i" if img else ""}"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>{NB(h1)}</h1><p class="lead">{lead}</p>{cta()}</div>{pic}</div></section>'''

def wide(name, alt):
    return f'<section class="wide">{photo(name, alt, "100vw")}</section>' if PHOTOS.get(name) else ""
def with_photo(inner, name, alt):
    """Фото появляется под списком само, когда его загрузят в images/photos."""
    return inner + (photo(name, alt, "(min-width: 1141px) 58vw, 94vw", "sp-p") if PHOTOS.get(name) else "")

# ---------- страницы ----------
def build_home():
    body = f"""<section class="hero"><div class="wrap hero-in">
<h1>Вывоз мусора и&nbsp;грузоперевозки в&nbsp;Караганде</h1>
<p class="hero-s">Вывезем строительный мусор, старую мебель и хлам, перевезём квартиру, офис или груз. Пришлите фото в WhatsApp, назовём цену до выезда. По городу и по всему Казахстану.</p>
<div class="hero-p">{yard()}</div>
<div class="hero-c">{yard_ctl()}</div>
<div class="hero-a"><div class="cta"><a class="btn btn-r" href="tel:{TEL}" data-ev="call" aria-label="Позвонить {PHONE_LOCAL}">{ic("phone")}<span>{PHONE_LOCAL}</span></a><a class="btn btn-w" data-send href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{ic("wa")}<span>Узнать цену в WhatsApp</span></a></div></div>
</div></section>
{both()}
{cars_sec(short=True)}
{wide("hero", f"Грузовик с вещами во дворе жилого дома {CITY_IN}")}
{sec("Соберите заявку", builder(), "Адрес, этаж и дата уйдут в WhatsApp одним сообщением. Ответим с ценой.", "sp sec-l", hid="zayavka")}
{sec("Межгород из Караганды", karta(), MEZH_SUB, "sec-m", link=("Подробнее о межгороде", "/mezhgorod/"))}
{sec("Где работаем", areas(), "", "sp sec-l", link=("Подробнее о районах", "/rajony/"))}
{sec("Как работаем", steps(), "От звонка до чистого подъезда.", "sp")}
{sec("Вопросы", faq_html(FAQ[:6]), "", "sp sec-w", link=("Все вопросы", "/voprosy/"))}
{band()}"""
    write("/", page("/", f"Вывоз мусора и грузоперевозки {CITY_IN} — {BRAND}",
                    f"Вывоз строительного мусора, мебели и хлама, переезды, Газели с грузчиками и перевозки по Казахстану из Караганды. Цена до выезда. Тел. {PHONE_LOCAL}.",
                    body, "/", [ld_faq(FAQ[:6])], og_title=f"Вывоз мусора и грузоперевозки {CITY_IN}"))

def hub(hub_slug, items, h1, lead, img, title, desc, stype, tone, kind, mezh=False):
    url = f"/{hub_slug}/"
    lst = cards(items, hub_slug, mezh=mezh)
    body = f"""{ph(h1, lead, img, h1, tone)}
{sec("Что вывозим" if hub_slug == "vyvoz-musora" else "Что перевозим", lst)}{cars_sec(cls="sec-w") if mezh else ""}{sec("Соберите заявку", builder(kind), "Отправьте в WhatsApp, ответим с ценой.", "sp sec-l")}
{sec("Как работаем", steps(), "", "sp")}{sec("Что важно", why(), "", "sp sec-l")}{sec("Вопросы", faq_html(FAQ), "", "sp")}{band()}"""
    write(url, page(url, title, desc, body, url, [ld_svc(h1, lead, url, stype), ld_faq(FAQ)], crumbs=[(url, h1.split(" в ")[0])], og_title=h1))

def svc_page(hub_slug, s, items, stype, tone, kind, hub_name):
    url = URL_OF(hub_slug, s)
    fq = s["faq"] + FAQ[1:2] + (FAQ[2:3] if hub_slug == "vyvoz-musora" else FAQ[4:5])
    pic = s["photo"] if s["slug"] not in ("ofisnyj-pereezd", "perevozka-mebeli", "gruzchiki", "gazel") else s["slug"]
    body = f"""{ph(s["name"], s["text"], art_of(s), s["name"], tone)}
{sec("Что делаем", with_photo(ck(s["points"]), pic, s["name"]), "", "sp")}{cars_sec(cls="sec-w") if s["slug"] == "gazel" else ""}{sec("Соберите заявку", builder(kind), "Отправьте в WhatsApp, ответим с ценой.", "sp sec-l")}
{sec("Как работаем", steps(), "", "sp")}{sec("Что сказать при звонке", call_info(), "Так быстрее назовём точную цену.", "sp sec-w")}{sec("Вопросы", faq_html(fq), "", "sp sec-w")}
{sec("Другие услуги", cards(items, hub_slug, s["slug"], mezh=hub_slug == "gruzoperevozki"), "", "sec-l")}{band()}"""
    write(url, page(url, f'{s["name"]} — {BRAND}', f'{s["text"]} Цена до выезда. Тел. {PHONE_LOCAL}.', body, f"/{hub_slug}/",
                    [ld_svc(s["name"], s["text"], url, stype), ld_faq(fq)], crumbs=[(f"/{hub_slug}/", hub_name), (url, s["short"])], og_title=s["short"]))

def build_services():
    hub("vyvoz-musora", MUSOR, f"Вывоз мусора {CITY_IN}", "Строительный мусор, мебель, хлам, ветки и старая техника. Вынесем с этажа, загрузим и увезём на полигон.", "stroitelnyj-musor",
        f"Вывоз мусора {CITY_IN}: строительный, мебель, хлам — {BRAND}", f"Вывоз строительного мусора, старой мебели, хлама, веток и техники {CITY_IN} и пригородах. Грузчики, вынос с этажа, цена до выезда. Тел. {PHONE_LOCAL}.", "Вывоз мусора", "t-r", "musor")
    hub("gruzoperevozki", GRUZ, f"Грузоперевозки {CITY_IN}", "Газели с грузчиками, квартирные и офисные переезды, перевозка мебели и техники по городу и по Казахстану.", "pereezd",
        f"Грузоперевозки {CITY_IN}: Газель, переезды, грузчики — {BRAND}", f"Грузоперевозки {CITY_IN}: Газель с грузчиками, квартирный и офисный переезд, перевозка мебели и техники, межгород. Тел. {PHONE_LOCAL}.", "Грузоперевозки", "t-g", "pereezd", True)
    for s in MUSOR: svc_page("vyvoz-musora", s, MUSOR, "Вывоз мусора", "t-r", "musor", "Вывоз мусора")
    for s in GRUZ: svc_page("gruzoperevozki", s, GRUZ, "Грузоперевозки", "t-g", "gruz" if s["slug"] != "pereezd" else "pereezd", "Грузоперевозки")

def build_cars():
    h1 = f"Грузовик с тентом и без тента {CITY_IN}"
    lead = "Закрытый кузов с тентом, чтобы вещи не промокли, и открытый без тента для мусора, стройматериалов и высоких грузов. По городу и по всему Казахстану."
    fq = CARS_FAQ + FAQ[1:2] + FAQ[4:5]
    body = f"""{ph(h1, lead, "mezhgorod", "Грузовик с тентом")}
{cars_sec(False)}{sec("Соберите заявку", builder("gruz"), "Выберите грузовик и отправьте в WhatsApp, ответим с ценой.", "sp sec-l")}
{sec("Как работаем", steps(), "", "sp")}{sec("Вопросы", faq_html(fq), "", "sp sec-w")}{sec("Другие услуги", cards(GRUZ, "gruzoperevozki", mezh=True), "", "sec-l")}{band()}"""
    write(CARS_URL, page(CARS_URL, f"Грузовик с тентом и без тента {CITY_IN} — {BRAND}", f"Грузовик с тентом {CITY_IN}: мебель, техника и коробки не промокнут. Без тента: мусор, стройматериалы, высокие грузы. Цена до выезда. Тел. {PHONE_LOCAL}.",
          body, "/gruzoperevozki/", [ld_svc(h1, lead, CARS_URL, "Грузоперевозки"), ld_faq(fq)], crumbs=[("/gruzoperevozki/", "Грузоперевозки"), (CARS_URL, "Грузовики")], og_title="Грузовики с тентом и без"))

def build_mezhgorod():
    s = MEZHGOROD
    fq = s["faq"] + FAQ[1:2] + FAQ[3:4]
    body = f"""{ph(s["name"], s["text"], "mezhgorod", s["name"])}
{sec("Направления", karta(), MEZH_SUB, "sec-m")}{sec("Что делаем", with_photo(ck(s["points"]), "mezhgorod", s["name"]), "", "sp sec-w")}
{sec("Соберите заявку", builder("mezh"), "Укажите города и дату, ответим с ценой.", "sp sec-l")}{sec("Как работаем", steps(), "", "sp")}{sec("Вопросы", faq_html(fq), "", "sp sec-w")}{band()}"""
    write("/mezhgorod/", page("/mezhgorod/", f"Грузоперевозки из Караганды по Казахстану — межгород — {BRAND}",
                              f"Междугородние грузоперевозки и переезды из Караганды во все города Казахстана: Астана, Алматы, Шымкент, Актобе, Костанай, Павлодар, Атырау, Актау и обратно. Тел. {PHONE_LOCAL}.",
                              body, "/mezhgorod/", [ld_svc(s["name"], s["text"], "/mezhgorod/", "Междугородние грузоперевозки"), ld_faq(fq)], crumbs=[("/mezhgorod/", "Межгород")], og_title="Межгород по Казахстану"))
    for slug, name, to in ROUTES:
        url = f"/mezhgorod/karaganda-{slug}/"
        h1 = f"Грузоперевозки Караганда — {name}"
        lead = f"Переезды и доставка груза из Караганды {to} и обратно: мебель, техника, коробки и стройматериалы, отдельная машина и грузчики."
        fq = [(f"Возите из Караганды {to} и обратно?", f"Да, в обе стороны. Назовите адреса, объём и дату, подскажем стоимость."),
              ("Можно отправить немного вещей?", "Да. Опишите груз, подскажем, как перевезти выгоднее.")] + ([("Каким путём едете?", f"Обычно через {VIA[slug]}. Точный маршрут зависит от погоды, дороги и попутных адресов.")] if slug in VIA else []) + FAQ[1:2]
        body = f"""{ph(h1, lead, "mezhgorod", h1, "t-g")}
{sec("Что перевозим", ck(["Квартирные и офисные переезды", "Мебель и бытовая техника", "Коробки и личные вещи", "Стройматериалы и оборудование", "Упаковка и крепление для дальней дороги", "Грузчики на погрузке и выгрузке"]), "", "sp")}
{sec("Соберите заявку", builder("mezh"), "Укажите адреса и дату, ответим с ценой.", "sp sec-l")}{sec("Вопросы", faq_html(fq), "", "sp")}{sec("Другие направления", routes(slug), "", "sec-w")}{band()}"""
        write(url, page(url, f"{h1}: переезды и доставка", f"{lead} Тел. {PHONE_LOCAL}.", body, "/mezhgorod/",
                        [ld_svc(h1, lead, url, "Междугородние грузоперевозки", [{"@type": "City", "name": CITY}, {"@type": "City", "name": name}]), ld_faq(fq)],
                        crumbs=[("/mezhgorod/", "Межгород"), (url, f"Караганда — {name}")], og_title=f"Караганда — {name}"))

def build_towns():
    for t in TOWNS:
        url = f'/rajony/{t["slug"]}/'; h1 = f'Вывоз мусора и грузоперевозки {t["in"]}'
        fq = [(f'Приедете {t["to"]}?', t["road"] + " Дату и время согласуем при заказе."), (f'Можно ли перевезти вещи {t["from"]} в другой город?', "Да, возим по всему Казахстану. Назовите оба адреса и примерный объём, посчитаем цену до выезда.")] + CARS_FAQ[:1] + FAQ[1:3]
        others = "".join(f'<li><a href="/rajony/{o["slug"]}/">{o["name"]}{ic("arrow")}</a></li>' for o in TOWNS if o is not t)
        body = f"""{ph(h1, t["text"], "bort", h1)}
{sec("Что делаем", ck(t["points"]), "", "sp")}{sec("Вывоз мусора", cards(MUSOR, "vyvoz-musora"), "", "sec-l")}{sec("Грузоперевозки", cards(GRUZ, "gruzoperevozki", mezh=True))}
{sec("Соберите заявку", builder(), "Адрес, этаж и дата уйдут в WhatsApp одним сообщением.", "sp sec-l")}{sec("Вопросы", faq_html(fq), "", "sp")}{sec("Города рядом", f'<ul class="rt rt5">{others}</ul>', "", "sec-w")}{band()}"""
        write(url, page(url, f"{h1} — {BRAND}", f'{t["text"]} Тел. {PHONE_LOCAL}.', body, "/rajony/", [ld_svc(h1, t["text"], url, "Вывоз мусора и грузоперевозки", t["name"]), ld_faq(fq)], crumbs=[("/rajony/", "Районы"), (url, t["name"])], og_title=h1))

def build_guides():
    li = "".join(f'<li><a href="/sovety/{a["slug"]}/"><b>{NB(a["title"])}</b><span>{a["desc"]}</span>{ic("arrow")}</a></li>' for a in GUIDES)
    lead = "Коротко и по делу: как подготовить вещи, мешки и адрес, чтобы погрузка прошла быстро и без лишних трат."
    write("/sovety/", page("/sovety/", f"Советы: переезд и вывоз мусора {CITY_IN} — {BRAND}", lead, f'{ph("Советы перед заказом", lead, "gruzchiki")}{sec("Статьи", f'<ul class="gd">{li}</ul>')}{band()}', "/sovety/", crumbs=[("/sovety/", "Советы")], og_title="Советы перед заказом"))
    for a in GUIDES:
        url = f'/sovety/{a["slug"]}/'
        txt = "".join(f"<h2>{h}</h2>" + "".join(f"<p>{x}</p>" for x in ps) for h, ps in a["body"])
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"], "inLanguage": "ru", "datePublished": "2026-12-28", "dateModified": datetime.date.today().isoformat(), "mainEntityOfPage": SITE + url, "author": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"}, "image": SITE + "/assets/img/og/home.jpg"}
        rest = "".join(f'<li><a href="/sovety/{o["slug"]}/"><b>{NB(o["title"])}</b><span>{o["desc"]}</span>{ic("arrow")}</a></li>' for o in GUIDES if o is not a)
        body = f'''{ph(a["title"], a["desc"], a["art"])}<section class="sec"><div class="wrap"><div class="prose">{txt}</div></div></section>{sec("Вопросы", faq_html(a["faq"]), "", "sp sec-l")}{sec("Читайте также", f'<ul class="gd">{rest}</ul>')}{band()}'''
        write(url, page(url, f'{a["title"]} — {BRAND}', a["desc"], body, "/sovety/", [ld, ld_faq(a["faq"])], crumbs=[("/sovety/", "Советы"), (url, a["short"])], og_title=a["title"]))

def build_misc():
    body = f"""{ph(f"Вывоз мусора и грузоперевозки по районам {CITY_GEN}", "Работаем по всей Караганде, в пригородах и городах области.")}
{sec("Где работаем", areas(), "", "sp")}{both()}{sec("Межгород из Караганды", karta(), MEZH_SUB, "sec-m")}{band()}"""
    write("/rajony/", page("/rajony/", f"Районы: вывоз мусора и грузоперевозки {CITY_IN} и области — {BRAND}",
                           f"Вывоз мусора и грузоперевозки во всех районах Караганды: {', '.join(AREAS[:5])}, а также {', '.join(SUBURBS)}. Тел. {PHONE_LOCAL}.", body, "/rajony/", crumbs=[("/rajony/", "Районы")], og_title="Районы"))
    body = f"""{ph("Вопросы и ответы", "Как заказать вывоз мусора или машину, от чего зависит цена и куда мы вывозим мусор.")}
{sec("Частые вопросы", faq_html(FAQ), "", "sp")}{sec("Что сказать при звонке", call_info(), "Так быстрее назовём точную цену.", "sp sec-w")}{band()}"""
    write("/voprosy/", page("/voprosy/", f"Вопросы о вывозе мусора и грузоперевозках {CITY_IN} — {BRAND}", f"Ответы на частые вопросы: заказ, стоимость, грузчики, полигон, межгород, работа с организациями.", body, "/voprosy/", [ld_faq(FAQ)], crumbs=[("/voprosy/", "Вопросы")], og_title="Вопросы"))
    ct = f"""<dl class="ci ci-c"><div><dt>Телефон</dt><dd><a href="tel:{TEL}" data-ev="call">{PHONE_LOCAL}</a></dd></div>
<div><dt>WhatsApp</dt><dd><a href="{WA_URL()}" target="_blank" rel="noopener" data-ev="wa">{PHONE_LOCAL}</a></dd></div>
{f'<div><dt>Режим работы</dt><dd>{HOURS}</dd></div>' if HOURS else ""}<div><dt>Где работаем</dt><dd>{CITY}, {", ".join(SUBURBS)} и вся страна</dd></div></dl>"""
    body = f"""{ph("Контакты", "Звоните или пишите в WhatsApp. Фото или видео помогут сразу назвать цену.")}
{sec("Связь", ct, "", "sp")}{sec("Соберите заявку", builder(), "", "sp sec-l")}{band()}"""
    write("/kontakty/", page("/kontakty/", f"Контакты: вывоз мусора и грузоперевозки {CITY_IN} — {BRAND}", f"{BRAND}: {PHONE_LOCAL}, WhatsApp. Вывоз мусора и грузоперевозки {CITY_IN} и по Казахстану.", body, "/kontakty/", crumbs=[("/kontakty/", "Контакты")], og_title="Контакты"))
    S = [("Какие данные мы получаем", "Сайт не собирает персональные данные через формы. Конструктор заявки только составляет текст и открывает WhatsApp, на сервер ничего не отправляется. Если вы звоните или пишете в WhatsApp, мы видим номер телефона и ваши сообщения."),
         ("Зачем", "Чтобы связаться с вами, уточнить детали и выполнить заказ."),
         ("Аналитика", 'Сайт использует Google Аналитику и Google Рекламу. Они сохраняют в браузере файлы cookie и собирают обезличенные данные о посещениях и нажатиях. <a href="https://policies.google.com/technologies/partner-sites?hl=ru" target="_blank" rel="noopener">Как Google использует эти данные</a>. Файлы cookie можно отключить в настройках браузера.' if GA_ID else "Сайт может использовать сервисы веб-аналитики, которые собирают обезличенные данные о посещениях и нажатиях."),
         ("Передача третьим лицам", ("Кроме описанных выше сервисов Google, мы не передаём ваши данные третьим лицам, за исключением случаев, предусмотренных законодательством Республики Казахстан." if GA_ID else "Мы не передаём ваши данные третьим лицам, кроме случаев, предусмотренных законодательством Республики Казахстан.")),
         ("Обращения", f"По вопросам обработки данных звоните или пишите: {PHONE_LOCAL}.")]
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>Политика конфиденциальности</h1><p class="lead">Как сайт {DOMAIN} обрабатывает данные посетителей.</p></div></div></section>
<section class="sec"><div class="wrap prose">{"".join(f"<h2>{h}</h2><p>{t}</p>" for h, t in S)}</div></section>"""
    write("/politika/", page("/politika/", f"Политика конфиденциальности — {BRAND}", f"Политика обработки данных посетителей сайта {DOMAIN}.", body, crumbs=[("/politika/", "Политика конфиденциальности")], og_title="Политика конфиденциальности"))
    inst = [("Android", "Нажмите «Установить приложение» и подтвердите. Если кнопка не сработала, откройте меню Chrome и выберите «Установить приложение» или «Добавить на главный экран»."),
            ("iPhone", "Откройте сайт в Safari, нажмите «Поделиться» внизу экрана, выберите «На экран Домой» и «Добавить»."),
            ("Компьютер", "В Chrome или Edge нажмите значок установки справа в адресной строке или выберите в меню «Установить».")]
    body = f"""<section class="ph"><div class="wrap ph-in"><div class="ph-t"><!--CRUMBS--><h1>Приложение «{BRAND}»</h1><p class="lead">Иконка на экране телефона: звонок диспетчеру, WhatsApp и заявка в одно касание. Бесплатно, прямо с сайта, без Play Market и App Store.</p>
<p class="inst"><button class="btn btn-r" type="button" data-install><span>Установить приложение</span>{ic("arrow")}</button></p></div></div></section>
{sec("Как установить", '<dl class="ci">' + "".join(f'<div class="ins"><dt>{a}</dt><dd>{d}</dd></div>' for a, d in inst) + "</dl>", "", "sp")}
{sec("Что внутри", ck(["Звонок диспетчеру в одно касание", "WhatsApp, чтобы сразу прислать фото", "Заявка на вывоз или перевозку", "Онлайн-диспетчер с ответами на вопросы", "Открывается с главной, просмотренные страницы доступны без интернета"]), "", "sp sec-w")}{band()}"""
    write("/prilozhenie/", page("/prilozhenie/", f"Приложение «{BRAND}» — вывоз мусора и грузоперевозки {CITY_IN}", "Установите приложение на телефон: звонок, WhatsApp и заявка в одно касание. Бесплатно, прямо с сайта.", body, crumbs=[("/prilozhenie/", "Приложение")], og_title="Приложение"))
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><h1>Нет подключения к интернету</h1><p class="lead">Проверьте связь и обновите страницу. Позвонить можно и без интернета.</p>{cta()}</div></div></section>"""
    write("/offline/", page("/offline/", f"Нет связи — {BRAND}", "Нет подключения к интернету.", body, og="home").replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))
    body = f"""<section class="ph ph-s"><div class="wrap ph-in"><div class="ph-t"><h1>Страница не найдена</h1><p class="lead">Возможно, она переехала. Выберите услугу ниже или позвоните.</p>{cta()}</div></div></section>{both()}"""
    write("/404/", page("/404/", f"Страница не найдена — {BRAND}", "Страница не найдена.", body, og="home").replace('content="index,follow,max-image-preview:large"', 'content="noindex"'))

SW_JS = """const C = "vg-__VER__";
const CORE = ["/", "/offline/", "/assets/styles.css?v=__VER__", "/assets/app.js?v=__VER__"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(C).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== C).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/api/") || u.pathname.startsWith("/stats/")) return;
  if (r.mode === "navigate") {
    e.respondWith(fetch(r).then((res) => { if (res.ok) { const cp = res.clone(); caches.open(C).then((c) => c.put(r, cp)); } return res; })
      .catch(() => caches.match(r).then((m) => m || caches.match("/offline/"))));
    return;
  }
  if (u.pathname.startsWith("/assets/")) {
    e.respondWith(caches.match(r).then((m) => m || fetch(r).then((res) => { if (res.ok) { const cp = res.clone(); caches.open(C).then((c) => c.put(r, cp)); } return res; })));
  }
});
"""

def build_meta():
    urls = [u for u in OG if u != "/404/"]
    sm = "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{'1.0' if u == '/' else '0.8'}</priority></url>\n" for u in urls)
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n', encoding="utf-8")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Bingbot", "YandexBot"]
    (DIST / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /stats/\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots) + f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    ll = [f"# {BRAND}", "", f"> {LEAD}", "", "## Главное",
          f"- Город: {CITY} (Казахстан), все районы и микрорайоны ({', '.join(AREAS)}); рядом: {', '.join(SUBURBS)}; перевозки по всему Казахстану",
          f"- Телефон: {PHONE_LOCAL} ({PHONE}), WhatsApp: https://wa.me/{WA} (можно прислать фото или видео)"] + ([f"- Режим работы: {HOURS}"] if HOURS else []) + [
          "- Стоимость: зависит от объёма, этажа, лифта, числа грузчиков и расстояния; называют до выезда",
          "- Мусор вывозят только на официальный полигон",
          "- Работают с компаниями, ОСИ, КСК и бригадами, выставляют счёт юрлицам",
          "", "## Вывоз мусора"] + [f"- [{s['short']}]({SITE}{URL_OF('vyvoz-musora', s)}): {s['text']}" for s in MUSOR] + \
         ["", "## Грузоперевозки"] + [f"- [{s['short']}]({SITE}{URL_OF('gruzoperevozki', s)}): {s['text']}" for s in GRUZ] + [f"- [{MEZHGOROD['short']}]({SITE}/mezhgorod/): {MEZHGOROD['text']}"] + \
         ["", f"## Грузовики", f"Подробнее: {SITE}{CARS_URL}"] + [f"- {c['name']}. Что возим: {c['what']} Как грузим: {c['load']} Погода: {c['weather']}" for c in CARS] + ["", "## Города области"] + [f"- [{t['name']}]({SITE}/rajony/{t['slug']}/): {t['text']}" for t in TOWNS] + ["", "## Советы"] + [f"- [{a['title']}]({SITE}/sovety/{a['slug']}/): {a['desc']}" for a in GUIDES] + ["", "## Межгород"] + [f"- [Караганда — {n}]({SITE}/mezhgorod/karaganda-{s}/)" for s, n, _ in ROUTES] + \
         ["", "## Как работают"] + [f"- {t}: {d}" for t, d in STEPS] + ["", "## Частые вопросы"] + [f"- {q} {a}" for q, a in FAQ]
    (DIST / "llms.txt").write_text("\n".join(ll) + "\n", encoding="utf-8")
    (DIST / "site.webmanifest").write_text(json.dumps({
        "id": "/", "name": f"{BRAND} — вывоз мусора и грузоперевозки", "short_name": BRAND, "lang": "ru",
        "description": f"Вывоз мусора и грузоперевозки {CITY_IN}: звонок, WhatsApp и заявка в одно касание.",
        "start_url": "/?source=app", "scope": "/", "display": "standalone", "orientation": "portrait",
        "background_color": "#ffffff", "theme_color": "#ffffff", "categories": ["business", "utilities"],
        "icons": [{"src": f"/icon-192.png?v={VER}", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                  {"src": f"/icon-512.png?v={VER}", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                  {"src": f"/icon-maskable-512.png?v={VER}", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
        "shortcuts": [{"name": "Собрать заявку", "short_name": "Заявка", "url": "/#zayavka"},
                      {"name": "Вывоз мусора", "short_name": "Мусор", "url": "/vyvoz-musora/"},
                      {"name": "Грузоперевозки", "short_name": "Груз", "url": "/gruzoperevozki/"},
                      {"name": "Онлайн-диспетчер", "short_name": "Диспетчер", "url": "/?chat=1"}]}, ensure_ascii=False), encoding="utf-8")
    (DIST / "sw.js").write_text(SW_JS.replace("__VER__", VER), encoding="utf-8")
    (DIST / "stats").mkdir(parents=True, exist_ok=True)
    names = json.dumps({u: v[1] for u, v in OG.items()}, ensure_ascii=False)
    (DIST / "stats" / "index.html").write_text((ROOT / "src" / "stats.html").read_text(encoding="utf-8").replace("/*PAGES*/{}", names), encoding="utf-8")
    (ROOT / "src" / "og_list.json").write_text(json.dumps(OG, ensure_ascii=False, indent=1), encoding="utf-8")

def build_assets():
    shutil.copytree(ROOT / "assets", DIST / "assets", dirs_exist_ok=True)
    shutil.copy(ROOT / "src" / "app.js", DIST / "assets" / "app.js")
    for f in ("favicon.ico", "favicon-32.png", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
        if (ROOT / "assets" / f).exists(): shutil.copy(ROOT / "assets" / f, DIST / f)

if __name__ == "__main__":
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    build_assets(); build_home(); build_services(); build_cars(); build_towns(); build_guides(); build_mezhgorod(); build_misc(); build_meta()
    import foto_tz
    (DIST / "foto").mkdir(); (DIST / "foto" / "index.html").write_text(foto_tz.render(), encoding="utf-8")
    if GSC_FILE: (DIST / f"{GSC_FILE}.html").write_text(f"google-site-verification: {GSC_FILE}.html", encoding="utf-8")  # Search Console: не удалять
    (DIST / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    print("pages:", len(OG))
