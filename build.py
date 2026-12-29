# /// script
# requires-python = ">=3.11"
# ///
"""Собирает словарь в один HTML-файл: uv run build.py"""

import base64
import html
import json
import re
import sys
import tomllib
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "skills/vocabulary-skill/index.html"
LANGS = ("ru", "en")
LEVELS = {"base": {"ru": "База", "en": "Basics"}, "advanced": {"ru": "Продвинутое", "en": "Advanced"}}
KINDS = {
    "standard": {"ru": "стандарт", "en": "standard"},
    "heuristic": {"ru": "эвристика", "en": "rule of thumb"},
    "trend": {"ru": "тренд", "en": "trend"},
    "historical": {"ru": "исторический стиль", "en": "historical style"},
}


TIP_LIMIT = 150


def read(path):
    return path.read_text(encoding="utf-8")


def good_fits(knob):
    good = knob["good"]
    if "choices" in knob:
        return bool(good) and set(good) <= set(knob["choices"])
    return len(good) == 2 and knob["min"] <= good[0] <= good[1] <= knob["max"]


def problems(term):
    """Список ошибок в данных термина; пустой, если всё в порядке."""
    required = ("term", "sources", "parts", "options", "confused", "demo")
    found = [f"нет поля {key}" for key in required if not term.get(key)]
    if term.get("level") not in LEVELS:
        found.append("level: base или advanced")
    if term.get("kind") not in KINDS:
        found.append("kind: standard, heuristic, trend или historical")
    found += [f"источник не https: {url}" for url in term.get("sources", []) if not url.startswith("https://")]

    texts = [(key, term.get(key, {})) for key in ("what", "search", "prompt")]
    for key in ("parts", "options", "knobs", "confused"):
        for item in term.get(key, []):
            name = item.get("id" if key == "knobs" else "name")
            if not name:
                found.append(f"{key}: запись без названия")
            texts.append((f"{key}, {name}", item))
            if "pro" in item:
                texts.append((f"{key}, {name}, pro", item["pro"]))
    if "image" in term:
        texts.append(("image", term["image"]))
    if "tip" in term:
        texts.append(("tip", term["tip"]))
        found += [f"tip, {lang}: длиннее {TIP_LIMIT} знаков" for lang in LANGS if len(term["tip"].get(lang, "")) > TIP_LIMIT]
    steps = term.get("practice", [])
    if len(steps) == 1:
        found.append("practice: один шаг, это tip")
    texts += [(f"practice, шаг {number}", step) for number, step in enumerate(steps, 1)]
    for knob in term.get("knobs", []):
        if "good" in knob and not good_fits(knob):
            found.append(f"knobs, {knob.get('id')}: good не попадает в значения настройки")
    found += [f"{where}: нет текста {lang}" for where, item in texts for lang in LANGS if not item.get(lang)]

    demo = term.get("demo", {})
    parts = {part.get("name") for part in term.get("parts", [])}
    marked = {html.unescape(name) for name in re.findall(r'data-is="(.+?)"', demo.get("html", ""))}
    if marked != parts:
        found.append(f"data-is в demo.html не совпадают с parts: {sorted(marked ^ parts, key=str)}")
    knobs = {knob.get("id") for knob in term.get("knobs", [])}
    for lang in LANGS:
        if set(re.findall(r"{(\w+)}", term.get("prompt", {}).get(lang, ""))) != knobs:
            found.append(f"prompt, {lang}: места {{…}} не совпадают с knobs")
    if re.search(r"https?://|url\((?!#)|@import", " ".join(str(value) for value in demo.values())):
        found.append("demo обращается к внешнему адресу")
    return found


def text(value):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(value, quote=False))


def both(item, render=text):
    return "".join(f'<span class="{lang}" lang="{lang}">{render(item[lang])}</span>' for lang in LANGS)


def label(ru, en):
    return both({"ru": ru, "en": en})


def expand(markup):
    """[[Да|Yes]] в разметке превращается в текст на двух языках."""
    return re.sub(r"\[\[(.+?)\|(.+?)\]\]", lambda match: label(match[1], match[2]), markup)


def pro(item, tag="p"):
    """Совет профи: на карточке, в подсказке к части и в списке частей."""
    return f'<{tag} class="pro"><b>{label("Совет профи:", "Best practice:")}</b> {both(item)}</{tag}>' if item else ""


