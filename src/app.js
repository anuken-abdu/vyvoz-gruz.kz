/* Вывоз-Груз: меню, «назад/наверх», онлайн-помощник, учёт звонков и WhatsApp в Google Ads */
(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var CFG = window.VG || {}, API = CFG.api || "", body = document.body;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- меню ---------- */
  var burger = $(".burger");
  function setNav(o) { body.classList.toggle("nav-open", o); if (burger) burger.setAttribute("aria-expanded", o ? "true" : "false"); }
  if (burger) burger.addEventListener("click", function () { setNav(!body.classList.contains("nav-open")); });
  $$(".nav a").forEach(function (a) { a.addEventListener("click", function () { setNav(false); }); });
  window.addEventListener("resize", function () { if (window.innerWidth > 1140) setNav(false); });

  /* ---------- конверсии ---------- */
  var ADS = CFG.ads || [], last = {};
  function conv(ev) {
    if (!window.gtag) return;
    var now = Date.now(); if (last[ev] && now - last[ev] < 1500) return; last[ev] = now;
    try {
      window.gtag("event", ev === "call" ? "phone_click" : "whatsapp_click", { transport_type: "beacon" });
      var label = ev === "call" ? ADS[1] : ADS[2];
      if (ADS[0] && label) window.gtag("event", "conversion", { send_to: ADS[0] + "/" + label, value: 1.0, currency: "USD", transport_type: "beacon" });
      // конверсия Google Ads по событию тега Google (ads_conversion_phone_call_lead)
      if (ev === "call") window.gtag("event", "ads_conversion_phone_call_lead", { transport_type: "beacon" });
    } catch (e) {}
  }
  /* ---------- отчёт о посетителях (Telegram) ---------- */
  var T0 = Date.now(), sent = {};
  var MDL = "", OV = "";
  // модель телефона Android (Chrome, Samsung Internet, Edge, Opera); iPhone определяется на сервере по размеру экрана
  try { if (navigator.userAgentData && navigator.userAgentData.getHighEntropyValues) navigator.userAgentData.getHighEntropyValues(["model", "platformVersion"]).then(function (v) { MDL = (v && v.model) || ""; OV = (v && v.platformVersion) || ""; }).catch(function () {}); } catch (e) {}
  function hit(t) {
    try {
      if (navigator.webdriver) return;
      var st = window.sessionStorage, ls = window.localStorage;
      if (t === "pv") { if (st.getItem("_vg")) return; st.setItem("_vg", "1"); ls.setItem("_vgn", String((+ls.getItem("_vgn") || 0) + 1)); }
      else { if (sent[t] && Date.now() - sent[t] < 60000) return; sent[t] = Date.now(); }
      var q = {}, u = new URLSearchParams(location.search);
      ["gclid", "gbraid", "wbraid", "utm_source", "utm_campaign", "source"].forEach(function (k) { var v = u.get(k); if (v) q[k] = v.slice(0, 80); });
      if (t === "pv") st.setItem("_vgq", JSON.stringify({ q: q, r: document.referrer || "" }));
      var first = {}; try { first = JSON.parse(st.getItem("_vgq") || "{}"); } catch (e) {}
      var data = JSON.stringify({ t: t, p: location.pathname, r: first.r || document.referrer || "", q: first.q || q, n: +ls.getItem("_vgn") || 1, d: t === "pv" ? 0 : Math.round((Date.now() - T0) / 1000), m: MDL.slice(0, 60), ov: OV.slice(0, 12), sw: screen.width, sh: screen.height, dpr: window.devicePixelRatio || 1, tp: navigator.maxTouchPoints || 0 });
      if (navigator.sendBeacon) navigator.sendBeacon(API + "/api/hit/", new Blob([data], { type: "text/plain;charset=UTF-8" }));
      else fetch(API + "/api/hit/", { method: "POST", headers: { "content-type": "text/plain;charset=UTF-8" }, body: data, keepalive: true });
    } catch (e) {}
  }
  window.__hit = hit;
  // «новый посетитель» — только после действия живого человека: прокрутка, касание, клик, клавиша или движение мыши.
  // Роботы (проверки Google, превью ссылок) страницу только загружают, поэтому не попадают ни в Telegram, ни в статистику.
  (function () {
    var done = false, moves = 0, evs = ["scroll", "pointerdown", "touchstart", "keydown", "mousemove", "wheel"];
    function human(e) {
      if (done) return;
      if (e.type === "mousemove" && ++moves < 4) return;
      if (e.type === "scroll" && (window.scrollY || 0) < 30) return;
      if (Date.now() - T0 < 600) return;
      done = true; evs.forEach(function (n) { window.removeEventListener(n, human, true); });
      hit("pv");
    }
    evs.forEach(function (n) { window.addEventListener(n, human, { capture: true, passive: true }); });
  })();
  window.addEventListener("appinstalled", function () { hit("app"); });
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-ev]"); if (a) { conv(a.getAttribute("data-ev")); hit(a.getAttribute("data-ev")); }
  });

  /* ---------- назад / наверх ---------- */
  var bBack = $(".fl-back"), bTop = $(".fl-top");
  var inner = location.pathname !== "/";
  if (bBack) {
    bBack.hidden = !inner;
    bBack.addEventListener("click", function () {
      var same = false; try { same = document.referrer && new URL(document.referrer).host === location.host; } catch (e) {}
      if (same && history.length > 1) { history.back(); return; }
      var cr = $$(".crumbs a"); location.href = cr.length ? cr[cr.length - 1].getAttribute("href") : "/";
    });
  }
  if (bTop) bTop.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" }); });
  var tick = false;
  function onScroll() {
    tick = false;
    var y = window.pageYOffset || document.documentElement.scrollTop;
    if (bTop) bTop.hidden = y < 600;
    var end = y + window.innerHeight >= document.documentElement.scrollHeight - 160;
    body.classList.toggle("at-end", end && y > 300);
  }
  window.addEventListener("scroll", function () { if (!tick) { tick = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* приложение: установка с сайта */
  (function () {
    var all = function (q) { return Array.prototype.slice.call(document.querySelectorAll(q)); };
    var standalone = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
    var deferred = null, ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
    var hide = function () { all("[data-install]").forEach(function (b) { (b.closest("li") || b).hidden = true; }); };
    if (standalone) hide();
    window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferred = e; });
    window.addEventListener("appinstalled", function () { deferred = null; hide(); });
    all("[data-install]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        if (deferred) { e.preventDefault(); deferred.prompt(); deferred.userChoice.then(function () { deferred = null; }); }
        else if (b.tagName === "BUTTON") {
          var t = all(".ins")[ios ? 1 : 0];
          if (t) { t.scrollIntoView({ behavior: "smooth", block: "center" }); t.classList.add("ins-on"); setTimeout(function () { t.classList.remove("ins-on"); }, 2200); }
        }
      });
    });
    if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost"))
      window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); });
  })();

  /* ================= онлайн-помощник ================= */
  var chat = $("#chat"), fab = $(".fl-chat"), cb = $("#chatB"), cq = $("#chatQ"), cf = $("#chatF"), ci = $("#chatI");
  if (!chat) return;
  var hist = [], started = false, busy = false, apiOk = true;
    var PH = CFG.phone || "", H24 = !!CFG.h24;

  function openChat() {
    if (!chat.hidden) return;
    hit("chat");
    chat.hidden = false; body.classList.add("chat-open"); fab.setAttribute("aria-expanded", "true");
    try { if (!(history.state && history.state.chat)) history.pushState({ chat: 1 }, ""); } catch (e) {}
    if (!started) { started = true; say("Здравствуйте! Я онлайн-диспетчер. Подскажу по вывозу мусора и перевозкам. Что нужно: вывезти мусор, переезд или перевезти груз?", QUICK); }
    if (window.innerWidth > 767) setTimeout(function () { ci.focus(); }, 50);
  }
  function hideChat() { if (chat.hidden) return; chat.hidden = true; body.classList.remove("chat-open"); fab.setAttribute("aria-expanded", "false"); fab.focus(); }
  function closeChat() { if (chat.hidden) return; if (history.state && history.state.chat) history.back(); else hideChat(); }
  window.addEventListener("popstate", function () { if (!(history.state && history.state.chat)) hideChat(); });
  if (/[?&]chat=1/.test(location.search)) setTimeout(openChat, 300);
  fab.addEventListener("click", function () { chat.hidden ? openChat() : closeChat(); });
  $(".chat-x").addEventListener("click", closeChat);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { setNav(false); closeChat(); } });

  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function linkify(s) {
    return esc(s).replace(/(\/(?:vyvoz-musora|gruzoperevozki|mezhgorod|rajony|voprosy|kontakty|prilozhenie)[a-z0-9\-\/]*)/g, function (u) { var n = (CFG.names || {})[u]; return '<a href="' + u + '">' + (n || u) + '</a>'; })
      .replace(/(8 708 825 56 90)/g, '<a href="tel:' + CFG.tel + '" data-ev="call">$1</a>');
  }
  function add(role, text) {
    var m = document.createElement("div"); m.className = "msg " + (role === "u" ? "msg-u" : "msg-b");
    m.innerHTML = role === "u" ? esc(text) : linkify(text);
    if (role !== "u" && hist.some(function (h) { return h.role === "user"; })) {
      $$(".msg-wa", cb).forEach(function (x) { x.remove(); });
      var a = document.createElement("a"); a.className = "msg-wa"; a.href = waHref(); a.target = "_blank"; a.rel = "noopener"; a.setAttribute("data-ev", "wa");
      a.textContent = "Продолжить в WhatsApp"; m.appendChild(a);
    }
    cb.appendChild(m); cb.scrollTop = cb.scrollHeight;
  }
  function dots() { var t = document.createElement("div"); t.className = "msg msg-b dots"; t.innerHTML = "<i></i><i></i><i></i>"; cb.appendChild(t); cb.scrollTop = cb.scrollHeight; return t; }
  function say(text, quick) {
    var t = dots();
    setTimeout(function () { t.remove(); add("b", text); hist.push({ role: "assistant", content: text }); setQuick(quick); }, Math.min(1300, 350 + text.length * 5));
  }
  var QUICK = ["Строительный мусор", "Старая мебель", "Переезд", "Газель с грузчиками", "В другой город", "Сколько стоит?"];
  function setQuick(list) {
    cq.innerHTML = "";
    (list || QUICK).forEach(function (q) { var b = document.createElement("button"); b.type = "button"; b.textContent = q; b.addEventListener("click", function () { ask(q); }); cq.appendChild(b); });
  }
  // WhatsApp из чата — с текстом разговора, чтобы диспетчер сразу видел детали
  // в конце переписки бот сам даёт ссылку на WhatsApp с текстом разговора — диспетчер сразу видит детали
  function waHref() {
    var u = hist.filter(function (h) { return h.role === "user"; }).map(function (h) { return h.content; }).join(". ");
    var t = "Здравствуйте! Пишу с сайта vyvoz-gruz.kz." + (u ? " " + u.slice(0, 600) : "");
    return "https://wa.me/" + CFG.wa + "?text=" + encodeURIComponent(t);
  }
  function ask(text) {
    text = String(text || "").trim(); if (!text || busy) return;
    add("u", text); hist.push({ role: "user", content: text }); cq.innerHTML = "";
    var local = kb(text);
    if (local && local.instant) return say(local.a, local.q);
    if (!apiOk) return say((local || FALLBACK).a, (local || FALLBACK).q);
    busy = true; var t = dots();
    var ctrl = window.AbortController ? new AbortController() : null, timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 12000);
    fetch(API + "/api/chat/", { method: "POST", headers: { "content-type": "text/plain;charset=UTF-8" }, body: JSON.stringify({ messages: hist.slice(-12), page: location.pathname }), signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (j) { if (!j.reply) throw new Error("empty"); clearTimeout(timer); t.remove(); add("b", j.reply); hist.push({ role: "assistant", content: j.reply }); setQuick(local && local.q); busy = false; })
      .catch(function () { clearTimeout(timer); t.remove(); apiOk = false; busy = false; var r = local || FALLBACK; say(r.a, r.q); });
  }
  cf.addEventListener("submit", function (e) { e.preventDefault(); var v = ci.value; ci.value = ""; ask(v); });

  /* ---------- база ответов (работает и без ИИ) ---------- */
  var CALL = "Позвоните " + PH + " или напишите в WhatsApp по ссылке ниже: можно прислать фото или видео.";
  var FALLBACK = { a: "Точнее подскажет диспетчер. " + CALL + " Скажите, что нужно вывезти или перевезти, адрес, этаж и дату.", q: ["Сколько стоит?", "Как заказать?"] };
  var KB = [
    { k: ["привет", "здравств", "добрый", "салем", "сәлем"], instant: 1, a: "Здравствуйте! Что нужно: вывезти мусор, переезд или перевезти груз? Подскажите адрес и этаж." },
    { k: ["спасибо", "рахмет"], instant: 1, a: "Пожалуйста! Если понадобится машина — " + CALL },
    { k: ["бот", "робот", "живой", "человек"], instant: 1, a: "Я онлайн-помощник сайта. Связаться с диспетчером: " + CALL },
    { k: ["срочно", "сейчас", "сегодня", "вызвать", "заказать", "приехать", "быстро"], a: "Звоните прямо сейчас: " + PH + ". Скажите, что везём, адрес, этаж и есть ли лифт. Фото можно прислать в WhatsApp.", q: ["Сколько стоит?", "Нужны грузчики"] },
    { k: ["стоим", "цена", "сколько стоит", "почем", "почём", "прайс", "тариф", "тенге", "₸", "дорого"], a: "Цена зависит от объёма, этажа и лифта, числа грузчиков и расстояния. Диспетчер назовёт её до выезда: " + PH + ". Быстрее всего прислать фото в WhatsApp.", q: ["Строительный мусор", "Переезд"] },
    { pri: 2, k: ["строит", "строй", "ремонт", "мешк", "штукатур", "плитк", "гипсокартон", "кирпич", "бетон"], a: "Вывозим строительный мусор: мешки после ремонта, обломки, двери, окна, ванны. Грузчики вынесут с этажа, в Газель помещается обычно 80–100 мешков. Подробнее — /vyvoz-musora/stroitelnyj-musor/.", q: ["Сколько стоит?", "Можно сегодня?"] },
    { pri: 2, k: ["мебел", "диван", "шкаф", "кроват", "матрас", "кухн"], a: "Старую мебель разберём на месте, вынесем и увезём: /vyvoz-musora/vyvoz-mebeli/. Если нужно не выбросить, а перевезти, смотрите /gruzoperevozki/perevozka-mebeli/." },
    { pri: 2, k: ["хлам", "гараж", "подвал", "балкон", "дач", "старые вещи", "после жильцов"], a: "Освободим квартиру, гараж, подвал или дачу: соберём, вынесем и подметём. Подробнее — /vyvoz-musora/vyvoz-hlama/." },
    { pri: 2, k: ["ветк", "спил", "дерев", "листв", "садов", "трав"], a: "Вывозим ветки, спил и садовый мусор, крупное пилим на месте. Подробнее — /vyvoz-musora/sadovyj-musor/." },
    { pri: 2, k: ["демонтаж", "снести", "разобрать", "сарай", "забор", "теплиц", "перегород"], a: "Разберём сарай, забор, теплицу или перегородку и сразу вывезем мусор. Несущие стены не трогаем. Подробнее — /vyvoz-musora/demontazh/." },
    { pri: 2, k: ["холодильн", "стиральн", "плит", "телевизор", "техник", "водонагрев", "кондиционер"], a: "Старую технику вынесем и сдадим на переработку: /vyvoz-musora/vyvoz-tehniki/. Перевезти технику на новое место тоже можем: /gruzoperevozki/perevozka-mebeli/." },
    { pri: 2, k: ["переезд", "переех", "квартир"], a: "Переезд под ключ: разборка и сборка мебели, упаковка, погрузка, перевозка и подъём на этаж. Подробнее — /gruzoperevozki/pereezd/.", q: ["Сколько стоит?", "Нужны грузчики"] },
    { pri: 2, k: ["офис", "магазин", "склад", "организац", "юрлиц", "счет", "счёт", "договор", "оси", "кск"], a: "Работаем с компаниями: офисные переезды, вывоз мусора с объектов, счёт для юрлиц. Подробнее — /gruzoperevozki/ofisnyj-pereezd/." },
    { pri: 2, k: ["газел", "машин", "грузов", "перевез", "перевоз", "доставк", "olx", "олх"], a: "Газель для перевозки мебели, техники, коробок и стройматериалов по городу, можно с грузчиками. Подробнее — /gruzoperevozki/gazel/." },
    { pri: 2, k: ["грузчик"], a: "Грузчики приезжают вместе с машиной или отдельно: погрузка, разгрузка, подъём на этаж. Подробнее — /gruzoperevozki/gruzchiki/." },
    { pri: 3, k: ["межгород", "другой город", "астан", "алмат", "темиртау", "балхаш", "жезказган", "павлодар", "шымкент", "усть-камен", "актау", "актоб", "атырау", "кокшетау", "костанай", "кызылорд", "петропавл", "в семей", "талдыкорган", "тараз", "туркестан", "уральск", "экибастуз", "по казахстану"], a: "Возим из Караганды по всему Казахстану и обратно: переезды, мебель, техника, грузы. Подробнее — /mezhgorod/.", q: ["Сколько стоит?", "Как заказать?"] },
    { k: ["темиртау", "сарань", "абай", "шахтинск", "топар", "долинк", "майкудук", "юго-восток", "пришахтинск", "сортировк", "район"], a: "Работаем по всей Караганде и в городах рядом: Темиртау, Сарань, Абай, Шахтинск. Подробнее — /rajony/." },
    { k: ["полигон", "свалк", "куда вывоз", "куда везете", "куда везёте"], a: "Мусор вывозим только на официальный полигон, не выбрасываем на пустырях." },
    { k: ["как заказать", "заявк", "оформ"], a: "Позвоните " + PH + " или соберите заявку на главной странице, она откроется в WhatsApp. Приложите фото, так быстрее назовём цену." },
    { k: ["ночь", "ночью", "круглосуточ", "выходн", "праздник", "время работы", "до скольки"], a: H24 ? "Работаем круглосуточно, без выходных. " + CALL : "Время уточните у диспетчера: " + PH + ". Выезды в выходные согласуем заранее." },
    { k: ["оплат", "kaspi", "каспи", "наличн", "перевод", "карт"], a: "Способ оплаты уточните у диспетчера: " + PH + "." },
    { k: ["номер", "телефон", "контакт", "whatsapp", "ватсап", "позвон"], instant: 1, a: "Телефон и WhatsApp: " + PH + ". Номер можно нажать, а ссылка на WhatsApp — ниже." },
  ];
  function kb(text) {
    var t = " " + text.toLowerCase().replace(/ё/g, "е") + " ", best = null, sc = 0;
    KB.forEach(function (it) { var s = 0; it.k.forEach(function (k) { if (t.indexOf(k.replace(/ё/g, "е")) > -1) s += k.length; }); s *= it.pri || 1; if (s > sc) { sc = s; best = it; } });
    return best ? { a: best.a, q: best.q, instant: best.instant } : null;
  }

})();

