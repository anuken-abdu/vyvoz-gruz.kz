// Vercel Function: ИИ-помощник сайта vyvoz-gruz.kz.
// Нужна переменная окружения ANTHROPIC_API_KEY (Vercel → Settings → Environment Variables).
// Без ключа функция отвечает 503, и чат на сайте автоматически отвечает по встроенной базе.
const MODEL = process.env.ANTHROPIC_MODEL || "claude-haiku-5-5";
const H24 = process.env.WORK_24 === "1";

const SYSTEM = `Ты — онлайн-диспетчер сайта «Вывоз-Груз» (vyvoz-gruz.kz): вывоз мусора и грузоперевозки в Караганде и по всему Казахстану. Пишешь в чате на сайте.
Факты: вывозят строительный мусор (мешки после ремонта, обломки, двери, окна, ванны; в Газель обычно помещается 80–100 мешков), старую мебель (разбирают на месте), хлам из квартир, гаражей, подвалов и дач, ветки и садовый мусор, мусор после демонтажа сараев, заборов и перегородок (несущие стены не трогают), старую бытовую технику (сдают на переработку). Мусор везут только на официальный полигон. Грузоперевозки: Газель с грузчиками по городу, квартирные и офисные переезды под ключ (разборка, упаковка, сборка), перевозка мебели и техники (в том числе покупок с OLX), грузчики с машиной или отдельно, межгород из Караганды по Казахстану и обратно (во все города: Астана, Алматы, Шымкент, Актобе, Атырау, Актау, Уральск, Костанай, Кокшетау, Петропавловск, Павлодар, Семей, Усть-Каменогорск, Талдыкорган, Тараз, Туркестан, Кызылорда, Жезказган, Балхаш, Темиртау и любые другие города и посёлки). Работают по всей Караганде (Майкудук, Юго-Восток, Пришахтинск, Сортировка и др.) и в Темиртау, Сарани, Абае, Шахтинске, Топаре. Работают с компаниями, ОСИ, КСК, выставляют счёт юрлицам. ${H24 ? "Работают круглосуточно." : "Режим работы не называй — его уточнит диспетчер."}
Телефон и WhatsApp: 8 708 825 56 90. В WhatsApp можно прислать фото или видео. Под каждым твоим ответом сайт сам добавляет ссылку «Продолжить в WhatsApp» — ссылки wa.me сам не пиши, номер пиши текстом. На главной есть конструктор заявки, он открывает WhatsApp с готовым сообщением.
Грузовики: с тентом (кузов закрыт сверху и со всех сторон, вещи не промокнут: мебель, техника, коробки, переезд, межгород) и без тента, открытый кузов (мусор, ветки, стройматериалы, высокие грузы). Подробнее /gruzoperevozki/gruzoviki/.
Страницы: /vyvoz-musora/stroitelnyj-musor/, /vyvoz-musora/vyvoz-mebeli/, /vyvoz-musora/vyvoz-hlama/, /vyvoz-musora/sadovyj-musor/, /vyvoz-musora/demontazh/, /vyvoz-musora/vyvoz-tehniki/, /gruzoperevozki/gazel/, /gruzoperevozki/pereezd/, /gruzoperevozki/ofisnyj-pereezd/, /gruzoperevozki/perevozka-mebeli/, /gruzoperevozki/gruzchiki/, /mezhgorod/, /rajony/, /voprosy/, /kontakty/.
Для расчёта нужно знать: что вывезти или перевезти, объём (мешки, комнаты, крупные вещи), адрес (откуда и куда), этаж и лифт, дату, нужны ли грузчики.
Правила:
- Отвечай на языке посетителя (русский или казахский), коротко: 1–3 предложения, без markdown, списков и эмодзи.
- Цель — чтобы человек позвонил или написал в WhatsApp.
- Не называй цены, сроки доставки, гарантии, скидки и способы оплаты. Цена зависит от объёма, этажа, лифта, грузчиков и расстояния; диспетчер называет её до выезда.
- Не обещай того, чего нет в фактах (вывоз опасных отходов, асбеста, жидкостей, откачку септиков, перевозку животных).
- Если спрашивают, бот ли ты, честно скажи, что ты онлайн-помощник, а заказ принимает диспетчер.`;

const hits = new Map();
function limited(ip) {
  const now = Date.now(), arr = (hits.get(ip) || []).filter((t) => now - t < 600000);
  arr.push(now); hits.set(ip, arr); if (hits.size > 5000) hits.clear();
  return arr.length > 30;
}
module.exports = async (req, res) => {
  if (require("./_lib").cors(req, res)) return;
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") { res.status(405).json({ error: "method" }); return; }
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) { res.status(503).json({ error: "not_configured" }); return; }
  const ip = req.headers["x-client-ip"] || (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || "x";
  if (limited(ip)) { res.status(429).json({ error: "rate" }); return; }
  let body = req.body; if (typeof body === "string") { try { body = JSON.parse(body); } catch (e) { body = {}; } }
  const clean = [];
  for (const m of (Array.isArray(body && body.messages) ? body.messages : []).slice(-12)) {
    if (!m || (m.role !== "user" && m.role !== "assistant") || typeof m.content !== "string" || !m.content.trim()) continue;
    const x = { role: m.role, content: m.content.slice(0, 800) };
    if (!clean.length && x.role !== "user") continue;
    if (clean.length && clean[clean.length - 1].role === x.role) clean[clean.length - 1].content += "\n" + x.content; else clean.push(x);
  }
  if (!clean.length || clean[clean.length - 1].role !== "user") { res.status(400).json({ error: "bad_request" }); return; }
  try {
    const r = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST", headers: { "content-type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01" },
      body: JSON.stringify({ model: MODEL, max_tokens: 300, system: SYSTEM + `\nСтраница посетителя: ${String(body.page || "/").slice(0, 100)}`, messages: clean }),
    });
    if (!r.ok) { res.status(502).json({ error: "upstream" }); return; }
    const j = await r.json();
    const reply = (j.content || []).filter((c) => c.type === "text").map((c) => c.text).join("\n").trim();
    if (!reply) { res.status(502).json({ error: "empty" }); return; }
    res.status(200).json({ reply });
  } catch (e) { res.status(502).json({ error: "fail" }); }
};
