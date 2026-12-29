# Roadmap

Порядок работ от основы до релиза. Что строим и зачем — в [intent.md](intent/001-dictionary/intent.md).

## Фазы

| Фаза | Что делаем | Готово, когда |
|---|---|---|
| **0. Основа** (готово) | CLAUDE.md, intent.md, ROADMAP.md, репозиторий | Владелец одобрил intent |
| **1. Каркас** (готово) | [spec.md](intent/001-dictionary/spec.md), [plan.md](intent/001-dictionary/plan.md), дизайн-система словаря, навигация, поиск, `SKILL.md`, полная карточка «Slider» и две пробные: «Debounce» и «Webhook» | Скилл открывает страницу в Claude Code и Codex; владелец одобрил вид карточки |
| **2. Фронтенд визуальный** (ждёт просмотра владельца) | Ресёрч, список терминов, карточки | Список сверен с источниками ниже; у каждого термина живой пример |
| **3. Фронтенд невизуальный** (ждёт просмотра владельца) | То же, со схемами и симуляциями | То же |
| **4. Бэкенд** (ждёт просмотра владельца) | То же, вход через вопросы простым языком | То же; неэксперт находит нужный подраздел по вопросу |
| **5. Дизайн** (ждёт просмотра владельца) | Основы, цвет, оптика, стили, дизайн-системы | То же; у каждого стиля есть образец и список свойств |
| **5а. Движение и советы профи** (ждёт просмотра владельца) | [spec.md](intent/002-motion-and-practices/spec.md), [plan.md](intent/002-motion-and-practices/plan.md): раздел «Движение и анимация», лучшие практики в карточках | У каждого числа в советах есть источник; проверка проходит; владелец посмотрел |
| **5б. Стили, картинки, слоп и пробелы** (ждёт просмотра владельца) | [spec.md](intent/003-design-and-gaps/spec.md), [plan.md](intent/003-design-and-gaps/plan.md): стили для веба, компонентов и картинок, советы против слопа, раздел «Работа с ИИ», закрытые пробелы | Стиль узнаётся по одному примеру; у стиля есть фраза и для агента, и для генератора картинок; проверка проходит; владелец посмотрел |
| **6. Релиз** | Проверка доступности и адаптивности, инструкция по установке | Установка с нуля по README работает в обоих инструментах |
| **Позже. Геймдев** | Отдельный intent | — |

Фаза 1 начинается с одной карточки намеренно: вид и формат дешевле поправить на одной, чем на сотнях. Две пробные добавляем после её одобрения: на них видно, подходит ли формат невизуальным терминам, работают ли поиск и навигация.

После одобрения вида карточки владелец решил делать фазы 2–5 сразу, одной партией: собрать термины → сверить полноту → написать карточки → независимо проверить факты → владелец смотрит готовый словарь.

## Карта разделов

Ниже — подразделы и примеры терминов. Точный список виден в меню словаря; порядок подразделов задан в [src/sections.toml](src/sections.toml), карточки лежат в [src/terms](src/terms).

### 1. Фронтенд визуальный

| Подраздел | Примеры терминов |
|---|---|
| Раскладка | container, grid, flexbox, gap, padding и margin, sticky, z-index, breakpoint |
| Части страницы | header, footer, hero, section, call to action |
| Форма и поверхность | corner radius, border, outline, shadow, elevation, blur, gradient, opacity |
| Элементы управления | button, input, checkbox, radio, switch, select, combobox, slider (track, thumb, fill, step) |
| Навигация | navbar, sidebar, tabs, breadcrumbs, pagination, carousel, pagination dots |
| Слои поверх страницы | modal, drawer, popover, tooltip, toast, dropdown, backdrop |
| Данные | card, table, list, badge, chip, avatar, accordion |
| Состояния | hover, focus, active, disabled, loading, skeleton, empty state, error |
| Текст | font size, weight, line height, letter spacing, truncation |
| Единицы | px, rem, em, %, vw и vh, fr, ch, clamp |
| Картинки и видео | responsive images, image formats, image crop, video player, sprite sheet |

### Движение и анимация

| Подраздел | Примеры терминов |
|---|---|
| Основы движения | transition, easing, duration, spring, transform origin, motion tokens |
| Микровзаимодействия | sliding indicator, press scale, icon morph, loading button, number ticker |
| Появление и исчезновение | scale in, mask reveal, text reveal, stagger, exit animation |
| Переходы и перестановки | shared element, layout animation, fade through, view transition |
| Движение при прокрутке | parallax, hide on scroll, scroll snap, scroll-driven animation |
| Жесты | swipe to dismiss, rubber banding, momentum, snap points |
| Постоянное движение | marquee, shimmer, pulse |

### 2. Фронтенд невизуальный

| Подраздел | Примеры терминов |
|---|---|
| Как браузер рисует страницу | DOM, render tree, reflow, repaint, event loop |
| Где собирается страница | CSR, SSR, SSG, hydration, streaming |
| Состояние и данные | state, props, store, side effect, optimistic update |
| Связь с сервером | fetch, cache, polling, debounce, throttle, CORS |
| Скорость | LCP, INP, CLS, lazy loading, code splitting |
| Поиск и превью ссылок | open graph, title и meta description, redirect, favicon, robots.txt |
| Хранение в браузере | cookie, localStorage, IndexedDB, service worker |
| Доступность | semantic HTML, ARIA, focus trap, screen reader |
| Инструменты | bundler, transpiler, linter, type checking, source map |

