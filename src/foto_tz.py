# -*- coding: utf-8 -*-
"""Служебная страница /foto/ для менеджера: какие фото нужны, названия файлов и готовые задания. Закрыта от поиска."""
import html
E = lambda s: html.escape(s, quote=True)

RULES = """Сделай одну реалистичную фотографию для сайта компании, которая вывозит мусор и перевозит грузы в Караганде.
Размер 1536×1024, горизонтальная.
Это должна быть живая съёмка с места работы, как у хорошего репортажного фотографа: естественный свет, настоящие фактуры, лёгкий износ вещей, глубина кадра. Не студия, не 3D, не рисунок, не рекламная открытка.
Место действия: обычный город Казахстана. Панельные и кирпичные дома в пять и девять этажей, дворы с асфальтом и тополями, гаражи, степь на горизонте.
Если в кадре есть машина, это всегда одна и та же: небольшой белый бортовой грузовик с оранжевыми металлическими бортами и деревянным полом кузова, как на приложенном образце. Номерной знак чистый, без цифр.
Цвета спокойные, природные. Оранжевый только на бортах машины, ремнях и мелких деталях.
На фото нет людей, рук и силуэтов. Нет букв, цифр, логотипов, вывесок и водяных знаков.
Главный предмет стоит ближе к центру: края кадра на сайте могут обрезаться.
Вещи стоят правдоподобно, ничего не висит в воздухе, у машины четыре колеса и ровные борта."""

