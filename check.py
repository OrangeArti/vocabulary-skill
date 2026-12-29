# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright", "axe-playwright-python"]
# ///
"""Пересобирает словарь и проверяет его в установленном Chrome.

uv run check.py                          весь словарь
uv run check.py layers states            только эти подразделы, готовый файл не меняется
uv run check.py layers --shots папка     ещё и снимки каждого подраздела
"""

import argparse
import sys
import tempfile
import tomllib
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

import build

WIDTHS = (320, 768, 1440)
failures = []

# Метки, которых не видно, которые налезли друг на друга или вышли за экран, и примеры шире своего поля
LOOK = """() => {
  const found = [];
  for (const card of document.querySelectorAll(".cards .card")) {
    const demo = card.querySelector(".demo");
    if (demo.scrollWidth > demo.clientWidth + 1) found.push(`${card.id}: пример шире поля на ${demo.scrollWidth - demo.clientWidth} px`);
    const tags = [...card.querySelectorAll(".tag")].map((tag) => [tag.dataset.part, tag.querySelector("button").getBoundingClientRect()]);
    tags.forEach(([name, a], index) => {
      if (!a.width) return found.push(`${card.id}: часть ${name} не видна, метки нет`);
      if (a.left < 0 || a.right > innerWidth) found.push(`${card.id}: метка ${name} за краем экрана`);
      for (const [other, b] of tags.slice(index + 1)) {
        if (b.width && a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) found.push(`${card.id}: метки ${name} и ${other} пересеклись`);
      }
    });
  }
  const extra = document.documentElement.scrollWidth - innerWidth;
  if (extra > 0) found.push(`страница шире экрана на ${extra} px`);
  return found;
}"""

# Крайние значения настроек и нажатие на все кнопки примера: ошибки ловит консоль, поломку вёрстки — LOOK
POKE = """async (edge) => {
  for (const knob of document.querySelectorAll(".cards .knobs input")) {
    knob.value = knob[edge];
    knob.dispatchEvent(new Event("input", { bubbles: true }));
  }
  for (const button of document.querySelectorAll(".cards .demo button")) button.click();
  await new Promise((resolve) => setTimeout(resolve, 1500));
}"""


def check(ok, message):
    if not ok:
        failures.append(message)


def look(page, where):
    page.wait_for_timeout(120)
    failures.extend(f"{where}: {problem}" for problem in page.evaluate(LOOK))


def run_axe(page, where):
    for violation in Axe().run(page).response["violations"]:
        targets = [node["target"][0] for node in violation["nodes"][:4]]
        failures.append(f"{where}: axe, {violation['id']}: {targets}")


def go(page, name):
    page.evaluate("name => { location.hash = name }", name)
    page.wait_for_function("name => location.hash === '#' + name && document.querySelector('.cards:not([data-waking])')?.children.length", arg=name)


def check_tips(page, where):
    for tag in page.locator(".tag:not(.off)").all():
        name = tag.get_attribute("data-part")
        tag.locator("button").hover()
        tip = tag.locator(".tip")
        if tip.is_visible():
            box = tip.bounding_box()
            check(box["x"] >= 0 and box["x"] + box["width"] <= page.viewport_size["width"], f"{where}: подсказка {name} не помещается")
        else:
            failures.append(f"{where}: у метки {name} нет подсказки")
        page.keyboard.press("Escape")
        check(not tip.is_visible(), f"{where}: Escape не закрыл подсказку {name}")


def check_page(page, card):
    """То, что одинаково для всех карточек: копирование, адреса, язык."""
    go(page, card)
    for say in page.locator(".say").all():
        say.locator(".copy").click()
        say.locator("[role=status] span:visible").wait_for()
        phrase = say.locator("p > span:visible").inner_text()
        check(page.evaluate("navigator.clipboard.readText()") == phrase, "скопирована не та фраза")
    page.locator("h1 a").click()
    page.locator(".cards:not(.single)").wait_for()
    check(page.evaluate("document.activeElement.className") == "more", "после «Назад» фокус не вернулся к карточке")
    page.go_back()
    check(page.locator(".cards.single").count() == 1, "кнопка браузера «Назад» не вернула карточку")
    page.locator("[data-lang=en]").click()
    page.reload()
    check(page.evaluate("document.documentElement.lang") == "en", "язык не запомнился")
    page.locator("[data-lang=ru]").click()


def check_search(page):
    path = build.ROOT / "tests/queries.toml"
    missed = 0
    queries = [(query, card) for card, group in tomllib.loads(build.read(path)).items() for query in group]
    for query, card in queries:
        page.locator(".search input").fill(query)
        top = page.eval_on_selector_all(".cards .card", "cards => cards.slice(0, 3).map((card) => card.id)")
        if card not in top:
            missed += 1
            failures.append(f"поиск: «{query}» ждали {card}, нашлось {top}")
    page.locator(".search input").fill("")
    print(f"Поиск: {len(queries) - missed} из {len(queries)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("groups", nargs="*")
    parser.add_argument("--shots")
    args = parser.parse_args()

    check(build.problems({"what": {"ru": "есть"}}), "build.py пропускает термин без перевода")
    out = Path(tempfile.mkdtemp()) / "index.html" if args.groups else build.OUT
    groups = build.build(args.groups, out)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        for width in WIDTHS:
            context = browser.new_context(viewport={"width": width, "height": 900})
            context.grant_permissions(["clipboard-read", "clipboard-write"])
            page = context.new_page()
            page.on("console", lambda message: check(message.type != "error", f"консоль: {message.text}"))
            page.on("pageerror", lambda error: failures.append(f"ошибка на странице: {error}"))
            page.on("request", lambda request: check(request.url.startswith(("file:", "data:")), f"запрос в сеть: {request.url}"))
            page.goto(out.as_uri())
            page.locator("[data-lang=ru]").click()
            for name, cards in groups.items():
                go(page, name)
                look(page, f"{name}, {width} px, ru")
                if width != 768:
                    run_axe(page, f"{name}, {width} px")
                if args.shots and width != 768:
                    page.evaluate("document.activeElement.blur()")
                    page.screenshot(path=f"{args.shots}/{name}-{width}.png", full_page=True)
                if width == 1440:
                    check_tips(page, name)
                page.locator("[data-lang=en]").click()
                look(page, f"{name}, {width} px, en")
                for edge in ("min", "max") if width == 320 else ():
                    page.evaluate(POKE, edge)
                    look(page, f"{name}, {width} px, настройки на {edge}")
                page.locator("[data-lang=ru]").click()
                if width != 768:
                    for card in cards:
                        go(page, card)
                        look(page, f"{card} открыта, {width} px")
                        if width == 1440:
                            run_axe(page, f"{card} открыта")
            if width == 1440:
                check_page(page, next(iter(groups.values()))[0])
                if not args.groups:
                    check_search(page)
            context.close()
        browser.close()
    if failures:
        sys.exit("\n".join(dict.fromkeys(failures)))
    print("Всё в порядке")


if __name__ == "__main__":
    main()