### 3. Бэкенд

Подразделы названы вопросами, чтобы искать можно было без знания терминов.

| Вопрос | Подраздел | Примеры терминов |
|---|---|---|
| Как программы общаются? | API | endpoint, REST, GraphQL, webhook, WebSocket, status code |
| Где хранятся данные? | Базы данных | table, primary key, index, migration, transaction, SQL и NoSQL |
| Кто это и что ему можно? | Вход и права | authentication, authorization, session, JWT, OAuth, role |
| Как не взломают? | Безопасность | hashing, encryption, injection, rate limiting, secrets |
| Что делать долго или потом? | Фоновые задачи | queue, worker, cron, retry, idempotency |
| Как сделать быстрее? | Скорость и нагрузка | cache, load balancer, scaling, CDN, connection pool |
| Из чего состоит система? | Архитектура | monolith, microservices, serverless, middleware, event-driven |
| Где это работает? | Запуск | server, container, CI/CD, environment, domain, DNS |
| Как узнать, что сломалось? | Наблюдение | log, metric, trace, health check, alert, rollback |

### 4. Дизайн

| Подраздел | База | Продвинутое |
|---|---|---|
| От идеи к задаче | user flow, wireframe, prototype, acceptance criteria | information architecture, A/B test |
| Цвет | палитра, контраст, акцент, 60-30-10 | OKLCH, тональные шкалы, выбор акцента, золотое сечение |
| Пропорции и отступы | сетка, шаг 8 px, иерархия | модульная шкала, ряд Фибоначчи, золотое сечение |
| Типографика | начертания, пары шрифтов, длина строки | модульная шкала, tabular numbers, variable fonts |
| Оптические поправки | визуальное выравнивание, оптический центр | overshoot, концентрический радиус, kerning |
| Восприятие и UX | принципы гештальта, эвристики Нильсена | законы Фиттса и Хика, progressive disclosure |
| Дизайн-системы | токены, компоненты, варианты | семантические токены, темы, Material, Apple HIG |
| Стили сайтов и приложений | минимализм, flat, швейцарский стиль, сайт как газета | glassmorphism, Liquid Glass, необрутализм, bento, Frutiger Aero, пиксельный интерфейс |
| Стили компонентов | ghost button, pill, наклейка, билет, чек | gradient border, фольга, вырез, светящаяся кромка |
| Стили для картинок и рекламы | ASCII-арт, пиксель-арт, поп-арт, акварель, line art | ризограф, гравюра, ар-деко, глитч, synthwave, двойная экспозиция |
| Как описать картинку | план, ракурс, свет, место под текст, референс | фокусное расстояние, схема света, inpainting, seed |
| Без ИИ-слопа | вид по умолчанию, пустые слова, настоящие данные, бриф | цикл критики, design.md, происхождение картинки |

У стиля показываем: образец интерфейса, узнаваемые свойства, где уместен (сайт, веб-приложение, другое приложение), слабые места, статус — в тренде, классика или ушёл.

### 5. Работа с ИИ

| Подраздел | Примеры терминов |
|---|---|
| Модели и запросы | prompt, context window, token, system prompt, hallucination, RAG |
| Агенты | AI agent, agent instructions, tool calling, MCP, human in the loop, prompt injection |

### Позже: геймдев

Свет, цвет, материалы и текстуры, шейдеры, частицы, постобработка, камера, анимация.

## Почему такая структура

- **Разделы повторяют устройство предмета, карточки одинаковы.** Так [Diátaxis](https://diataxis.fr/reference/) советует строить справочники.
- **Сначала главное, детали по запросу.** Это [progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/): отсюда «База» и «Продвинутое», и не больше двух уровней вложенности.
- **Поиск по описанию.** Человек пришёл потому, что не знает названия, поэтому синонимы и бытовые описания — обязательная часть карточки.

## Источники для сверки полноты

- Компоненты: [W3C ARIA APG](https://www.w3.org/WAI/ARIA/apg/patterns/), [Component Gallery](https://component.gallery/), [глоссарий NN/g](https://www.nngroup.com/articles/ui-elements-glossary).
- Фронтенд и веб: [MDN](https://developer.mozilla.org/), [web.dev](https://web.dev/).
- Бэкенд: документация PostgreSQL, RFC по HTTP и OAuth, [OWASP](https://owasp.org/).
- Похожие проекты: [agent-design-dictionary](https://github.com/tolewis/agent-design-dictionary), [visual-dictionary](https://github.com/tylercecchi/visual-dictionary), [vibe-words](https://github.com/eliophan/vibe-words). Первые два — про дизайн и интерфейсы, третий — большой текстовый словарь, где есть и бэкенд. Наше отличие — одна страница, где термин можно найти глазами и попробовать руками.
