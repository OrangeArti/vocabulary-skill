const $ = (selector, from = document) => from.querySelector(selector);
const $$ = (selector, from = document) => [...from.querySelectorAll(selector)];
const root = document.documentElement;
const calm = matchMedia("(prefers-reduced-motion: reduce)");

// Текст сразу на двух языках: лишний скрывает CSS
function say(element, ru, en = ru) {
  element.replaceChildren(...[["ru", ru], ["en", en]].map(([lang, text]) => {
    const span = document.createElement("span");
    span.className = span.lang = lang;
    span.textContent = text;
    return span;
  }));
}

/* Язык */

const search = $(".search input");
function showLang() {
  for (const button of $$("[data-lang]")) button.setAttribute("aria-pressed", button.dataset.lang === root.lang);
  search.placeholder = search.dataset[root.lang];
  $$(".cards .card").forEach((card) => placeTags(card));
}
for (const button of $$("[data-lang]")) {
  button.addEventListener("click", () => {
    root.lang = button.dataset.lang;
    try { localStorage.setItem("vocabulary-lang", root.lang); } catch {}
    showLang();
  });
}

/* Поиск */

const words = (text) => text.toLowerCase().replaceAll("ё", "е").match(/[\p{L}\p{N}]{2,}/gu) ?? [];

// Слова равны, если совпадает начало: «двигает» и «двигать», «точка» и «точку»
function same(typed, word) {
  if (word.startsWith(typed)) return typed.length > 2 || word === typed;
  const short = Math.min(typed.length, word.length);
  if (short < 4) return typed.startsWith(word) && typed.length - word.length < 3;
  let match = 0;
  while (match < short && typed[match] === word[match]) match++;
  return match >= (short === 4 ? 3 : Math.max(4, Math.floor(short * 0.7)));
}

const WEIGHTS = { names: 3, phrases: 2, parts: 1.5, what: 1 };
const library = Object.entries(INDEX).map(([id, fields]) => ({
  id,
  names: fields.names.map((name) => words(name).join(" ")),
  words: Object.entries(WEIGHTS).flatMap(([field, weight]) => fields[field].flatMap(words).map((word) => [word, weight])),
}));

function find(query) {
  const typed = words(query);
  const phrase = typed.join(" ");
  const scores = new Map(library.map(({ id, names }) => [id, names.includes(phrase) ? 100 : names.some((name) => name.startsWith(phrase)) ? 10 : 0]));
  for (const token of typed) {
    const hits = library.map(({ id, words }) => [id, Math.max(0, ...words.filter(([word]) => same(token, word)).map(([word, weight]) => (word === token ? weight * 1.2 : weight)))]);
    const matched = hits.filter(([, weight]) => weight);
    // Чем реже слово встречается в словаре, тем больше оно значит
    for (const [id, weight] of matched) scores.set(id, scores.get(id) + weight * Math.log(1 + library.length / matched.length));
  }
  const ranked = [...scores].filter(([, score]) => typed.length && score).sort((a, b) => b[1] - a[1]);
  return ranked.filter(([, score]) => score >= ranked[0][1] * 0.5).slice(0, 12).map(([id]) => id);
}

/* Страница: список подраздела, результаты поиска или одна карточка. Адрес — #id */

const cards = new Map($$(".card", $("#all-cards").content).map((card) => [card.id, card]));
const links = new Map($$("nav a").map((link) => [link.hash.slice(1), link]));
const heading = $("h1");
const nothing = $(".nothing");
let level = "all";
let shownId = "";

