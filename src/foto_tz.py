# -*- coding: utf-8 -*-
"""Служебная страница /foto/ для менеджера: какие фото нужны, названия файлов и готовые задания. Закрыта от поиска."""
import html
E = lambda s: html.escape(s, quote=True)

RULES = """Сделай одну реалистичную фотографию для сайта дорогой, аккуратной компании: она перевозит вещи и вывозит ненужное в Караганде.
Размер 1536×1024, горизонтальная.

Настроение: чистота, порядок, спокойствие, свежее утро. Зритель должен захотеть доверить этой компании свою квартиру.
Стиль: современная рекламная съёмка для каталога, как у хорошей мебельной или логистической компании. Мягкий солнечный свет, ясное голубое небо, светлые открытые тени, много воздуха, резкий главный предмет.
Место: новый жилой комплекс или современный офис. Светлые фасады, большие чистые окна, ровная сухая плитка, подстриженный газон, молодые деревья, лето.
Машина, если она есть в кадре, всегда одна и та же: небольшой белый грузовик с оранжевыми металлическими бортами, как на приложенном образце. Только что вымыт, блестит, без царапин. Номерной знак чистый, без цифр.
Цвета: белый, светло-серый, зелень, тёмно-синий и немного оранжевого на бортах и ремнях.
Вещи целые, чистые, сложены ровно и симметрично. В кадре мало предметов, фон простой.

Чего не должно быть: грязи, пыли, луж, дождя, снега, тумана, тёмного или пасмурного неба, рассыпанного мусора, ржавчины, трещин, старых домов, гаражей, подвалов, проводов, свалки.
На фото нет людей, рук и силуэтов. Нет букв, цифр, логотипов, вывесок и водяных знаков.
Главный предмет ближе к центру: края кадра на сайте могут обрезаться. Вещи стоят правдоподобно, у машины четыре колеса и ровные борта."""