/* ---------- 3D-двор: вещи грузятся в машину, список уходит в WhatsApp ---------- */
(function () {
  var CFG = window.VG || {}, yd = document.querySelector("[data-yd]"); if (!yd) return;
  var all = function (q, c) { return Array.prototype.slice.call((c || document).querySelectorAll(q)); };
  var chs = all("[data-t]"), md = all("[data-k]"), send = document.querySelector("[data-send]"), base = send && send.href;
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches, kind = "musor", touched = false, S = {};
  function el(k, s) { return yd.querySelector(".yd-" + s + '[data-i="' + k + '"]'); }
  function chip(k) { return chs.filter(function (b) { return b.getAttribute("data-t") === k; })[0]; }
  chs.forEach(function (b) { var k = b.getAttribute("data-t"); S[k] = b.getAttribute("aria-pressed") === "true"; });
  function name(k) { return chip(k).getAttribute(kind === "musor" ? "data-m" : "data-g"); }
  function put(k, on) {
    if (!name(k)) on = false;
    if (S[k] === on) return; S[k] = on;
    var a = el(k, "a"), b = el(k, "b"), d = b.getAttribute("data-d").split(","), c = chip(k);
    c.setAttribute("aria-pressed", on ? "true" : "false");
    var x = -d[0] / 100 * yd.clientWidth, y = -d[1] / 100 * yd.clientHeight, up = yd.clientHeight * .16;
    b.getAnimations && b.getAnimations().forEach(function (q) { q.cancel(); });
    function end() { b.classList.remove("fly"); a.classList.toggle("on", S[k]); b.classList.toggle("on", S[k]); }
    if (calm || !b.animate) return end();
    b.classList.add("on", "fly"); a.classList.add("on");
    var K = [{ transform: "translate(" + x + "px," + y + "px)" }, { transform: "translate(" + x * .55 + "px," + (y * .55 - up) + "px)", offset: .5 }, { transform: "translate(0,0)" }];
    if (!on) K = [{ transform: K[2].transform }, K[1], { transform: K[0].transform }];
    var an = b.animate(K, { duration: 620, easing: "cubic-bezier(.45,.05,.35,1)" });
    an.onfinish = end;
  }
  function say() {
    var L = Object.keys(S).filter(function (k) { return S[k]; }).map(function (k) { return name(k).toLowerCase().replace("стиральная машина", "стиральную машину"); });
    window.VGload = touched ? { kind: kind, list: L } : null;
    if (send) send.href = touched && L.length ? "https://wa.me/" + CFG.wa + "?text=" + encodeURIComponent("Здравствуйте! Нужно " + (kind === "musor" ? "вывезти" : "перевезти") + ": " + L.join(", ") + ".\nСколько будет стоить?") : base;
    document.dispatchEvent(new Event("vgload"));
  }
  function tap(k) { touched = true; put(k, !S[k]); say(); }
  chs.forEach(function (b) { b.addEventListener("click", function () { tap(b.getAttribute("data-t")); }); });
  all(".yd-a,.yd-b", yd).forEach(function (b) { b.addEventListener("click", function () { tap(b.getAttribute("data-i")); }); });
  md.forEach(function (m) {
    m.addEventListener("click", function () {
      touched = true; kind = m.getAttribute("data-k");
      md.forEach(function (q) { q.setAttribute("aria-pressed", q === m ? "true" : "false"); });
      Object.keys(S).forEach(function (k) {
        var n = name(k), c = chip(k); c.hidden = !n; if (n) c.textContent = n;
        if (!n) { S[k] = false; c.setAttribute("aria-pressed", "false"); el(k, "a").classList.remove("on"); el(k, "b").classList.remove("on", "fly"); }
        el(k, "a").classList.toggle("off", !n); el(k, "b").classList.toggle("off", !n);
      });
      say();
    });
  });
  // подсказка: одна вещь грузится сама, чтобы было видно, что двор живой
  if (!calm) window.addEventListener("load", function () { setTimeout(function () { if (!touched) put("shkaf", true); }, 1300); });
})();