let setUpTurn = 0;
function render() {
  const id = location.hash.slice(1);
  const opened = cards.get(id);
  const group = opened?.dataset.group ?? (links.has(id) ? id : links.keys().next().value);
  const query = search.value.trim();

  let list = [opened];
  if (!opened) {
    list = query ? find(query).map((found) => cards.get(found)) : [...cards.values()].filter((card) => card.dataset.group === group);
    list = list.filter((card) => level === "all" || card.dataset.level === level);
  }

  for (const [name, link] of links) link.toggleAttribute("aria-current", name === group && (opened || !query));
  links.get(group).closest("details").open = true;
  if (opened) {
    const back = document.createElement("a");
    back.href = "#" + group;
    if (query) say(back, "Назад к результатам", "Back to results");
    else say(back, ...["ru", "en"].map((lang) => ({ ru: "Назад: ", en: "Back: " })[lang] + $("." + lang, links.get(group)).textContent));
    heading.replaceChildren(back);
  } else if (query) say(heading, "Нашлось: " + list.length, "Found: " + list.length);
  else heading.replaceChildren(...links.get(group).cloneNode(true).childNodes);

  $(".levels").hidden = Boolean(opened);
  nothing.hidden = list.length > 0;
  if (query) say(nothing, "Опишите иначе: как это выглядит или что делает. Или выберите раздел в меню.", "Try other words: what it looks like or what it does. Or pick a section in the menu.");
  else say(nothing, "Здесь нет карточек этого уровня. Выберите другой уровень.", "No cards of this level here. Pick another level.");

  const grid = $(".cards");
  grid.classList.toggle("single", Boolean(opened));
  grid.replaceChildren(...list);
  // Первые карточки оживают сразу, остальные по одной: тяжёлый пример не держит всю страницу
  list.slice(0, 6).forEach(setUpCard);
  const later = list.slice(6);
  const turn = ++setUpTurn;
  const next = () => {
    if (turn !== setUpTurn) return;
    grid.toggleAttribute("data-waking", later.length > 0);
    if (!later.length) return;
    setUpCard(later.shift());
    setTimeout(next);
  };
  grid.toggleAttribute("data-waking", later.length > 0);
  setTimeout(next);
}

addEventListener("hashchange", () => {
  const before = cards.get(shownId);
  shownId = location.hash.slice(1);
  if ($("nav").matches(":popover-open")) $("nav").hidePopover();
  render();
  // Из карточки возвращаемся туда, откуда её открыли
  if (before?.isConnected && !cards.has(shownId)) $(".intro .more", before).focus();
  else {
    scrollTo(0, 0);
    heading.focus({ preventScroll: true });
  }
});
search.addEventListener("input", () => {
  if (cards.has(location.hash.slice(1))) {
    history.pushState(null, "", "#" + cards.get(location.hash.slice(1)).dataset.group);
    shownId = "";
  }
  render();
});
for (const button of $$("[data-level]", $(".levels"))) {
  button.setAttribute("aria-pressed", button.dataset.level === level);
  button.addEventListener("click", () => {
    level = button.dataset.level;
    for (const other of $$("[data-level]", $(".levels"))) other.setAttribute("aria-pressed", other === button);
    render();
  });
}

/* Метки частей: расставляются вокруг примера сами. Метки не пересекаются, выноски обходят текст и кнопки */

const ROW = 44;

