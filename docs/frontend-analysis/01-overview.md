# 01 — Overview

Read-only analysis of `llm-arena` at commit state on 2026-12-12. No source file was changed.

## 1. Folder tree

Every file that is not inside `node_modules`, `.next`, `.git`, `.turbo` or `apps/api/.venv`.

```
llm-arena/
├── package.json                      Root pnpm workspace manifest; runs turbo.
├── pnpm-workspace.yaml               Declares `apps/*` as workspace packages.
├── pnpm-lock.yaml                    Lockfile (root).
├── turbo.json                        Turborepo task graph for dev/build/lint.
├── README.md                         Project readme; page list + screenshot table.
├── .gitignore                        Git ignores.
├── FRONTEND_ANALYSIS.md              Previous analysis (not part of the app).
├── docs/
│   ├── screenshots/*.png             16 committed screenshots (8 pages × dark/light).
│   └── frontend-analysis/            This report.
└── apps/
    ├── api/                          FastAPI skeleton (empty except /health).
    │   ├── package.json              Only `dev` script: `uv run fastapi dev app/main.py --port 8000`.
    │   ├── pyproject.toml            Python >=3.13; fastapi[standard], openai, pydantic-settings, tiktoken.
    │   ├── uv.lock                   uv lockfile.
    │   ├── .venv/                    Local virtualenv (55k files; not app source).
    │   └── app/
    │       ├── __init__.py           Empty package marker.
    │       ├── main.py               FastAPI app + CORS + GET /health.
    │       ├── core/__init__.py      Empty package marker.
    │       ├── core/config.py        EMPTY (0 bytes).
    │       ├── llm/__init__.py       Empty package marker.
    │       ├── llm/providers.py      EMPTY (0 bytes).
    │       ├── llm/streaming.py      EMPTY (0 bytes).
    │       ├── llm/judge.py          EMPTY (0 bytes).
    │       ├── llm/tokens.py         EMPTY (0 bytes).
    │       ├── routers/__init__.py   Empty package marker.
    │       ├── routers/compare.py    EMPTY (0 bytes).
    │       └── __pycache__/          Bytecode only.
    └── web/                          Next.js 16 App Router frontend.
        ├── package.json              Dependencies + scripts.
        ├── next.config.ts            cacheComponents, partialPrefetching, Turbopack CSS loader.
        ├── tsconfig.json             Strict TS, path alias `@/* -> ./src/*`.
        ├── eslint.config.mjs         eslint-config-next core-web-vitals + typescript.
        ├── components.json           shadcn config: style radix-nova, rsc true, iconLibrary lucide.
        ├── pnpm-workspace.yaml       `allowBuilds: sharp:false, unrs-resolver:false`.
        ├── pnpm-lock.yaml            Web-package lockfile.
        ├── next-env.d.ts             Next type shim (generated).
        ├── tsconfig.tsbuildinfo      Incremental build cache (generated).
        ├── AGENTS.md                 Next.js agent rules note.
        ├── CLAUDE.md                 Project UI rules (no data layer, tokens only, etc.).
        ├── README.md                 create-next-app boilerplate.
        ├── scripts/screenshots.mjs   Playwright screenshot script for docs/.
        ├── public/
        │   ├── logo.png              App logo used in sidebar and top bar.
        │   ├── file.svg              Unused scaffold asset.
        │   ├── globe.svg             Unused scaffold asset.
        │   ├── next.svg              Unused scaffold asset.
        │   ├── vercel.svg            Unused scaffold asset.
        │   └── window.svg            Unused scaffold asset.
        └── src/
            ├── app/
            │   ├── layout.tsx                     Root layout: fonts, ThemeProvider, AppShell, Toaster.
            │   ├── globals.css                    Tailwind 4 theme, CSS variables, dark/light tokens, blink keyframes.
            │   ├── page.tsx                       Route `/` → ArenaView.
            │   ├── loading.tsx                    Root loading skeleton (panel + cards).
            │   ├── error.tsx                      Root error boundary with reset.
            │   ├── global-error.tsx               Fatal shell error page (inline styles).
            │   ├── not-found.tsx                  404 page.
            │   ├── icon.png                       Favicon (binary).
            │   ├── judge/page.tsx                 Route `/judge` → JudgeView.
            │   ├── judge/loading.tsx              Judge loading skeleton (panel + table).
            │   ├── brochure/page.tsx              Route `/brochure` → BrochureView.
            │   ├── brochure/loading.tsx           Brochure loading skeleton.
            │   ├── templates/page.tsx             Route `/templates` → TemplatesView.
            │   ├── templates/loading.tsx          Templates loading skeleton.
            │   ├── history/page.tsx               Route `/history` → HistoryView.
            │   ├── history/loading.tsx            History loading skeleton.
            │   ├── history/[id]/page.tsx          Route `/history/[id]` → run detail (server component).
            │   ├── history/[id]/loading.tsx       Detail loading skeleton.
            │   ├── history/[id]/not-found.tsx     "Run not found" empty state.
            │   ├── dashboard/page.tsx             Route `/dashboard` → DashboardView.
            │   ├── dashboard/loading.tsx          Dashboard loading skeleton.
            │   ├── settings/page.tsx              Route `/settings` → SettingsView.
            │   └── settings/loading.tsx           Settings loading skeleton.
            ├── components/
            │   ├── layout/app-shell.tsx           Sidebar + mobile sheet + top bar + page transition shell.
            │   ├── layout/app-sidebar.tsx         Desktop rail, nav list, collapse button, mobile sheet.
            │   ├── layout/nav-items.ts            NavItem type + 7 nav entries + lookup helper.
            │   ├── layout/page-transition.tsx     Keyed enter animation per pathname.
            │   ├── layout/theme-provider.tsx      next-themes wrapper (class, dark default, no system).
            │   ├── layout/theme-toggle.tsx        Sun/moon toggle button.
            │   ├── layout/top-bar.tsx             Sticky header: mobile menu, breadcrumb label, theme, avatar.
            │   ├── arena/arena-view.tsx           Composer + results header + summary + grid + state preview.
            │   ├── arena/arena-composer.tsx       Prompt/system/model/temperature/max-token form (client).
            │   ├── arena/arena-summary.tsx        Three StatCards (fastest / cheapest / most tokens).
            │   ├── arena/arena-states-preview.tsx Dev-only empty vs skeleton switcher + button states.
            │   ├── arena/results-grid.tsx         Responsive result grid + mobile tab strip + scroll sync.
            │   ├── arena/results-skeleton.tsx     Result card skeletons.
            │   ├── arena/run-comparison-button.tsx Gold submit button with idle/loading/disabled states.
            │   ├── brochure/brochure-view.tsx     URL bar + stepper + source panel + brochure + call log.
            │   ├── brochure/brochure-url-bar.tsx  URL/tone/model form with fake 1500 ms generate.
            │   ├── brochure/brochure-panel.tsx    Rendered brochure blocks, copy, .md download, fake regenerate.
            │   ├── brochure/brochure-states.tsx   Empty state + scrape-error card preview.
            │   ├── brochure/call-log.tsx          Table of chained LLM calls with totals.
            │   ├── brochure/source-panel.tsx      Tabs: scraped page content and link checklist.
            │   ├── brochure/step-stepper.tsx      3-step progress indicator.
            │   ├── dashboard/charts.tsx           Recharts: cost bars, latency lines, token stack, win rate.
            │   ├── dashboard/dashboard-view.tsx   Stats + charts + recent runs + insight; fake 1200 ms refresh.
            │   ├── dashboard/dashboard-panels.tsx Recent runs list and insight card.
            │   ├── dashboard/dashboard-skeleton.tsx Dashboard loading skeleton.
            │   ├── dashboard/dashboard-states.tsx Empty state preview.
            │   ├── history/history-view.tsx       Search, model/mode filters, sort, pagination, bulk delete, export menu.
            │   ├── history/history-list.tsx       Table (desktop) and card list (mobile) of runs.
            │   ├── history/history-states.tsx     Loading rows + empty history preview.
            │   ├── judge/judge-view.tsx           Config + source answers + verdict section; fake 1600 ms judge.
            │   ├── judge/judge-config.tsx         Judge model select, rubric chips, weight sliders, run button.
            │   ├── judge/judge-card.tsx           Per-model score ring, criteria chips, strengths/weaknesses.
            │   ├── judge/criteria-radar.tsx       Recharts radar of criteria per model.
            │   ├── judge/leaderboard.tsx          Ranked table with score bars.
            │   ├── judge/raw-json-panel.tsx       Collapsible highlighted JSON with toggle.
            │   ├── judge/results-skeleton.tsx     Judge loading skeleton.
            │   ├── judge/run-judge-button.tsx     Gold "Run judge" button.
            │   ├── judge/source-answers.tsx       Include/exclude answers, expandable text.
            │   ├── judge/judge-states.tsx         Empty + skeleton preview.
            │   ├── settings/settings-view.tsx     Section nav, dirty tracking, discard, save toast.
            │   ├── settings/providers-section.tsx Per-provider enable, base URL, model, key, fake test.
            │   ├── settings/defaults-section.tsx  Default system prompt, temperature, max tokens, models.
            │   ├── settings/pricing-section.tsx   Editable price table per model.
            │   ├── settings/appearance-section.tsx Theme picker (dark/light/system).
            │   ├── settings/danger-section.tsx    Clear history / reset settings confirm dialogs.
            │   ├── settings/save-bar.tsx          Sticky unsaved-changes bar.
            │   ├── shared/code-block.tsx          Bordered code block with copy button (no handler on copy).
            │   ├── shared/empty-state.tsx         Dashed card empty state.
            │   ├── shared/inline-script.tsx       Theme bootstrap script tag.
            │   ├── shared/metric-pill.tsx         Icon + value + label pill.
            │   ├── shared/model-badge.tsx         Provider dot + model name; exports colour maps.
            │   ├── shared/page-header.tsx         H1, description, actions slot.
            │   ├── shared/page-skeleton.tsx       Configurable page skeleton (stats/cards/charts/table/panel).
            │   ├── shared/result-card.tsx         Model answer card: status, body, code, metrics, actions.
            │   ├── shared/stat-card.tsx           Stat value + delta + hint + mini sparkline.
            │   ├── shared/status-pill.tsx         Streaming/Done/Error pill.
            │   ├── shared/streaming-cursor.tsx    Blinking gold caret.
            │   ├── shared/ui-states-section.tsx   Generic dev state switcher (dropdown + content).
            │   ├── templates/templates-view.tsx   Library search/filter/sort, grid/list, CRUD in memory.
            │   ├── templates/template-card.tsx    Template card/list row, pin, kebab menu.
            │   ├── templates/template-dialog.tsx  Create/edit form with tag input and live preview.
            │   ├── templates/delete-template-dialog.tsx Delete confirmation.
            │   └── ui/…                          shadcn primitives (19 files, listed in §5).
            ├── lib/
            │   ├── utils.ts                       `export { cn } from "cn"`.
            │   └── theme-script.ts                Pre-paint localStorage theme bootstrap string.
            └── mocks/
                └── data.ts                        All types and all mock datasets (1291 lines).
```

## 2. `package.json` — root

`package.json:1-24`

| Field | Value |
|---|---|
| name / version | `llm-arena` / `1.0.0` |
| type | `module` |
| packageManager | `pnpm@12.5.1` |
| devDependencies | `turbo: ^2.11.13` |
| scripts.dev | `turbo dev` |
| scripts.build | `turbo build` |
| scripts.lint | `turbo lint` |
| scripts.test | `echo "Error: no test specified" && exit 1` |

`turbo.json:2-15` tasks: `dev` (`cache:false`, `persistent:true`), `build` (depends on `^build`, outputs `.next/**`, `!.next/cache/**`, `dist/**`), `lint` (no options).

`pnpm-workspace.yaml:1-2` → `packages: ["apps/*"]`.

## 3. `apps/web/package.json`

`apps/web/package.json:1-46`

### Dependencies

| Package | Version | Role |
|---|---|---|
| `next` | 16.4.6 | Framework + App Router |
| `react` | 19.3.0 | UI runtime |
| `react-dom` | 19.3.0 | DOM renderer |
| `radix-ui` | ^1.8.1 | Single package exporting all Radix primitives used by shadcn |
| `class-variance-authority` | ^0.7.1 | Variant class maps |
| `cn` | ^0.5.2 | The `cn()` class-merge helper imported directly by every UI file |
| `lucide-react` | ^1.80.0 | Icons |
| `next-themes` | ^0.4.6 | Theme class switching + localStorage key `theme` |
| `recharts` | ^3.11.1 | Radar + bar + line charts |
| `shadcn` | ^4.23.0 | Runtime package for `@import "shadcn/tailwind.css"` |
| `sonner` | ^2.0.8 | Toasts |
| `tw-animate-css` | ^1.4.0 | Animation utilities (`animate-in`, `fade-in-0`, …) |

### devDependencies

| Package | Version |
|---|---|
| `@tailwindcss/turbopack` | 4.3.3 |
| `tailwindcss` | 4.3.3 |
| `typescript` | ^5 |
| `@types/node` | ^20 |
| `@types/react` | ^19 |
| `@types/react-dom` | ^19 |
| `eslint` | ^9 |
| `eslint-config-next` | 16.4.6 |
| `playwright-core` | ^1.65.1 (screenshots only) |

### Scripts

`apps/web/package.json:6-12`

| Script | Command |
|---|---|
| dev | `next dev` |
| build | `next build` |
| start | `next start` |
| lint | `eslint` |
| screenshots | `node scripts/screenshots.mjs` |

## 4. Framework, router, state, data fetching, UI

| Concern | Fact | Evidence |
|---|---|---|
| Framework | Next.js 16.4.6, React 19.3.0, App Router | `apps/web/package.json:10-14`, `apps/web/src/app/layout.tsx:1-3` |
| Router | File-system routes under `src/app`; client navigation via `next/link` and `usePathname` | `apps/web/src/components/layout/nav-items.ts:18-25`, `app-sidebar.tsx:6-7` |
| Rendering | Server components by default; 26 files start with `"use client"` | `grep '"use client"'` in `src/components` and `src/app/error.tsx` |
| Next config flags | `cacheComponents: true`, `devIndicators: false`, `partialPrefetching: true`, Turbopack CSS rule for `*.css` | `apps/web/next.config.ts:3-14` |
| State management | React `useState`/`useMemo`/`useEffect`/`useRef`/`useSyncExternalStore` only. No Redux, Zustand, Jotai, Context store | e.g. `arena-composer.tsx:44-49`, `history-view.tsx:65-71` |
| Data fetching | **NONE.** No `fetch`, `axios`, SWR, React Query, server actions, route handlers under `app/api` | `apps/web/CLAUDE.md:7-9` states the rule; no `fetch(` exists in `src` |
| API routes | NOT FOUND (no `src/app/api` directory) | `glob apps/web/src/app/**` |
| UI library | shadcn-style components on `radix-ui`, Tailwind 4 utility classes, `lucide-react` icons, `sonner` toasts | `apps/web/components.json:2-20`, `src/components/ui/*` |
| Charts | recharts 3 (`RadarChart`, `BarChart`, `LineChart`) | `judge/criteria-radar.tsx:3-9`, `dashboard/charts.tsx:3-14` |
| Fonts | `next/font/google`: Inter → `--font-inter`, JetBrains Mono → `--font-jetbrains-mono` | `app/layout.tsx:13-24`, `globals.css:8-11` |
| CSS | Tailwind 4 via `@import "tailwindcss"` + `@theme inline` token mapping; dark on `:root`/`.dark`, light on `.light` | `globals.css:1-3`, `globals.css:76-79`, `globals.css:154-157` |
| Persistence | Only `localStorage["theme"]`. No other browser storage, no cookies | `lib/theme-script.ts:7`, `layout/theme-provider.tsx:8-19` |
| Auth | None. Avatar is a hardcoded "MS" div with `aria-label="Signed in as Mahdiar"` | `top-bar.tsx:51-59` |
| Tests | None in the web app (`scripts.test` at root fails by design) | `package.json:5-10` |

## 5. UI primitives (19 files, unmodified shadcn output)

`src/components/ui/`: `badge.tsx`, `button.tsx`, `card.tsx`, `checkbox.tsx`, `dialog.tsx`, `dropdown-menu.tsx`, `input.tsx`, `progress.tsx`, `scroll-area.tsx`, `select.tsx`, `separator.tsx`, `sheet.tsx`, `skeleton.tsx`, `slider.tsx`, `sonner.tsx`, `switch.tsx`, `table.tsx`, `tabs.tsx`, `textarea.tsx`, `tooltip.tsx` (20 files).

Behaviour-relevant details:

- `button.tsx:29-40` size scale: `default h-8`, `xs h-6`, `sm h-7`, `lg h-9`, `icon size-8`, `icon-xs size-6`, `icon-sm size-7`, `icon-lg size-9`.
- `card.tsx:7-25` `Card` uses `(--card-spacing)` = `1rem`, `sm` = `0.75rem`.
- `skeleton.tsx:4-13` → `animate-pulse rounded-md bg-muted`.
- `slider.tsx:8-22` renders one thumb per value; `range` is `bg-primary`.
- `progress.tsx` and `scroll-area.tsx`, `badge.tsx`, `separator.tsx` are imported nowhere (dead code).
- `table.tsx:6-14` wraps `<table>` in `overflow-x-auto`.

## 6. Environment variables

| Name | Used in | Purpose |
|---|---|---|
| `SCREENSHOT_BASE_URL` | `apps/web/scripts/screenshots.mjs:17` | Override screenshot origin, default `http://localhost:3000` |
| `CHROME_PATH` | `apps/web/scripts/screenshots.mjs:21` | Override Chromium binary for screenshots |

- No `NEXT_PUBLIC_*` variable, no `process.env` access inside `apps/web/src`. Confirmed: zero matches for `process.env` in `src`.
- No `.env`, `.env.local`, `.env.example` anywhere in the repo (search of `.env*` at depth ≤ 3 returned nothing).
- The frontend therefore has **no configured API base URL**. A backend URL must be introduced by you (see 08-api-contract.md §6).

## 7. API workspace (`apps/api`)

| File | State |
|---|---|
| `app/main.py:1-14` | `FastAPI(title="LLM Arena API", version="0.1.0")`; CORS `allow_origins=["http://localhost:3000"]`, credentials, all methods/headers; `GET /health` → `{"status":"ok"}` |
| `app/core/config.py` | empty |
| `app/routers/compare.py` | empty |
| `app/llm/providers.py` | empty |
| `app/llm/streaming.py` | empty |
| `app/llm/judge.py` | empty |
| `app/llm/tokens.py` | empty |
| `pyproject.toml:1-18` | `requires-python >=3.13`; `fastapi[standard]>=0.165.0`, `openai>=3.60.0`, `pydantic-settings>=2.16.3`, `python-dotenv>=1.2.4`, `tiktoken>=0.14.0`; dev: `ipykernel`, `jupyter` |
| `package.json:1-8` | single script `dev: uv run fastapi dev app/main.py --port 8000` |

## 8. Documentation files that shape the code

- `apps/web/CLAUDE.md:5-9` — "No data layer. No `fetch`, `axios`, SWR/React Query, API routes, server actions, env vars, or business logic." This explains why no endpoint exists.
- `apps/web/CLAUDE.md:22-31` — theme token rules; hex values only in `globals.css`.
- `apps/web/CLAUDE.md:78-83` — `pnpm lint` and `pnpm build` before every commit.
- `apps/web/CLAUDE.md:95-101` — "Current foundation" section is **stale**: it claims `/judge`, `/brochure`, `/templates`, `/history`, `/dashboard`, `/settings` are placeholders. They are fully built in this tree.

## 9. Files read / skipped

### Source files read (107 of 108 under `apps/web/src`; the eighth is the binary favicon)

`app/`: `layout.tsx`, `globals.css`, `page.tsx`, `loading.tsx`, `error.tsx`, `global-error.tsx`, `not-found.tsx`, `judge/page.tsx`, `judge/loading.tsx`, `brochure/page.tsx`, `brochure/loading.tsx`, `templates/page.tsx`, `templates/loading.tsx`, `history/page.tsx`, `history/loading.tsx`, `history/[id]/page.tsx`, `history/[id]/loading.tsx`, `history/[id]/not-found.tsx`, `dashboard/page.tsx`, `dashboard/loading.tsx`, `settings/page.tsx`, `settings/loading.tsx`.

`components/`: all 7 `layout/*`, all 6 `arena/*`, all 7 `brochure/*`, all 5 `dashboard/*`, all 3 `history/*`, all 10 `judge/*`, all 7 `settings/*`, all 12 `shared/*`, all 4 `templates/*`, all 20 `ui/*`.

`lib/`: `utils.ts`, `theme-script.ts`. `mocks/`: `data.ts`.

### Non-source files read

`package.json`, `turbo.json`, `pnpm-workspace.yaml`, `README.md`, `apps/web/package.json`, `tsconfig.json`, `next.config.ts`, `components.json`, `eslint.config.mjs`, `AGENTS.md`, `CLAUDE.md`, `apps/web/README.md`, `apps/web/pnpm-workspace.yaml`, `apps/web/scripts/screenshots.mjs`, `apps/api/package.json`, `apps/api/pyproject.toml`, `apps/api/app/main.py`, `apps/api/app/core/config.py`, `apps/api/app/routers/compare.py`, `apps/api/app/llm/*.py` (4 files).

### Skipped, with reason

| File | Reason |
|---|---|
| `apps/web/src/app/icon.png` | Binary favicon; no behaviour. The only `src` file not read. |
| `apps/web/public/*.png, *.svg` | Static assets; `logo.png` is only referenced by `<Image src="/logo.png">` in `app-sidebar.tsx:31` and `top-bar.tsx:33`. |
| `docs/screenshots/*.png` | Committed screenshots, not code. |
| `apps/web/next-env.d.ts`, `tsconfig.tsbuildinfo`, `pnpm-lock.yaml` (×2) | Generated / lock data. |
| `apps/api/uv.lock`, `apps/api/.venv/**`, `__pycache__/**` | Dependency lock and installed packages. |
| `FRONTEND_ANALYSIS.md` | Earlier report about the same code, not source. |
| `.freebuff/`, `.turbo/`, `.git/` | Tooling state. |