/* ---------- заявка → WhatsApp ---------- */
(function () {
  var CFG = window.VG || {};
  Array.prototype.slice.call(document.querySelectorAll("[data-bd]")).forEach(function (f) {
    var out = f.querySelector(".bd-m"), go = f.querySelector(".bd-go"), to = f.querySelector(".bd-to");
    var K = { musor: "Нужно вывезти мусор", pereezd: "Нужен переезд", gruz: "Нужно перевезти груз", mezh: "Нужна перевозка в другой город" };
    function v(n) { var e = f.elements[n]; return e ? String(e.value || "").trim() : ""; }
    function upd() {
      var k = (f.querySelector("input[name=bdK]:checked") || {}).value || "musor";
      if (to) to.hidden = k === "musor";
      var L = ["Здравствуйте! " + K[k] + "."], G = window.VGload;
      if (G && G.list.length) { if (k === "musor") L[0] = "Здравствуйте! Нужно вывезти: " + G.list.join(", ") + "."; else L.push("Перевезти: " + G.list.join(", ") + "."); }
      if (v("bdV")) L.push("Объём: " + v("bdV").toLowerCase() + ".");
      var et = v("bdE") === "Частный дом" ? "Частный дом." : v("bdE") ? "Этаж: " + v("bdE") + (v("bdL") ? ", лифт " + v("bdL").toLowerCase() : "") + "." : "";
      if (et) L.push(et);
      if (v("bdA")) L.push((k === "musor" ? "Адрес: " : "Откуда: ") + v("bdA") + ".");
      if (k !== "musor" && v("bdB")) L.push("Куда: " + v("bdB") + ".");
      if (v("bdD")) L.push("Когда: " + v("bdD") + ".");
      if (f.elements.bdG && f.elements.bdG.checked) L.push("Нужны грузчики.");
      L.push("Сколько будет стоить?");
      var t = L.join("\n");
      out.textContent = t;
      go.href = "https://wa.me/" + CFG.wa + "?text=" + encodeURIComponent(t);
    }
    f.addEventListener("input", upd); f.addEventListener("change", upd);
    f.addEventListener("submit", function (e) { e.preventDefault(); });
    document.addEventListener("vgload", function () {
      var G = window.VGload, r = f.querySelector('input[name=bdK][value="' + (G && G.kind) + '"]'); if (r) r.checked = true; upd();
    });
    upd();
  });
})();