def render_tag(card_id, number, part):
    name = html.escape(part["name"])
    side = f' data-side="{part["side"]}"' if "side" in part else ""
    tip = f"{card_id}-tip-{number}"
    return (
        f'<span class="tag" data-part="{name}"{side}><button type="button" aria-describedby="{tip}">{name}</button>'
        f'<span class="tip" role="tooltip" id="{tip}">{both(part)}{pro(part.get("pro"), "span")}</span></span>'
    )


def render_good(knob):
    """Привычные значения: подпись и полоска под ползунком."""
    if "good" not in knob:
        return ""
    good = knob["good"]
    if "choices" in knob:
        return f'<span class="good">{label("Обычно", "Usually")} {html.escape(", ".join(good))}</span>'
    start, end = ((value - knob["min"]) / (knob["max"] - knob["min"]) for value in good)
    values = "–".join(str(value) for value in dict.fromkeys(good))
    unit = f'&nbsp;{knob["unit"]}' if "unit" in knob else ""
    return f'<span class="good" style="--from: {start:.3f}; --to: {end:.3f}">{label("Обычно", "Usually")} <span>{values}{unit}</span></span>'


def render_knob(knob):
    title = f'{both(knob)}: <b data-knob="{knob["id"]}"></b>{"&nbsp;" + knob["unit"] if "unit" in knob else ""}'
    if "choices" in knob:
        options = "".join(f"<option>{html.escape(choice)}</option>" for choice in knob["choices"])
        return f'<label>{both(knob)}<select name="{knob["id"]}">{options}</select>{render_good(knob)}</label>'
    limits = " ".join(f'{key}="{knob[key]}"' for key in ("min", "max", "step", "value") if key in knob)
    return f'<label>{title}<input type="range" name="{knob["id"]}" {limits}>{render_good(knob)}</label>'


def source_name(url):
    """https://web.dev/articles/lcp → «web.dev: lcp»"""
    parsed = urlparse(url)
    page = unquote(Path(parsed.path).name.removesuffix(".html"))
    return parsed.hostname.removeprefix("www.") + (f": {page}" if page else "") + (f"#{parsed.fragment}" if parsed.fragment else "")


def render_phrase(title, item):
    """Готовая фраза с кнопкой «Скопировать». {id} показывает значение настройки."""
    fill = lambda value: re.sub(r"{(\w+)}", r'<b data-knob="\1"></b>', text(value))
    return f"""<section class="say">
      <h3>{title}</h3>
      <p>{both(item, fill)}</p>
      <button type="button" class="copy">{label("Скопировать", "Copy")}</button><span role="status"></span>
    </section>"""


def render_card(card_id, group_id, section_id, term):
    demo = term["demo"]
    plain = demo.get("plate") == "plain"
    plate = "--plate: var(--surface); --on-plate: var(--ink)" if plain else f"--plate: var(--{section_id}); --on-plate: #fff"
    plate += f"; --accent: var(--{section_id})"
    tags = "".join(render_tag(card_id, number, part) for number, part in enumerate(term["parts"]))
    knobs = "".join(render_knob(knob) for knob in term.get("knobs", []))
    if knobs:
        title = f'<p id="{card_id}-knobs">{label("Настройте пример", "Adjust the example")}</p>'
        knobs = f'<div class="knobs" role="group" aria-labelledby="{card_id}-knobs">{title}{knobs}</div>'
    parts = "".join(
        f'<li><button type="button" data-part="{html.escape(part["name"])}">{html.escape(part["name"])}</button><div>{both(part)}{pro(part.get("pro"))}</div></li>'
        for part in term["parts"]
    )
    steps = "".join(f"<li>{both(step)}</li>" for step in term.get("practice", []))
    if steps:
        steps = f'<section class="practice"><h3>{label("Как делают профессионалы", "How professionals do it")}</h3><ol>{steps}</ol></section>'
    pairs = lambda items: "".join(f'<div><dt>{text(item["name"])}</dt><dd>{both(item)}</dd></div>' for item in items)
    phrases = render_phrase(label("Скажите агенту", "Tell your agent"), term["prompt"])
    if "image" in term:
        phrases += render_phrase(label("Скажите генератору картинок", "Tell an image generator"), term["image"])
    sources = ", ".join(
        f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(source_name(url))}</a>' for url in term["sources"]
    )
    facts = {lang: f'{LEVELS[term["level"]][lang]}, {KINDS[term["kind"]][lang]}' for lang in LANGS}
    name = html.escape(term["term"])
    return f"""
<article class="card" id="{card_id}" data-group="{group_id}" data-level="{term["level"]}" style="{plate}">
  <div class="intro">
    <div class="head"><h2>{name}</h2><p class="facts">{both(facts)}</p><a class="more" href="#{card_id}">{label("Подробнее", "Details")}<span class="hidden">: {name}</span></a></div>
    <p class="aliases">{html.escape(", ".join(term.get("aliases", [])))}</p>
    <p class="what">{both(term["what"])}</p>
  </div>
  <div class="plate"><div class="stage"><div class="demo">{expand(demo["html"])}</div>{tags}</div></div>
  {knobs}
  {pro(term.get("tip"))}
  <div class="rest">
    {steps}
    <div class="columns">
      <section><h3>{label("Части", "Parts")}</h3><ul class="list parts">{parts}</ul></section>
      <section><h3>{label("Варианты и значения", "Options and values")}</h3><dl class="list">{pairs(term["options"])}</dl></section>
    </div>
    {phrases}
    <section><h3>{label("С чем путают", "Often confused with")}</h3><dl class="list">{pairs(term["confused"])}</dl></section>
    <p class="sources">{label("Источники:", "Sources:")} {sources}</p>
  </div>
</article>"""


