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
| Движение | transition, easing, duration, keyframes, stagger, parallax |
| Единицы | px, rem, em, %, vw и vh, fr, ch, clamp |

### 2. Фронтенд невизуальный

| Подраздел | Примеры терминов |
|---|---|
| Как браузер рисует страницу | DOM, render tree, reflow, repaint, event loop |
| Где собирается страница | CSR, SSR, SSG, hydration, streaming |
| Состояние и данные | state, props, store, side effect, optimistic update |
| Связь с сервером | fetch, cache, polling, debounce, throttle, CORS |
| Скорость | LCP, INP, CLS, lazy loading, code splitting |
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
| Цвет | палитра, контраст, акцент, 60-30-10 | OKLCH, тональные шкалы, выбор акцента, золотое сечение |
| Пропорции и отступы | сетка, шаг 8 px, иерархия | модульная шкала, ряд Фибоначчи, золотое сечение |
| Типографика | начертания, пары шрифтов, длина строки | модульная шкала, tabular numbers, variable fonts |
| Оптические поправки | визуальное выравнивание, оптический центр | overshoot, концентрический радиус, kerning |
| Восприятие и UX | принципы гештальта, эвристики Нильсена | законы Фиттса и Хика, progressive disclosure |
| Дизайн-системы | токены, компоненты, варианты | семантические токены, темы, Material, Apple HIG |
| Стили | минимализм, flat, material, скевоморфизм, швейцарский стиль | glassmorphism, Liquid Glass, нейморфизм, необрутализм, bento |

У стиля показываем: образец интерфейса, узнаваемые свойства, где уместен (сайт, веб-приложение, другое приложение), слабые места, статус — в тренде, классика или ушёл.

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
