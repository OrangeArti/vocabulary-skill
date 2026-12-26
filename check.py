# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright", "axe-playwright-python"]
# ///
"""Пересобирает словарь и проверяет его в установленном Chrome: uv run check.py"""

import sys

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import sync_playwright

import build

WIDTHS = (320, 768, 1440)
failures = []


def check(ok, message):
    if not ok:
        failures.append(message)


def check_layout(page, where):
    extra = page.evaluate("document.documentElement.scrollWidth - innerWidth")
    check(extra <= 0, f"{where}: страница шире экрана на {extra} px")


def check_tags(page, where):
    """Каждая метка по наведению показывает подсказку, которая помещается на экране."""
    for tag in page.locator(".tag").all():
        name = tag.get_attribute("data-part")
        tag.locator("button").hover()
        tip = tag.locator(".tip")
        check(tip.is_visible(), f"{where}: у метки {name} нет подсказки")
        if tip.is_visible():
            box = tip.bounding_box()
            fits = box["x"] >= 0 and box["x"] + box["width"] <= page.viewport_size["width"]
            check(fits, f"{where}: подсказка {name} не помещается")
        page.keyboard.press("Escape")
        check(not tip.is_visible(), f"{where}: Escape не закрыл подсказку {name}")
        page.mouse.move(0, 0)


def check_slider(page, where):
    slider = page.locator("#slider-input")
    for value in ("0", "100"):
        slider.fill(value)
        check_layout(page, f"{where}, слайдер на {value}")
    step = page.locator("#slider [name=step]")
    step.fill("20")
    phrase = page.locator("#slider .say p span:visible")
    check(" 20" in phrase.inner_text(), f"{where}: фраза не изменилась вместе с настройкой")
    check(slider.get_attribute("step") == "20", f"{where}: пример не изменился вместе с настройкой")
    step.fill("999")
    step.blur()
    check(step.input_value() == "50", f"{where}: значение за пределами не исправлено")
    page.locator("#slider .copy").click()
    page.locator("#slider .say [role=status]:not(:empty)").wait_for()
    check(page.evaluate("navigator.clipboard.readText()") == phrase.inner_text(), f"{where}: скопирована не та фраза")


def main():
    check(build.problems({"what": {"ru": "есть"}}), "build.py пропускает термин без перевода")
    build.build()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        for width in WIDTHS:
            context = browser.new_context(viewport={"width": width, "height": 900})
            context.grant_permissions(["clipboard-read", "clipboard-write"])
            page = context.new_page()
            page.on("console", lambda message: check(message.type != "error", f"консоль: {message.text}"))
            page.on("pageerror", lambda error: failures.append(f"ошибка на странице: {error}"))
            page.on("request", lambda request: check(request.url.startswith(("file:", "data:")), f"запрос в сеть: {request.url}"))
            page.goto(build.OUT.as_uri())
            for lang in build.LANGS:
                where = f"{width} px, {lang}"
                page.locator(f"[data-lang={lang}]").click()
                check_layout(page, where)
                for violation in Axe().run(page).response["violations"]:
                    targets = [node["target"] for node in violation["nodes"]]
                    failures.append(f"{where}: axe, {violation['id']}: {targets}")
                check_tags(page, where)
                check_slider(page, where)
                page.reload()
                check(page.evaluate("document.documentElement.lang") == lang, f"{where}: язык не запомнился")
            context.close()
        browser.close()
    if failures:
        sys.exit("\n".join(failures))
    print(f"Всё в порядке: {len(WIDTHS)} ширины, {len(build.LANGS)} языка")


main()