def index_entry(term):
    """Слова, по которым термин находит поиск."""
    return {
        "names": [term["term"], *term.get("aliases", [])],
        "phrases": term["search"]["ru"] + term["search"]["en"],
        "parts": [item["name"] for item in term["parts"] + term["options"]],
        "what": [term["what"]["ru"], term["what"]["en"]],
    }


def build(only=(), out=OUT):
    """Собирает все подразделы или только перечисленные в only. Возвращает термины по подразделам."""
    errors, nav, cards, styles, scripts, index, groups = [], "", "", "", [], {}, {}
    for section in tomllib.loads(read(SRC / "sections.toml"))["sections"]:
        links = ""
        for group in section["groups"]:
            paths = sorted((SRC / "terms" / group["id"]).glob("*.toml"))
            if not paths or (only and group["id"] not in only):
                continue
            links += f'<a href="#{group["id"]}">{both(group)}</a>'
            groups[group["id"]] = [path.stem for path in paths]
            for path in paths:
                try:
                    term = tomllib.loads(read(path))
                    found = problems(term)
                except tomllib.TOMLDecodeError as error:
                    found = [str(error)]
                if path.stem in index:
                    found.append("такой id уже занят")
                if found:
                    errors += [f"{path.relative_to(ROOT)}: {problem}" for problem in found]
                    continue
                cards += render_card(path.stem, group["id"], section["id"], term)
                styles += f'\n#{path.stem} .demo {{\n{term["demo"].get("css", "")}}}\n'
                scripts.append(f'{json.dumps(path.stem)}: (demo, kit) => {{{term["demo"].get("js", "")}}}')
                index[path.stem] = index_entry(term)
        if links:
            nav += f'<details name="sections" style="--plate: var(--{section["id"]})"><summary>{both(section)}</summary>{links}</details>'
    errors += [f"id {name} занят и термином, и подразделом" for name in index if name in groups]
    if errors:
        sys.exit("\n".join(errors))

    font = base64.b64encode((SRC / "fonts/GolosText.woff2").read_bytes()).decode()
    face = f'@font-face {{ font-family: "Golos Text"; font-weight: 400 900; src: url(data:font/woff2;base64,{font}) format("woff2"); }}\n'
    data = json.dumps(index, ensure_ascii=False).replace("</", "<\\/")
    script = f"const INDEX = {data};\nconst DEMOS = {{{',\n'.join(scripts)}}};\n" + read(SRC / "app.js")
    page = expand(read(SRC / "page.html"))
    for place, content in {
        "/*STYLE*/": face + read(SRC / "style.css") + styles,
        "<!--NAV-->": nav,
        "<!--CARDS-->": cards,
        "/*SCRIPT*/": script,
    }.items():
        page = page.replace(place, content)
    out.write_text(page, encoding="utf-8")
    print(f"{out.name}: терминов {len(index)}, {out.stat().st_size / 1024:.0f} КБ")
    return groups


if __name__ == "__main__":
    build()