// Всё, поверх чего не хочется вести выноску
function obstacles(demo, box) {
  const range = document.createRange();
  return $$("*", demo).flatMap((element) => {
    if (!element.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return [];
    const isText = [...element.childNodes].some((node) => node.nodeType === Node.TEXT_NODE && node.data.trim());
    if (!isText && !element.matches("button, input, select, textarea, svg")) return [];
    if (isText) range.selectNodeContents(element);
    const rect = (isText ? range : element).getBoundingClientRect();
    return rect.width ? [{ left: rect.left - box.left, right: rect.right - box.left, top: rect.top - box.top, bottom: rect.bottom - box.top }] : [];
  });
}

function placeTags(card) {
  const stage = $(".stage", card);
  const demo = $(".demo", card);
  const box = demo.getBoundingClientRect();
  if (!box.width) return;
  if (stage.placedFor !== box.width) Object.assign(stage, { placedFor: box.width, above: 0, below: 0, sides: {} });

  const jobs = [];
  for (const tag of $$(".tag", stage)) {
    const rect = $$("[data-is]", demo)
      .filter((part) => part.dataset.is === tag.dataset.part)
      .map((part) => part.getBoundingClientRect())
      .find((rect) => rect.width && rect.height);
    tag.classList.toggle("off", !rect);
    if (!rect) continue;
    const left = Math.max(0, rect.left - box.left);
    const right = Math.min(box.width, rect.right - box.left);
    jobs.push({ tag, left, right, top: rect.top - box.top, bottom: rect.bottom - box.top, width: $("button", tag).offsetWidth });
  }
  const blocks = obstacles(demo, box);
  for (const job of jobs) {
    // Сторону меняем только в крайнем случае, чтобы метка не прыгала, пока пример двигают
    const { part, side: only } = job.tag.dataset;
    const wanted = stage.sides[part];
    job.spots = [];
    for (const side of only ? [only] : ["above", "below"]) {
      const path = side === "above" ? job.top : box.height - job.bottom;
      for (const along of [0.5, 0.25, 0.75, 0.1, 0.9]) {
        const at = job.left + (job.right - job.left) * along;
        const crossed = blocks.filter((block) => at > block.left - 3 && at < block.right + 3 && (side === "above" ? block.top < job.top - 1 : block.bottom > job.bottom + 1)).length;
        for (const shift of [0.5, 0.2, 0.8, 0.08, 0.92]) {
          const start = Math.max(0, Math.min(box.width - job.width, at - job.width * shift));
          for (let row = 0; row < 5; row++) {
            const cost = crossed * 4 + row * 2 + path / 40 + Math.abs(along - 0.5) + Math.abs(shift - 0.5) + (wanted && side !== wanted ? 8 : 0);
            job.spots.push({ side, row, at, start, end: start + job.width, cost });
          }
        }
      }
    }
    job.spots.sort((a, b) => a.cost - b.cost);
  }

  const fits = (spot, taken) => taken.every((other) => {
    if (spot.side !== other.side) return true;
    if (Math.abs(spot.at - other.at) < 10) return false;
    if (spot.row === other.row) return spot.end + 6 <= other.start || other.end + 6 <= spot.start;
    const [inner, outer] = spot.row < other.row ? [spot, other] : [other, spot];
    return outer.at + 4 <= inner.start || inner.end + 4 <= outer.at;
  });
  // Места рядом нет: ставим метку за всеми остальными
  const lastRow = (spot, taken) => ({ ...spot, row: 1 + Math.max(-1, ...taken.filter(({ side }) => side === spot.side).map(({ row }) => row)), cost: 100 });
  // Кто встал первым, тот выбрал лучшее место, поэтому пробуем разные очереди и берём самую удачную
  let best = { cost: Infinity, spots: [] };
  const arrange = (queue, taken, cost) => {
    if (cost >= best.cost) return;
    if (!queue.length) best = { cost, spots: taken };
    queue.forEach((job, index) => {
      const spot = job.spots.find((spot) => fits(spot, taken)) ?? lastRow(job.spots[0], taken);
      arrange(queue.toSpliced(index, 1), [...taken, { ...spot, job }], cost + spot.cost);
    });
  };
  arrange(jobs, [], 0);
  for (const { job, ...spot } of best.spots) {
    job.spot = spot;
    stage.sides[job.tag.dataset.part] = spot.side;
  }

  // Строк не становится меньше, чтобы пример не прыгал, пока его двигают
  for (const side of ["above", "below"]) stage[side] = Math.max(stage[side], ...jobs.filter(({ spot }) => spot.side === side).map(({ spot }) => spot.row + 1));
  const top = stage.above * ROW;
  stage.style.paddingTop = top + "px";
  stage.style.paddingBottom = stage.below * ROW + "px";
  for (const { tag, spot, ...job } of jobs) {
    const isAbove = spot.side === "above";
    const y = isAbove ? top - (spot.row + 1) * ROW : top + box.height + 12 + spot.row * ROW;
    // Точка на конце выноски встаёт у края части и не закрывает текст
    const lead = (isAbove ? top + job.top - y - 32 : y - top - job.bottom) - 4;
    tag.classList.toggle("above", isAbove);
    const styles = { "--x": spot.start, "--y": y, "--at": spot.at - spot.start, "--lead": Math.max(0, lead), "--middle": spot.start + job.width / 2 };
    for (const [name, value] of Object.entries(styles)) tag.style.setProperty(name, value + "px");
  }
}

/* Карточка */

let release = () => {};
document.addEventListener("keydown", (event) => event.key === "Escape" && release());
document.addEventListener("pointerdown", (event) => event.target.closest("[data-part], [data-is]") || release());

// Помощники для примеров, описаны в src/README.md
function makeKit(demo) {
  const wait = (time) => new Promise((resolve) => setTimeout(resolve, time));
  async function send(from, to, ru, en = ru, look = "") {
    const packet = document.createElement("span");
    packet.className = "packet " + look;
    packet.ariaHidden = "true";
    say(packet, ru, en);
    demo.append(packet);
    const box = demo.getBoundingClientRect();
    const [start, end] = [from, to].map((element) => {
      const rect = element.getBoundingClientRect();
      return { translate: `${rect.left + rect.width / 2 - box.left}px ${rect.top + rect.height / 2 - box.top}px` };
    });
    const duration = calm.matches ? 0 : 700;
    packet.animate([start, end], { duration, easing: "ease-in-out", fill: "forwards" });
    await wait(duration + 150);
    packet.remove();
  }
  function run(button, action) {
    let busy = false;
    button.addEventListener("click", async () => {
      if (busy) return;
      busy = true;
      try { await action(); } finally { busy = false; }
    });
  }
  return { say, wait, send, run, calm };
}

const ready = new WeakSet();
function setUpCard(card) {
  if (ready.has(card)) {
    // Карточку вынули и вернули на страницу: прокрутка внутри примера сбросилась молча
    for (const element of $$(".demo *", card)) element.dispatchEvent(new Event("scroll"));
    return;
  }
  ready.add(card);
  const stage = $(".stage", card);
  const demo = $(".demo", card);
  const tags = $$(".tag", card);
  const names = $$(".parts button", card);

  const point = (part, withTip) => {
    stage.dataset.hot = part ?? "";
    for (const element of [...names, ...tags]) element.classList.toggle("hot", element.dataset.part === part);
    for (const element of $$("[data-is]", demo)) element.classList.toggle("hot", element.dataset.is === part);
    for (const tag of tags) tag.classList.toggle("open", Boolean(withTip) && tag.dataset.part === part);
    release = part ? () => point() : () => {};
  };
  const listen = (element, withTip) => {
    const show = () => point(element.dataset.part, withTip);
    element.addEventListener("pointerenter", (event) => event.pointerType === "mouse" && show());
    element.addEventListener("pointerleave", (event) => event.pointerType === "mouse" && point());
    element.addEventListener("focusin", show);
    element.addEventListener("focusout", () => point());
    element.addEventListener("click", show);
  };
  for (const tag of tags) listen(tag, true);
  for (const name of names) listen(name, false);
  // Показали на часть примера — подсветилось её название
  demo.addEventListener("pointerover", (event) => event.pointerType === "mouse" && point(event.target.closest("[data-is]")?.dataset.is));
  demo.addEventListener("pointerleave", () => point());

  const knobs = $$(".knobs input, .knobs select", card);
  const update = DEMOS[card.id](demo, makeKit(demo));
  const apply = () => {
    const values = Object.fromEntries(knobs.map((knob) => [knob.name, knob.type === "range" ? Number(knob.value) : knob.value]));
    for (const slot of $$("[data-knob]", card)) slot.textContent = values[slot.dataset.knob];
    update?.(values);
  };
  for (const knob of knobs) {
    knob.addEventListener("input", () => {
      // Выбор из списка может перестроить пример целиком: метки расставляем заново
      if (knob.type !== "range") stage.placedFor = 0;
      apply();
    });
  }
  apply();

  let waiting = false;
  const place = () => {
    if (waiting) return;
    waiting = true;
    requestAnimationFrame(() => {
      waiting = false;
      placeTags(card);
    });
  };
  new ResizeObserver(place).observe(demo);
  new MutationObserver(place).observe(demo, { subtree: true, childList: true, characterData: true, attributes: true });
  for (const event of ["transitionend", "toggle", "scroll"]) demo.addEventListener(event, place, true);

  for (const block of card.querySelectorAll(".say")) {
    const status = $("[role=status]", block);
    $(".copy", block).addEventListener("click", async () => {
      const phrase = $("p ." + root.lang, block);
      try {
        await navigator.clipboard.writeText(phrase.textContent);
        say(status, "Скопировано", "Copied");
      } catch {
        getSelection().selectAllChildren(phrase);
        say(status, "Фраза выделена, скопируйте её: ⌘C или Ctrl+C", "The phrase is selected, copy it with ⌘C or Ctrl+C");
      }
      setTimeout(() => status.replaceChildren(), 4000);
    });
  }
}

showLang();
shownId = location.hash.slice(1);
render();
