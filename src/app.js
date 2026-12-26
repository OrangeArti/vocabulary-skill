const root = document.documentElement;
const COPIED = {
  ru: { done: "Скопировано", manual: "Фраза выделена, скопируйте её: ⌘C или Ctrl+C" },
  en: { done: "Copied", manual: "The phrase is selected, copy it with ⌘C or Ctrl+C" },
};

const langButtons = document.querySelectorAll("[data-lang]");
function showLang() {
  for (const button of langButtons) button.setAttribute("aria-pressed", button.dataset.lang === root.lang);
}
for (const button of langButtons) {
  button.addEventListener("click", () => {
    root.lang = button.dataset.lang;
    try { localStorage.setItem("vocabulary-lang", root.lang); } catch {}
    showLang();
  });
}
showLang();

for (const card of document.querySelectorAll(".card")) setUpCard(card);

function setUpCard(card) {
  const stage = card.querySelector(".stage");

  // Метки на примере и названия в списке частей подсвечивают одну и ту же часть
  const tags = card.querySelectorAll(".tag");
  const names = card.querySelectorAll(".parts button");
  const point = (part, withTip) => {
    stage.dataset.hot = part ?? "";
    for (const name of names) name.classList.toggle("hot", name.dataset.part === part);
    for (const tag of tags) {
      tag.classList.toggle("hot", tag.dataset.part === part);
      tag.classList.toggle("open", Boolean(withTip) && tag.dataset.part === part);
    }
  };
  const listen = (element, withTip) => {
    const show = () => point(element.dataset.part, withTip);
    const isMouse = (event) => event.pointerType === "mouse";
    element.addEventListener("pointerenter", (event) => isMouse(event) && show());
    element.addEventListener("pointerleave", (event) => isMouse(event) && point());
    element.addEventListener("focusin", show);
    element.addEventListener("focusout", () => point());
    element.addEventListener("click", show);
  };
  for (const tag of tags) listen(tag, true);
  for (const name of names) listen(name, false);
  document.addEventListener("keydown", (event) => event.key === "Escape" && point());
  document.addEventListener("pointerdown", (event) => event.target.closest("[data-part]") || point());

  // Настройки меняют пример и фразу для агента
  const knobs = [...card.querySelectorAll(".knobs input")];
  const update = DEMOS[card.id]?.(stage);
  const apply = () => {
    for (const knob of knobs) if (knob.validity.valid && knob.value !== "") knob.dataset.ok = knob.value;
    const values = Object.fromEntries(knobs.map((knob) => [knob.name, Number(knob.dataset.ok)]));
    for (const slot of card.querySelectorAll("[data-knob]")) slot.textContent = values[slot.dataset.knob];
    update?.(values);
  };
  for (const knob of knobs) {
    knob.addEventListener("input", apply);
    knob.addEventListener("change", () => {
      if (knob.value === "") knob.value = knob.dataset.ok;
      knob.value = Math.round(Math.min(knob.max, Math.max(knob.min, knob.value)));
      apply();
    });
  }
  apply();

  const status = card.querySelector(".say [role=status]");
  card.querySelector(".copy").addEventListener("click", async () => {
    const phrase = card.querySelector(`.say p .${root.lang}`);
    let result = "done";
    try {
      await navigator.clipboard.writeText(phrase.textContent);
    } catch {
      getSelection().selectAllChildren(phrase);
      result = "manual";
    }
    status.textContent = COPIED[root.lang][result];
    setTimeout(() => { status.textContent = ""; }, 4000);
  });
}