MUSOR, GRUZ, OB = "Вывоз мусора", "Грузоперевозки", "Главная страница"
PH = [
 (OB, "hero.jpg", "Широкая полоса через весь экран", "Солнечное летнее утро у нового жилого комплекса. Белый грузовик с оранжевыми бортами и тёмно-синим тентом стоит боком на ровной светлой плитке, занимает среднюю треть кадра. Слева и справа много свободного места: светлый фасад, газон, молодые деревья. Небо чистое, тень от машины мягкая."),
 (MUSOR, "stroitelnyj-musor.jpg", "Строительный мусор", "Светлая комната после завершённого ремонта: белые стены, чистый бетонный пол, большое окно, солнце. У стены в один ровный ряд стоят шесть одинаковых новых белых мешков, плотно завязанных оранжевой лентой. Рядом аккуратно прислонены три ровные доски. Пол подметён, больше в комнате ничего нет."),
 (MUSOR, "vyvoz-mebeli.jpg", "Старая мебель", "У входа в новый жилой комплекс на светлой плитке стоит бежевый диван и деревянный шкаф, обе вещи целые и чистые, просто больше не нужны хозяевам. За ними открытый кузов белого грузовика с оранжевым бортом. Утреннее солнце сбоку, зелёный газон, порядок вокруг."),
 (MUSOR, "vyvoz-hlama.jpg", "Хлам из квартиры и гаража", "Просторная светлая кладовая, которую освободили: белые стены, пустые деревянные полки, чистый светлый пол. По центру ровно стоят четыре одинаковые картонные коробки, сложенный складной стул и торшер, всё готово к вывозу. Ощущение, что стало просторно и легко дышать."),
 (MUSOR, "sadovyj-musor.jpg", "Ветки и садовый мусор", "Ухоженный сад у современного светлого дома, лето, ровный зелёный газон. На дорожке из плитки лежат две аккуратные вязанки свежих веток с зелёными листьями, перетянутые оранжевым ремнём, рядом новый белый мешок. На заднем плане подстриженные кусты и часть белого грузовика."),
 (MUSOR, "demontazh.jpg", "Демонтаж с вывозом", "Просторная светлая квартира, где сняли старую перегородку: открытое пространство, большие окна, солнце, чистый пол. У стены ровной стопкой сложены доски, рядом прислонена белая снятая дверь и аккуратный штабель целых кирпичей. На полу защитная плёнка без складок."),
 (MUSOR, "tehnika.jpg", "Старая бытовая техника", "Светлый холл нового дома с большими окнами и светлым каменным полом. Белый холодильник закреплён двумя оранжевыми ремнями на новой грузовой тележке, рядом чистая белая стиральная машина. Под колёсами тележки постелена защитная дорожка. Мягкий дневной свет."),
 (GRUZ, "gazel.jpg", "Машина с грузчиками", "Белый грузовик с оранжевыми бортами стоит у нового жилого комплекса, снят спереди сбоку на высоте фар. Борт откинут, кузов пустой, пол из светлого дерева чистый. На полу ровно лежат свёрнутые оранжевые ремни, стопка серых одеял и новая грузовая тележка. Солнце, голубое небо, кузов блестит."),
 (GRUZ, "pereezd.jpg", "Квартирный переезд", "Светлая гостиная в новой квартире в день переезда: паркет из светлого дуба, белые стены, окно во всю стену, за ним зелень и небо. По центру ровная стопка одинаковых картонных коробок, рядом бежевое кресло, фикус в белом горшке и свёрнутый светлый ковёр. Солнечные полосы на полу."),
 (GRUZ, "ofisnyj-pereezd.jpg", "Офисный переезд", "Современный светлый офис с панорамными окнами на утренний город. Два белых стола стоят ровно, рядом три одинаковых офисных кресла и тележка с аккуратно сложенными коробками. Рабочие места уже собраны, ничего лишнего. Много света."),
 (GRUZ, "perevozka-mebeli.jpg", "Перевозка мебели и техники", "Взгляд внутрь чистого кузова грузовика с оранжевыми бортами. Светлый новый шкаф и белый холодильник стоят вплотную, углы закрыты серым стёганым одеялом, всё ровно притянуто двумя оранжевыми ремнями. Пол кузова из светлого дерева. Солнечный день, за бортом размытая зелень."),
 (GRUZ, "gruzchiki.jpg", "Услуги грузчиков", "Светлый вход в новый жилой комплекс, стеклянная дверь открыта. На чистой плитке стоит новая грузовая тележка с тремя ровными коробками, на верхней сложены новые рабочие перчатки с оранжевыми ладонями. Рядом свёрнутый оранжевый ремень и сложенное серое одеяло. Утреннее солнце."),
 (GRUZ, "mezhgorod.jpg", "Межгород по Казахстану", "Новая ровная трасса через летнюю казахстанскую степь, чёткая белая разметка, зелёная трава, далёкие голубые горы. Белый грузовик с оранжевыми бортами и тёмно-синим тентом едет по дороге, снят сбоку спереди, чистый, блестит на солнце. Ясное голубое небо с лёгкими облаками, много простора."),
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
document.querySelectorAll("input").forEach(function(i){var k="foto2:"+i.name;try{i.checked=localStorage.getItem(k)==="1"}catch(e){}function u(){i.closest("li").classList.toggle("done",i.checked)}u();i.onchange=function(){u();try{localStorage.setItem(k,i.checked?"1":"0")}catch(e){}}})"""

def item(fn, where, text, rules=True):
    return f'<li><div><p class="f">{fn}</p><p class="n">{where}</p></div><div><p class="p">{text}</p><button type="button" data-c="{E(text)}" data-r="{1 if rules else 0}">Скопировать задание</button><label><input type="checkbox" name="{fn}">Готово</label></div></li>'

def render():
    groups = "".join(f'<h2>{g}</h2><ul class="k">' + "".join(item(f, w, t) for gg, f, w, t in PH if gg == g) + "</ul>" for g in (OB, MUSOR, GRUZ))
    return f'''<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Фото для сайта vyvoz-gruz.kz</title><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#13202d"><link rel="icon" href="/favicon.ico"><style>{CSS}</style></head><body>
<header><div class="w"><h1>Фото для сайта <span style="white-space:nowrap">vyvoz-gruz.kz</span></h1><p>Нужно {len(PH)} фото. Все горизонтальные, 1536×1024, формат JPG или PNG. Файл назовите точно так, как написано у задания.</p>
<p>Нажмите «Скопировать задание», вставьте в ChatGPT вместе с образцом машины и сохраните результат под нужным названием. Общие правила копируются вместе с заданием. Каждое фото делайте отдельным сообщением.</p><p><b>Задания обновлены 28 декабря.</b> Если уже делали фото по старым, эти замените. Проверяйте каждое: светло, чисто, сухо. Если есть грязь, пасмурное небо или старый дом, попросите переделать.</p><p>Готовые файлы отправьте в исходном качестве: в WhatsApp через «Документ», а не как фото.</p></div></header>
<main class="w"><section class="ref"><img src="/assets/img/obrazets-mashina.jpg" width="1536" height="1024" alt="Белый бортовой грузовик с оранжевыми бортами"><div><h2>Образец машины</h2><p>Приложите эту картинку к заданиям, где есть грузовик. Так машина на всех фото будет одна и та же.</p><a class="b" href="/assets/img/obrazets-mashina.jpg" download="obrazets-mashina.jpg">Скачать образец</a></div></section>
{groups}
<h2>Общие правила для ChatGPT</h2><p>Уже входят в каждое задание на фото.</p><div class="r" id="rules">{RULES}</div></main><footer></footer><script>{JS}</script></body></html>'''
