# План: движение и лучшие практики

По [spec.md](spec.md).

1. `build.py`, `src/style.css`: поля `tip`, `practice`, `pro`, `good` и их вид на карточке.
2. `src/sections.toml`, `src/terms`: новый раздел, переезд 12 карточек.
3. Две карточки-образца: Sliding indicator и Scale in.
4. Новые карточки по подразделам (ниже).
5. Советы в карточки, которые уже были.
6. `tests/queries.toml`: запросы к новым терминам.
7. Независимая сверка фактов и чисел, `uv run check.py`, просмотр снимков на 320 и 1440 px.

## Новые карточки

- **motion**: `transform-origin`, `motion-tokens`, `interruptible-animation`, `squash-and-stretch`, `motion-path`
- **micro-interactions**: `sliding-indicator`, `expanding-tab`, `press-scale`, `hover-lift`, `hover-zoom`, `icon-morph`, `line-drawing`, `loading-button`, `number-ticker`, `shake`, `ripple`, `magnetic-button`, `spotlight`, `tilt-card`, `animated-underline`, `floating-label`, `tooltip-delay`, `confetti`
- **reveals**: `scale-in`, `fade`, `slide-in`, `blur-reveal`, `mask-reveal`, `text-reveal`, `typewriter`, `expand-collapse`, `exit-animation`, `entrance-sequence`, `crossfade`, `blur-up`
- **screen-motion**: `shared-element`, `layout-animation`, `directional-slide`, `fade-through`, `circular-reveal`, `list-insert`
- **scroll-motion**: `scroll-progress`, `hide-on-scroll`, `shrinking-header`, `scroll-driven-animation`, `scroll-snap`, `smooth-scroll`, `stacking-cards`, `pinned-section`
- **gestures**: `swipe-to-dismiss`, `rubber-banding`, `momentum`, `hold-to-confirm`, `snap-points`, `pull-to-refresh`, `swipe-actions`
- **loops**: `shimmer`, `pulse`, `border-beam`, `animated-gradient`, `floating`
