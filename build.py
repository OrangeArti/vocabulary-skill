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
from urllib.parse import urlparse

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "skills/vocabulary-skill/index.html"
LANGS = ("ru", "en")
LEVELS = {"base": {"ru": "База", "en": "Basics"}, "advanced": {"ru": "Продвинутое", "en": "Advanced"}}
KINDS = {
    "standard": {"ru": "стандарт", "en": "standard"},
    "heuristic": {"ru": "эвристика", "en": "rule of thumb"},
    "trend": {"ru": "тренд", "en": "trend"},
}


def read(path):
    return path.read_text(encoding="utf-8")


def problems(term):
    """Список ошибок в данных термина; пустой, если всё в порядке."""
    found = [f"нет поля {key}" for key in ("term", "sources", "parts", "options", "confused", "demo") if not term.get(key)]
    if term.get("level") not in LEVELS:
        found.append("level: base или advanced")
    if term.get("kind") not in KINDS:
        found.append("kind: standard, heuristic или trend")
    found += [f"источник не https: {url}" for url in term.get("sources", []) if not url.startswith("https://")]

    texts = [(key, term.get(key, {})) for key in ("what", "search", "prompt")]
    for key in ("parts", "options", "knobs", "confused"):
        for item in term.get(key, []):
            name = item.get("id" if key == "knobs" else "name")
            if not name:
                found.append(f"{key}: запись без названия")
            texts.append((f"{key}, {name}", item))
    found += [f"{where}: нет текста {lang}" for where, item in texts for lang in LANGS if not item.get(lang)]

    demo = term.get("demo", {})
    parts = {part.get("name") for part in term.get("parts", [])}
    if set(re.findall(r"{{(.+?)}}", demo.get("html", ""))) != parts:
        found.append("метки {{…}} в demo.html не совпадают с parts")
    knobs = {knob.get("id") for knob in term.get("knobs", [])}
    for lang in LANGS:
        if set(re.findall(r"{(\w+)}", term.get("prompt", {}).get(lang, ""))) != knobs:
            found.append(f"prompt, {lang}: места {{…}} не совпадают с knobs")
    if re.search(r"https?://|url\(|@import", " ".join(demo.values())):
        found.append("demo обращается к внешнему адресу")
    return found


def text(value):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(value, quote=False))


def both(item, render=text):
    return "".join(f'<span class="{lang}" lang="{lang}">{render(item[lang])}</span>' for lang in LANGS)


def label(ru, en):
    return both({"ru": ru, "en": en})


def render_tag(card_id, number, part):
    tip = f"{card_id}-tip-{number}"
    side = " above" if part.get("tip") == "above" else ""
    return (
        f'<span class="tag{side}" data-part="{html.escape(part["name"])}">'
        f'<button type="button" aria-describedby="{tip}">{html.escape(part["name"])}</button>'
        f'<span class="tip" role="tooltip" id="{tip}">{both(part)}</span></span>'
    )


def render_knob(knob):
    unit = f', {knob["unit"]}' if "unit" in knob else ""
    return (
        f'<label><span>{both(knob)}{unit}</span><input type="number" name="{knob["id"]}" '
        f'value="{knob["value"]}" min="{knob["min"]}" max="{knob["max"]}"></label>'
    )


def render_card(card_id, term):
    demo = term["demo"]["html"]
    for number, part in enumerate(term["parts"]):
        demo = demo.replace("{{" + part["name"] + "}}", render_tag(card_id, number, part))
    knobs = "".join(render_knob(knob) for knob in term.get("knobs", []))
    if knobs:
        title = f'<p id="{card_id}-knobs">{label("Настройте пример", "Adjust the example")}</p>'
        knobs = f'<div class="knobs" role="group" aria-labelledby="{card_id}-knobs">{title}{knobs}</div>'
    parts = "".join(
        f'<li><button type="button" data-part="{html.escape(part["name"])}">{html.escape(part["name"])}</button><div>{both(part)}</div></li>'
        for part in term["parts"]
    )
    pairs = lambda items: "".join(f'<div><dt>{html.escape(item["name"])}</dt><dd>{both(item)}</dd></div>' for item in items)
    phrase = lambda value: re.sub(r"{(\w+)}", r'<b data-knob="\1"></b>', text(value))
    sources = ", ".join(
        f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{urlparse(url).hostname}</a>' for url in term["sources"]
    )
    facts = {lang: f'{LEVELS[term["level"]][lang]}, {KINDS[term["kind"]][lang]}' for lang in LANGS}
    return f"""
<article class="card" id="{card_id}">
  <div class="head"><h2>{html.escape(term["term"])}</h2><p class="facts">{both(facts)}</p></div>
  <p class="aliases">{html.escape(", ".join(term.get("aliases", [])))}</p>
  <p class="what">{both(term["what"])}</p>
  <div class="plate"><div class="stage">{demo}</div></div>
  {knobs}
  <div class="columns">
    <section><h3>{label("Части", "Parts")}</h3><ul class="list parts">{parts}</ul></section>
    <section><h3>{label("Варианты и значения", "Options and values")}</h3><dl class="list">{pairs(term["options"])}</dl></section>
  </div>
  <section class="say">
    <h3>{label("Скажите агенту", "Tell your agent")}</h3>
    <p>{both(term["prompt"], phrase)}</p>
    <button type="button" class="copy">{label("Скопировать", "Copy")}</button><span role="status"></span>
  </section>
  <section><h3>{label("С чем путают", "Often confused with")}</h3><dl class="list">{pairs(term["confused"])}</dl></section>
  <p class="sources">{label("Источники:", "Sources:")} {sources}</p>
</article>"""


def build():
    errors, nav, cards, styles, scripts = [], "", "", "", []
    for section in tomllib.loads(read(SRC / "sections.toml"))["sections"]:
        links = ""
        for group in section["groups"]:
            paths = sorted((SRC / "terms" / group["id"]).glob("*.toml"))
            if not paths:
                continue
            links += f'<a href="#{group["id"]}" aria-current="true">{both(group)}</a>'
            cards += f'<h1 class="group" id="{group["id"]}">{both(group)}</h1>'
            for path in paths:
                term = tomllib.loads(read(path))
                if found := problems(term):
                    errors += [f"{path.relative_to(ROOT)}: {problem}" for problem in found]
                    continue
                cards += f'<div style="--plate: var(--{section["id"]})">{render_card(path.stem, term)}</div>'
                styles += f'\n#{path.stem} .stage {{\n{term["demo"].get("css", "")}}}\n'
                scripts.append(f'{json.dumps(path.stem)}: (stage) => {{{term["demo"].get("js", "")}}}')
        if links:
            nav += f'<div style="--plate: var(--{section["id"]})"><h2>{both(section)}</h2>{links}</div>'
    if errors:
        sys.exit("\n".join(errors))

    font = base64.b64encode((SRC / "fonts/GolosText.woff2").read_bytes()).decode()
    face = f'@font-face {{ font-family: "Golos Text"; font-weight: 400 900; src: url(data:font/woff2;base64,{font}) format("woff2"); }}\n'
    page = read(SRC / "page.html")
    page = page.replace("/*STYLE*/", face + read(SRC / "style.css") + styles)
    page = page.replace("<!--NAV-->", nav).replace("<!--CARDS-->", cards)
    page = page.replace("/*SCRIPT*/", "const DEMOS = {" + ",\n".join(scripts) + "};\n" + read(SRC / "app.js"))
    OUT.write_text(page, encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)}: терминов {len(scripts)}, {OUT.stat().st_size / 1024:.0f} КБ")


if __name__ == "__main__":
    build()