MUSOR, GRUZ, OB = "Вывоз мусора", "Грузоперевозки", "Главная страница"
PH = [
 (OB, "hero.jpg", "Широкая полоса через весь экран", "Раннее зимнее утро во дворе пятиэтажки, низкое золотистое солнце и длинные тени, на асфальте тонкий снег. Белый грузовик с оранжевыми бортами снят сбоку, от края до края кадра. Борт откинут. В кузове плотно уложены старый диван, шкаф, белые мешки со строительным мусором и коробки, всё стянуто оранжевыми ремнями. Камера на высоте кузова. Дом на заднем плане чуть размыт."),
 (MUSOR, "stroitelnyj-musor.jpg", "Строительный мусор", "Подъезд панельного дома после ремонта квартиры, вид с улицы. У крыльца ровными рядами стоят двадцать плотных белых мешков со строительным мусором, рядом обломки гипсокартона, битая плитка и старая чугунная батарея. На асфальте белая строительная пыль. За мешками видна часть грузовика с открытым оранжевым бортом. Мягкий пасмурный свет."),
 (MUSOR, "vyvoz-mebeli.jpg", "Старая мебель", "Старая советская мебель вынесена из подъезда во двор: потёртый диван с выцветшей обивкой, полированный шкаф с одной открытой дверцей и два стула друг на друге. Рядом вплотную стоит открытый кузов грузовика с деревянным полом, от кузова к асфальту опущены две доски. Осень, жёлтые листья тополя, боковое вечернее солнце."),
 (MUSOR, "vyvoz-hlama.jpg", "Хлам из квартиры и гаража", "Старый кирпичный гараж в гаражном кооперативе, металлические ворота распахнуты. Внутри до потолка вещи: шины, доски, ржавый велосипед, коробки, банки, старый телевизор. Часть вещей уже вынесена и аккуратно сложена у ворот. Камера стоит прямо напротив, в глубину гаража падает луч солнца, в воздухе видна пыль."),
 (MUSOR, "sadovyj-musor.jpg", "Ветки и садовый мусор", "Дачный участок ранней весной. Кузов грузовика с оранжевыми бортами сверху заполнен срезанными ветками и стволами, стянутыми ремнём. Рядом на земле ручная пила, рабочие перчатки и три белых мешка с листьями. За машиной деревянный забор и голые яблони. Яркий прохладный дневной свет."),
 (MUSOR, "demontazh.jpg", "Демонтаж с вывозом", "Наполовину разобранный старый деревянный сарай на участке частного дома: одна стена уже снята, видны стропила и небо. Перед ним аккуратно рассортированы доски, листы шифера, старая дверь и куча битого кирпича. На досках лежат лом и кувалда. Вечерний тёплый свет, вдали степь."),
 (MUSOR, "tehnika.jpg", "Старая бытовая техника", "Лестничная площадка старого дома с зелёными стенами и бетонными ступенями. Старый округлый холодильник закреплён оранжевым ремнём на грузовой тележке, рядом стоят стиральная машина и газовая плита со следами времени. Под колёсами тележки постелен картон, чтобы не поцарапать пол. Свет из окна между этажами."),
 (GRUZ, "gazel.jpg", "Машина с грузчиками", "Белый грузовик с оранжевыми бортами стоит во дворе девятиэтажки, снят спереди сбоку с уровня колена. Борт откинут, кузов пустой и чистый, на деревянном полу лежат свёрнутые оранжевые ремни, стопка серых одеял для мебели и складная тележка. Асфальт мокрый после дождя, в лужах отражается машина."),
 (GRUZ, "pereezd.jpg", "Квартирный переезд", "Пустая светлая комната в день переезда. На паркете у окна картонные коробки, перевязанные шпагатом, свёрнутый ковёр, торшер, комнатный фикус и кресло в прозрачной плёнке. На обоях видны светлые прямоугольники от снятых картин. За окном двор с тополями. Утреннее солнце полосами ложится на пол."),
 (GRUZ, "ofisnyj-pereezd.jpg", "Офисный переезд", "Офис вечером, в день переезда. Рабочие столы составлены вместе, на них мониторы в пузырчатой плёнке, рядом офисные кресла и ровный ряд одинаковых коробок на тележке с колёсами. Свет выключен, через большие окна видны синие сумерки и огни города."),
 (GRUZ, "perevozka-mebeli.jpg", "Перевозка мебели и техники", "Взгляд внутрь кузова с открытым бортом. Новый светлый шкаф завёрнут в прозрачную плёнку, холодильник стоит вертикально, между ними серое стёганое одеяло. Всё притянуто к переднему борту оранжевыми ремнями с металлической трещоткой, трещотка на переднем плане в резкости. Дневной свет сбоку."),
 (GRUZ, "gruzchiki.jpg", "Услуги грузчиков", "Рабочий инструмент грузчика крупно, у открытой двери подъезда: металлическая тележка с тремя коробками, на верхней коробке пара рабочих перчаток с оранжевыми ладонями, рядом моток ремней и сложенное одеяло. За дверью видна лестница. Мягкий утренний свет."),
 (GRUZ, "mezhgorod.jpg", "Межгород по Казахстану", "Пустая прямая трасса через казахстанскую степь на закате. Белый грузовик с оранжевыми бортами, кузов закрыт тёмно-синим тентом, едет вдаль, снят сзади сбоку с обочины. Сухая жёлтая трава, далёкие сопки, огромное небо с высокими облаками. Небольшое размытие дороги от движения."),
]
LOGO = [
 ("logotip.png", "Прозрачный фон, 1536×1024", "Сделай логотип компании «Вывоз Груз» на прозрачном фоне, 1536×1024. Слова «ВЫВОЗ» и «ГРУЗ» стоят в две строки одинаковой ширины, плотный прямой шрифт без засечек, буквы ровные и читаются в маленьком размере. Слева простой знак: бортовой грузовик сбоку, у которого кузов собран из двух прямоугольников разной высоты. Только два цвета: белый (#FFFFFF) и оранжевый (#F5811F). Логотип будет стоять на тёмно-синем фоне. Без теней, градиентов, контуров, объёма, телефона и дополнительных слов."),
 ("ikonka.png", "Квадрат 1024×1024", "Сделай иконку приложения для компании «Вывоз Груз», квадрат 1024×1024. Тот же бортовой грузовик сбоку, что в логотипе: белая кабина и оранжевый кузов (#F5811F) на сплошном тёмно-синем фоне (#13202D) до самых краёв. Знак крупный, по центру, занимает около двух третей ширины. Без букв, рамок, скруглённых углов, теней и градиентов."),
]
CSS = """@font-face{font-family:G;font-weight:400;font-display:swap;src:url(/assets/fonts/geologica-cyrillic-400-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:G;font-weight:400;font-display:swap;src:url(/assets/fonts/geologica-latin-400-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+2000-206F}
@font-face{font-family:G;font-weight:800;font-display:swap;src:url(/assets/fonts/geologica-cyrillic-800-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:G;font-weight:800;font-display:swap;src:url(/assets/fonts/geologica-latin-800-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+2000-206F}
*{box-sizing:border-box}body{margin:0;background:#fff;color:#13202d;font:400 17px/1.5 G,system-ui,sans-serif}
.w{max-width:1180px;margin:0 auto;padding:0 20px}header{background:#13202d;color:#fff;padding:36px 0 40px}
h1{font-weight:800;font-size:clamp(32px,5vw,60px);line-height:1.05;letter-spacing:-.03em;margin:0 0 16px}h2{font-weight:800;font-size:clamp(26px,3.4vw,40px);letter-spacing:-.025em;line-height:1.1;margin:56px 0 8px}
header p{max-width:760px;margin:0 0 10px;color:#c9d4de}.k{list-style:none;margin:0;padding:0}.k li{display:grid;grid-template-columns:minmax(0,300px) minmax(0,1fr);gap:10px 36px;padding:26px 0;border-top:2px solid #13202d}
.f{font-weight:800;font-size:21px;line-height:1.25;overflow-wrap:anywhere;margin:0 0 4px}.n{margin:0;color:#55636f}.p{margin:0 0 16px}
button,.b{font:inherit;font-weight:800;border:0;border-radius:4px;background:#f5811f;color:#13202d;min-height:50px;padding:0 20px;cursor:pointer;display:inline-flex;align-items:center;text-decoration:none}button:hover,.b:hover{background:#ff9a45}
button.ok{background:#13202d;color:#fff}label{display:inline-flex;align-items:center;gap:10px;margin-left:18px;min-height:50px;cursor:pointer}input{width:22px;height:22px;accent-color:#13202d}
.done .p{opacity:.45}.ref{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:32px;align-items:center;margin-top:44px}.ref img{width:100%;height:auto;display:block;border-radius:4px}.ref h2{margin-top:0}
.r{white-space:pre-line;background:#e9eef2;padding:24px;border-radius:4px;margin:18px 0}footer{padding:48px 0 60px}
@media(max-width:760px){.k li,.ref{grid-template-columns:1fr}label{margin-left:12px}header{padding:26px 0 30px}}"""
JS = """document.querySelectorAll("[data-c]").forEach(function(b){b.onclick=function(){var r=document.getElementById("rules").textContent,t=b.dataset.r==="0"?b.dataset.c:r+"\\n\\nЧто на фото:\\n"+b.dataset.c;
function ok(){var s=b.textContent;b.textContent="Скопировано";b.classList.add("ok");setTimeout(function(){b.textContent=s;b.classList.remove("ok")},1600)}
function old(){var a=document.createElement("textarea");a.value=t;document.body.appendChild(a);a.select();document.execCommand("copy");a.remove();ok()}
navigator.clipboard?navigator.clipboard.writeText(t).then(ok,old):old()}});
document.querySelectorAll("input").forEach(function(i){var k="foto:"+i.name;try{i.checked=localStorage.getItem(k)==="1"}catch(e){}function u(){i.closest("li").classList.toggle("done",i.checked)}u();i.onchange=function(){u();try{localStorage.setItem(k,i.checked?"1":"0")}catch(e){}}})"""

