# Plan: стили, картинки, слоп и пробелы

Порядок: ресерч → сборщик и образцы → карточки партиями → проверка текста, фактов и снимков → полная проверка → просмотр владельца.

## Сборщик

- Поле `[image]` — вторая фраза с кнопкой «Скопировать»; `kind = "historical"`; цвет раздела `--ai`.
- `check.py` нажимает все кнопки «Скопировать» на открытой карточке.

## Образцы

`art-styles/ascii-art`, `component-styles/ticket-card`, `anti-slop/default-look`.

## Новые карточки

- **styles**: `blueprint-grid`, `hand-drawn-ui`, `scrapbook-collage`, `frutiger-aero`, `retro-os`, `web-1-0`, `type-first`, `monochrome-accent`, `pixel-ui`, `data-dense`, `quiet-luxury`, `newspaper-style`, `hud-fui`, `dopamine-design`, `earthy-organic`, `spatial-ui`, `anti-design`, `metro-style`
- **component-styles**: `pushable-button`, `ghost-button`, `pill-shape`, `glossy-button`, `keycap`, `gradient-border`, `edge-highlight`, `layered-shadow`, `neon-glow`, `corner-brackets`, `underlined-field`, `cut-corner`, `folder-tab-card`, `scalloped-edge`, `receipt-card`, `polaroid-frame`, `sticker`, `round-seal`, `foil-card`, `card-deck`, `marker-highlight`, `squiggle-underline`, `gradient-text`, `outlined-text`, `knockout-text`, `segment-display`, `dot-grid`, `grainy-gradient`, `edge-fade`, `device-frame`, `comparison-slider`
- **art-styles**: `halftone`, `pixel-art`, `risograph`, `duotone`, `screen-print`, `pop-art`, `engraving`, `line-art`, `punk-zine`, `grunge`, `art-deco`, `art-nouveau`, `bauhaus-style`, `constructivism`, `mid-century-modern`, `op-art`, `ukiyo-e`, `psychedelic-poster`, `surrealism`, `glitch-art`, `chrome-type`, `synthwave`, `vaporwave`, `acid-graphics`, `cyberpunk`, `retrofuturism`, `inflated-3d`, `mcbling`, `isometric`, `low-poly`, `paper-cut`, `watercolor`, `double-exposure`, `film-noir`, `blueprint`, `kawaii`, `solarpunk`
- **image-craft**: `prompt-anatomy`, `shot-size`, `camera-angle`, `copy-space`, `soft-hard-light`, `depth-of-field`, `focal-length`, `golden-hour`, `three-point-lighting`, `rim-light`, `low-key-high-key`, `leading-lines`, `negative-prompt`, `inpainting`, `outpainting`, `reference-image`, `text-in-image`, `packshot`, `key-visual`, `mockup`, `character-consistency`, `seed`, `upscaling`, `color-grading`
- **anti-slop**: `ai-slop`, `card-soup`, `template-chrome`, `empty-copy`, `fake-proof`, `ai-writing-tells`, `real-content`, `signature-element`, `design-brief`, `ai-sheen`, `image-artifacts`, `generic-motif`, `mood-board`, `critique-loop`, `design-md`, `ai-disclosure`, `content-credentials`
- **ai-models**: `prompt`, `context-window`, `ai-token`, `system-prompt`, `hallucination`, `embedding`, `rag`
- **ai-agents**: `ai-agent`, `agent-instructions`, `tool-calling`, `mcp`, `human-in-the-loop`, `prompt-injection`, `evals`
- **seo**: `open-graph`, `meta-tags`, `redirect`, `favicon`, `canonical-url`, `robots-txt`, `structured-data`, `sitemap`
- **media**: `responsive-images`, `image-formats`, `image-crop`, `video-player`, `raster-vector`, `sprite-sheet`
- **product**: `acceptance-criteria`, `user-flow`, `wireframe`, `prototype`, `usability-test`, `information-architecture`, `analytics-event`, `ab-test`
- **в прежние подразделы**: `object-level-access`, `passkey` (access); `browser-devtools`, `pull-request`, `software-license` (dev-tools); `microcopy`, `localization`, `rtl-layout` (text); `inline-validation`, `undo`, `autosave` (states); `filters` (controls); `payment-checkout` (api-basics); `object-storage`, `full-text-search` (databases); `response-time-limits` (perception); `cookie-consent` (page-parts); `streaming-response` (network); `transactional-email` (background-jobs)

## Правки прежних карточек

- 21 стиль получает фразу для генератора картинок; `memphis` и `swiss-style` — пометку `historical`.
- `card`, `testimonial`, `icon`, `text-align`, `aspect-ratio`, `white-space`, `hero`, `texture-noise` ссылаются на новые термины.

## Проверка

- `uv run check.py` целиком, поисковые запросы для новых терминов в `tests/queries.toml`.
- Независимая сверка чисел с источниками.
- Снимки 320, 768 и 1440 px, проход с клавиатуры, пересечения выносок.