def item(fn, where, text, rules=True):
    return f'<li><div><p class="f">{fn}</p><p class="n">{where}</p></div><div><p class="p">{text}</p><button type="button" data-c="{E(text)}" data-r="{1 if rules else 0}">Скопировать задание</button><label><input type="checkbox" name="{fn}">Готово</label></div></li>'

def render():
    groups = "".join(f'<h2>{g}</h2><ul class="k">' + "".join(item(f, w, t) for gg, f, w, t in PH if gg == g) + "</ul>" for g in (OB, MUSOR, GRUZ))
    logo = '<h2>Логотип и иконка</h2><ul class="k">' + "".join(item(f, w, t, False) for f, w, t in LOGO) + "</ul>"
    return f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Фото для сайта vyvoz-gruz.kz</title><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#13202d"><link rel="icon" href="/favicon.ico"><style>{CSS}</style></head><body>
<header><div class="w"><h1>Фото для сайта <span style="white-space:nowrap">vyvoz-gruz.kz</span></h1><p>Нужно {len(PH)} фото, логотип и иконка. Все фото горизонтальные, 1536×1024, формат JPG или PNG. Файл назовите точно так, как написано у задания.</p>
<p>Нажмите «Скопировать задание», вставьте в ChatGPT вместе с образцом машины и сохраните результат под нужным названием. Общие правила копируются вместе с заданием. Каждое фото делайте отдельным сообщением.</p><p>Готовые файлы отправьте в исходном качестве: в WhatsApp через «Документ», а не как фото.</p></div></header>
<main class="w"><section class="ref"><img src="/assets/img/obrazets-mashina.jpg" width="1536" height="1024" alt="Белый бортовой грузовик с оранжевыми бортами"><div><h2>Образец машины</h2><p>Приложите эту картинку к заданиям, где есть грузовик. Так машина на всех фото будет одна и та же.</p><a class="b" href="/assets/img/obrazets-mashina.jpg" download="obrazets-mashina.jpg">Скачать образец</a></div></section>
{groups}{logo}
<h2>Общие правила для ChatGPT</h2><p>Уже входят в каждое задание на фото.</p><div class="r" id="rules">{RULES}</div></main><footer></footer><script>{JS}</script></body></html>'''
