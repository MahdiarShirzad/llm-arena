# LLM Arena — Frontend Analysis for a FastAPI Backend

Scope: the whole repository at `llm-arena`. Read-only analysis. No code was changed.
Date: 2026-12-12.

**Important first fact:** the frontend makes **zero network requests**. `grep` for `fetch(`, `axios`, `process.env` and `NEXT_PUBLIC` in `apps/web/src` finds nothing. Every page renders from `apps/web/src/mocks/data.ts`. The backend therefore has to be wired in from scratch on the frontend side too. This document says which file owns each screen and which endpoint should replace its mock.

A FastAPI skeleton already exists in `apps/api` (see §10). It has only `GET /health` and CORS for `http://localhost:3000`.

---

## 1. Tech stack

| Layer | Choice | Evidence |
| --- | --- | --- |
| Framework | Next.js `16.4.6`, App Router (`src/app`), React Server Components by default | `apps/web/package.json`, `apps/web/src/app/layout.tsx` |
| Language | TypeScript `^5`, `strict: true`, path alias `@/* → ./src/*` | `apps/web/tsconfig.json` |
| Router | Next.js file-system routing. Only dynamic route: `src/app/history/[id]/page.tsx`. Client navigation via `next/link` and `usePathname` | `apps/web/src/components/layout/app-sidebar.tsx` |
| State management | **None.** No Redux/Zustand/Jotai/Context. `useState` + `useMemo` inside each client component. Server components read the mock module directly | `arena-composer.tsx`, `history-view.tsx`, `templates-view.tsx` |
| Data fetching | **None.** No React Query/SWR, no `fetch`. Static imports from `@/mocks/data` | `apps/web/src/components/arena/arena-view.tsx` |
| UI library | shadcn/ui style components on `radix-ui` in `src/components/ui/*`, `lucide-react` icons, `recharts` charts, `sonner` toasts, `next-themes` for dark/light | `apps/web/package.json` |
| Styling | Tailwind CSS `4.3.3` via `@tailwindcss/turbopack`, CSS variables in `src/app/globals.css` | `apps/web/next.config.ts`, `globals.css` |
| Fonts | `Inter` + `JetBrains_Mono` through `next/font/google` | `apps/web/src/app/layout.tsx` |
| Build tool | Turbopack (Next 16 default, `turbopack.rules` in `next.config.ts`) + Turborepo `^2.11.13` at the root | `turbo.json`, root `package.json` |
| Package manager | pnpm `12.5.1`, workspace `apps/*` | `pnpm-workspace.yaml`, root `package.json` |
| Backend (existing) | FastAPI `>=0.165.0` + `openai`, `pydantic-settings`, `python-dotenv`, `tiktoken`; Python `>=3.13`, `uv` | `apps/api/pyproject.toml`, `apps/api/package.json` |
| Env variables | **Frontend: none.** Only `node scripts/screenshots.mjs` reads `SCREENSHOT_BASE_URL` and `CHROME_PATH`. Backend: none defined yet, `apps/api/app/core/config.py` is empty | `apps/web/scripts/screenshots.mjs`, `apps/api/app/core/config.py` |

Server-rendering details that matter for the API:
- `apps/web/next.config.ts` sets `cacheComponents: true` and `partialPrefetching: true`.
- `apps/web/src/app/history/[id]/page.tsx` uses `generateStaticParams()` over `historyRuns` and `export const instant = false`. A real backend breaks static generation: this page must become dynamic (`params` → fetch) or use `generateStaticParams` with a build-time fetch.

---

## 2. Pages and user flows

Sidebar order is defined once in `apps/web/src/components/layout/nav-items.ts`: Arena `/`, Judge `/judge`, Brochure `/brochure`, Templates `/templates`, History `/history`, Dashboard `/dashboard`, Settings `/settings`.

There is **no battle mode, no side-by-side mode with anonymous labels, no direct chat, no vote-and-reveal flow, and no standalone leaderboard page** in this codebase. "Arena" is a multi-select comparison (2–4 models side by side). The only leaderboard is a table inside Judge. The only vote-like control is a local "Helpful" toggle. Do not build features the UI cannot show.

### 2.1 Arena — `/` → `src/app/page.tsx` → `arena-view.tsx`

Components: `ArenaComposer`, `ArenaSummary`, `ResultsGrid` → `ResultCard`, `ArenaStatesPreview` (dev-only).

User flow as built:
1. `ArenaView` renders `models`, `promptTemplates`, and `arenaDemo` (a hardcoded finished run) into `ArenaComposer`.
2. The composer prefills: `prompt` = the rate-limiter prompt, `systemPrompt` = the staff-engineer prompt, `selectedIds` = 3 model ids, `temperature` = 0.7, `maxTokens` = "1024".
3. User edits system prompt (collapsible), prompt, model chips (min 2 enforced: removing the third while 2 remain is blocked — `toggleModel` in `arena-composer.tsx`), temperature slider 0–2 step 0.05, max tokens numeric input. A template dropdown replaces the prompt text with a `PromptTemplate.prompt`.
4. Token estimate is client-side: `words * 1.35`, shown before send (`arena-composer.tsx`, `tokenEstimate`).
5. "Run comparison" (`RunComparisonButton`) is `type="submit"`, but the form is `onSubmit={(e) => e.preventDefault()}`. **Nothing happens.** The results below are always `arenaDemo`.
6. Results grid shows 3 cards: `gpt-4o-mini` (done, with code sample), `gemini-2.5-flash` (streaming, blink cursor), `deepseek-chat` (error + Retry button that has no handler). Header says `<run_id> · 3 models · gpt-4o-mini leads` and a "judge pick" badge.
7. Summary strip: fast / cheap / most-tokens, computed by hand in `arenaSummary` (not derived).
8. Per-card actions: copy (works, clipboard), expand dialog, Helpful toggle (`voted` local state only), Retry (no handler).

### 2.2 Judge — `/judge` → `src/app/judge/page.tsx` → `judge-view.tsx`

1. `JudgeConfig`: pick judge model from `Select`, toggle rubric criteria (at least 1 stays on), set weights per criterion with sliders, optional judge system prompt.
2. `SourceAnswers`: checkbox per answer (which answers go to the judge), expand to read an answer, token count per answer. Header is hardcoded `run_01`.
3. "Run judge": `onRun` sets `running = true`; `useEffect` turns it off after 1600 ms (`judge-view.tsx:31`). While running, `JudgeResultsSkeleton` replaces results.
4. Results: `CriteriaRadar` (recharts radar per model), `Leaderboard` (rank, model, bar, total /10), `JudgeCard` per model (ring score, per-criterion chips, strengths, weaknesses, reasoning), `RawJsonPanel` (collapsed pretty JSON).
5. Header: `<verdict id> · gemini-2.5-flash judged · 86% confidence`, badge `<winner> wins`.

### 2.3 Brochure — `/brochure` → `src/app/brochure/page.tsx` → `brochure-view.tsx`

1. `BrochureUrlBar`: URL input, tone `Professional | Humorous`, model select, Generate.
2. Generate only sets a spinner for 1500 ms (`brochure-url-bar.tsx:40`).
3. `StepStepper`: three fixed steps — Scrape page (done), Pick relevant links (done), Write brochure (active).
4. `SourcePanel`: tabs "Page content" (title + scraped text + word count) and "Links" (10 links, type badge, relevant badge, checkbox to include).
5. `BrochurePanel`: renders structured blocks (`heading | paragraph | list | callout`) with a blink cursor on the last block; Copy → markdown, Download `.md`, Regenerate (spinner 1400 ms, `brochure-panel.tsx:153`), Fullscreen dialog. Footer always says "streaming".
6. `CallLog`: table of 3 chained LLM calls with tokens/latency/cost + totals row.

### 2.4 Templates — `/templates` → `src/app/templates/page.tsx` → `templates-view.tsx`

1. Search (title/prompts/tags), tag filter chips (`All, Summarization, Coding, Writing, Analysis, Translation`), grid/list toggle.
2. Sort: pinned first, then `usageCount` desc (`useMemo` in `templates-view.tsx`).
3. New template → `TemplateDialog` (name, tags, system prompt, user prompt with `{{variable}}` highlighting, live preview). Save only requires title + system prompt.
4. Card menu: Edit, Duplicate (`title + " copy"`), Delete (confirm dialog), Pin/Unpin. All mutations are `setTemplates` on local state; a page reload loses them.
5. "Use in Arena" / "Arena" is a plain `Link href="/"` — the template is **not** passed to the Arena.

### 2.5 History — `/history` → `history-view.tsx`, `/history/[id]` → `[id]/page.tsx`

List:
1. Search, model multi-filter, mode filter (`All, Compare, Judge, Brochure`), "Last 30 days" button (inert), sort (`Newest, Oldest, Cost, Tokens`).
2. Client-side pagination, `pageSize = 8`, "Showing x–y of n".
3. Row checkbox selection + bulk bar; "Delete" removes from local `runs` state only.
4. Export dropdown (JSON / CSV) is inert.
5. Table columns: checkbox, Prompt (title + prompt), Mode, Models (dots), Winner, Tokens (in+out), Cost, When (`relativeDate`), chevron.

Detail:
1. Breadcrumb, title, date (UTC, `Intl.DateTimeFormat`), mode, run id.
2. "Re-run in Arena" → `/` (no data passed). "Delete" inert.
3. Prompt card: system + user in `CodeBlock`s.
4. Four stat cards computed from responses: total tokens (in/out), total cost, avg latency, winner.
5. Responses grid reuses `ResultCard`.
6. Judge result: winning `JudgeCard` + "Why this one won" text and a link to `/judge`.
7. **Bug to know about:** the page looks up `run` by id but renders `historyRunDetail` (always `run_01`) for responses and judge data. Only the title/date come from the URL id.

### 2.6 Dashboard — `/dashboard` → `dashboard-view.tsx`

1. Range toggle `7d | 30d | 90d` (state only, does not change data), refresh button (skeleton for 1200 ms, `dashboard-view.tsx:44`).
2. Four stat cards, **values hardcoded as strings** in `dashboard-view.tsx`: `128` runs, `1.84M` tokens, `$4.54`, `3.42s`, each with a hardcoded delta and 7-point sparkline from `dashboardSparkline`.
3. Charts from mocks: `CostPerModelChart` (`modelUsage`), `LatencyOverTimeChart` (`dashboardLatencySeries`, one line per model in `models` order), `TokensPerModelChart` (`dashboardModelTokens`), `WinRateChart` (`dashboardWinRates`).
4. `RecentRuns` = first 5 of `historyRuns`; `InsightCard` = `dashboardInsight` + `modelUsage` lookups.

### 2.7 Settings — `/settings` → `settings-view.tsx`

Five sections (`providers`, `defaults`, `pricing`, `appearance`, `danger`), sticky "Unsaved changes" bar (`save-bar.tsx`).
1. Providers: per provider — enabled switch, base URL, model name, masked API key (Ollama shows "no key needed"), status dot from `ProviderSetting.status`, "Test connection" (spinner 1400 ms, `providers-section.tsx:52`).
2. Defaults: default system prompt, temperature, max tokens, default model ids.
3. Pricing: editable input/output price per 1M tokens, read-only context window.
4. Appearance: theme.
5. Danger: "Clear history" and "Reset settings" confirm dialogs → `toast.success(...)` only (`danger-section.tsx`).
6. Save → `setDirty(false)` + `toast.success("Settings saved")` (`settings-view.tsx`). Discard bumps a `resetKey` to remount the section.

---

## 3. Mock data — every fake source

All typed data lives in one file: **`apps/web/src/mocks/data.ts`** (≈1,000 lines). There is no local JSON, no MSW, no indexedDB. `localStorage` is used only for the theme (`apps/web/src/lib/theme-script.ts:7`).

### 3.1 Static datasets in `mocks/data.ts`

| Export | Type | Consumed by | Replace with |
| --- | --- | --- | --- |
| `models` (4: gpt-4o-mini, gemini-2.5-flash, deepseek-chat, llama3.2) | `Model[]` | Arena composer, Judge select, Brochure select, Pricing table, History filter, Dashboard legends | `GET /api/models` |
| `promptTemplates` (5 quick prompts) | `PromptTemplate[]` | Arena "Use template" dropdown | `GET /api/prompt-templates` |
| `arenaDemo` (run_01, 3 responses) | `ArenaDemo` | Arena page + history detail responses | `POST /api/runs/compare` (stream) + `GET /api/runs/{id}` |
| `arenaSummary` (fastest/cheapest/tokens) | `ArenaSummaryItem[]` | Arena summary strip | `run.summary` in `run_done` event / `GET /api/runs/{id}` |
| `judgeCriteria` (5 criteria with default weights) | `JudgeCriterion[]` | Judge config, radar | `GET /api/judge/criteria` |
| `judgeSourceAnswers` (4 answers) | `JudgeSourceAnswer[]` | Judge Source answers | responses of the run: `GET /api/runs/{id}` |
| `judgeVerdict` (scores for 4 models, rawJson) | `JudgeVerdict` | Judge results, history detail | `POST /api/runs/{id}/judge`, `GET /api/runs/{id}/judge` |
| `brochureDemo` (url, page content, 10 links, 3 steps, blocks, call log) | `BrochureDemo` | Brochure page | `POST /api/brochures` (stream) |
| `libraryTemplates` (9) | `LibraryTemplate[]` | Templates page | `GET/POST/PATCH/DELETE /api/templates` |
| `historyRuns` (12 runs) | `HistoryRun[]` | History list, Dashboard recent runs, `generateStaticParams` | `GET /api/runs` |
| `historyRunDetail` | `HistoryRunDetail` | `/history/[id]` | `GET /api/runs/{id}` |
| `usageSeries` (14 days) | `UsagePoint[]` | **Not imported anywhere** (defined, unused) | `GET /api/stats/usage` |
| `modelUsage` (4 rows) | `ModelUsage[]` | Cost chart, Insight card | `GET /api/stats/models` |
| `dashboardSparkline` | `DashboardSparkline` | Stat card sparklines | part of `GET /api/stats/summary` |
| `dashboardLatencySeries` (8 points × 4 models) | `DashboardLatencyPoint[]` | Latency chart | `GET /api/stats/models` |
| `dashboardModelTokens` | `DashboardModelTokens[]` | Tokens chart | `GET /api/stats/models` |
| `dashboardWinRates` | `DashboardWinRate[]` | Win rate chart | `GET /api/stats/models` |
| `dashboardInsight` | `DashboardInsight` | Insight card | `GET /api/stats/insight` |
| `providerSettings` (4) | `ProviderSetting[]` | Settings → Providers | `GET /api/providers` |
| `settingsDefaults` | `SettingsDefaults` | Settings → Defaults | `GET /api/settings` |

### 3.2 Exact shapes (copy these into Pydantic models)

```ts
export type ModelProvider = "openai" | "gemini" | "deepseek" | "ollama";

export type Model = {
  id: string;            // "gpt-4o-mini"
  provider: ModelProvider;
  providerLabel: string; // "OpenAI"
  name: string;
  pricePer1mInput: number;   // USD per 1M input tokens
  pricePer1mOutput: number;
  contextWindow: number;
};

export type RunStatus = "streaming" | "done" | "error";

export type ModelMetrics = {
  latencyMs: number;
  tokensIn: number;
  tokensOut: number;
  costUsd: number;
  tokensPerSecond: number;
};

export type ResponseCodeSample = { language: string; filename?: string; code: string };

export type ModelResponse = {
  modelId: string;
  response: string;
  metrics: ModelMetrics;
  status: RunStatus;
  error?: string;
  code?: ResponseCodeSample;
};

export type ArenaDemo = {
  id: string; prompt: string; systemPrompt: string;
  selectedModelIds: string[]; winnerModelId: string;
  responses: ModelResponse[];
};

export type ArenaSummaryItem = {
  id: "fastest" | "cheapest" | "tokens";
  label: string; value: string; hint: string;   // value is a formatted string: "2.31s", "$0.00029"
};

export type PromptTemplate = {
  id: string; title: string; description: string;
  category: "Engineering" | "Data" | "Product" | "Evaluation";
  prompt: string; tags: string[];
};

export type HistoryMode = "Compare" | "Judge" | "Brochure";

export type HistoryRun = {
  id: string; title: string; prompt: string; mode: HistoryMode;
  modelIds: string[]; winnerModelId?: string;
  tokensIn: number; tokensOut: number; costUsd: number;
  createdAt: string;        // ISO
  relativeDate: string;     // "2 hours ago" — preformatted
  status: RunStatus;
};

export type HistoryRunDetail = {
  id: string; title: string; prompt: string; systemPrompt: string;
  mode: HistoryMode; createdAt: string; winnerModelId: string;
  responses: ModelResponse[];
};

export type JudgeCriterionId = "accuracy" | "clarity" | "conciseness" | "creativity" | "safety";
export type JudgeCriterion = { id: JudgeCriterionId; label: string; description: string; defaultWeight: number };
export type JudgeRubricWeight = { criterionId: JudgeCriterionId; label: string; weight: number };
export type JudgeSourceAnswer = { modelId: string; answer: string; tokenCount: number; included: boolean };
export type JudgeScore = {
  modelId: string;
  total: number;                                 // 0–10, weighted
  criteria: Record<JudgeCriterionId, number>;     // each 0–10
  strengths: string[]; weaknesses: string[]; reasoning: string;
};
export type JudgeVerdict = {
  id: string; judgeModelId: string; prompt: string;
  rubric: JudgeRubricWeight[]; scores: JudgeScore[];
  winnerModelId: string; confidence: number;      // 0–1
  durationMs: number; costUsd: number;
  rawJson: string;                               // pretty-printed JSON string, rendered as text
};

export type BrochureTone = "Professional" | "Humorous";
export type BrochureLinkType = "About" | "Careers" | "Pricing" | "Product" | "Blog" | "Docs";
export type BrochureLink = { id: string; label: string; url: string; type: BrochureLinkType; relevant: boolean };
export type BrochureStepStatus = "done" | "active" | "pending";
export type BrochureStep = { id: number; title: string; detail: string; status: BrochureStepStatus };
export type BrochureBlock =
  | { kind: "heading"; level: 1 | 2; text: string }
  | { kind: "paragraph"; text: string }
  | { kind: "list"; items: string[] }
  | { kind: "callout"; text: string };
export type BrochureCallLogEntry = {
  id: string; call: string; modelId: string;
  tokensIn: number; tokensOut: number; latencyMs: number; costUsd: number;
};
export type BrochureDemo = {
  url: string; tone: BrochureTone; modelId: string;
  pageTitle: string; pageContent: string;
  links: BrochureLink[]; steps: BrochureStep[];
  blocks: BrochureBlock[]; callLog: BrochureCallLogEntry[];
};

export type LibraryTemplate = {
  id: string; title: string; tags: string[];
  systemPrompt: string; userPrompt: string;
  lastUsed: string;   // human string: "2 hours ago", "never"
  usageCount: number; pinned: boolean;
};

export type UsagePoint = { date: string; runs: number; tokens: number; costUsd: number; p50LatencyMs: number };
export type ModelUsage = { modelId: string; provider: ModelProvider; runs: number; tokens: number; avgLatencyMs: number; costUsd: number };
export type DashboardRange = "7d" | "30d" | "90d";
export type DashboardSparkline = { runs: number[]; tokens: number[]; cost: number[]; latency: number[] };
export type DashboardLatencyPoint = { label: string; values: number[] };      // values indexed like `models`
export type DashboardModelTokens = { modelId: string; tokensIn: number; tokensOut: number };
export type DashboardWinRate = { modelId: string; wins: number; runs: number; winRate: number };
export type DashboardInsight = { cheapestModelId: string; fastestModelId: string; title: string; body: string };

export type ProviderStatus = "connected" | "not_configured" | "unreachable";
export type ProviderSetting = {
  provider: ModelProvider; label: string; enabled: boolean;
  baseUrl: string;
  apiKeyMasked: string | null;   // display-only, e.g. "sk-••••4f2a"
  modelName: string; status: ProviderStatus; note?: string;
};
export type SettingsDefaults = { systemPrompt: string; temperature: number; maxTokens: string; modelIds: string[] };
```

Template duplication to settle on the backend: `PromptTemplate` (Arena dropdown, 5 items) and `LibraryTemplate` (Templates page, 9 items) are **two different types with different fields**. The UI keeps them apart. Either store both (a `kind` column) or drop `PromptTemplate` and seed it from `LibraryTemplate.systemPrompt` + `userPrompt` — but then the Arena dropdown loses `description`/`category`.

### 3.3 Fake delays and fake side effects (all `setTimeout`)

| File | Line | What is faked | Replaced by |
| --- | --- | --- | --- |
| `components/brochure/brochure-url-bar.tsx` | 40 | Generate spinner 1500 ms | `POST /api/brochures` SSE stream |
| `components/brochure/brochure-panel.tsx` | 153 | Regenerate spinner 1400 ms | `POST /api/brochures/{id}/regenerate` |
| `components/judge/judge-view.tsx` | 31 | Judge run 1600 ms | `POST /api/runs/{id}/judge` |
| `components/dashboard/dashboard-view.tsx` | 44 | Refresh skeleton 1200 ms | `GET /api/stats/*` |
| `components/settings/providers-section.tsx` | 52 | Test connection 1400 ms | `POST /api/providers/{provider}/test` |
| `components/shared/result-card.tsx` | 168 | Copy tooltip reset (legit, keep) | — |
| `components/brochure/brochure-panel.tsx` | 135 | Copy tooltip reset (legit, keep) | — |

### 3.4 Local mutations with no persistence

| File | Action | Backend call |
| --- | --- | --- |
| `components/templates/templates-view.tsx` (`submit`, `duplicate`, `togglePin`, delete `onConfirm`) | create/edit/duplicate/pin/delete templates | `POST/PATCH/DELETE /api/templates`, `POST /api/templates/{id}/duplicate` |
| `components/history/history-view.tsx` (`deleteSelected`) | delete runs | `POST /api/runs/bulk-delete` |
| `components/settings/settings-view.tsx` (`save`) | toast only | `PATCH /api/settings` |
| `components/settings/danger-section.tsx` | toasts only | `DELETE /api/history`, `POST /api/settings/reset` |
| `components/shared/result-card.tsx` (`voted`) | "Helpful" toggle | `POST /api/runs/{run_id}/votes` (optional, currently view-only) |
| `components/judge/source-answers.tsx` (`included`), `components/brochure/source-panel.tsx` (`included`), `components/judge/judge-config.tsx` (`weights`, `activeCriteria`) | form state | sent in the POST body of the judge / brochure request |

### 3.5 Values hardcoded directly in JSX (not in mocks/data.ts)

- Dashboard stat cards: `"128"`, `"1.84M"`, `"$4.54"`, `"3.42s"`, hints `"4 workspaces"`, `"Budget $12.00"`, `"Fastest: gemini"` — `components/dashboard/dashboard-view.tsx`.
- Signed-in user `"MS"`, aria-label `"Signed in as Mahdiar"` — `components/layout/top-bar.tsx`.
- Judge default system prompt (a const in the component) — `components/judge/judge-view.tsx`.
- Judge source panel label `run_01` — `components/judge/source-answers.tsx`.
- "Mock data · v0.1" in the mobile sidebar — `components/layout/app-sidebar.tsx`.
- Brochure call names `fetch_page_content`, `select_relevant_links`, `generate_brochure` — `mocks/data.ts` `brochureDemo.callLog`; use these as step ids on the backend.

---

## 4. Required API endpoints

No frontend file calls the API yet. The "Caller" column names the component that owns that data today and must be refactored to call it. Prefix is a proposal: `/api`.

### 4.1 Core: models, providers, settings

| Method | Path | Purpose | Request body | Response (JSON) | Caller | Stream |
| --- | --- | --- | --- | --- | --- | --- |
| GET | `/api/models` | Model catalog + pricing | — | `[{"id":"gpt-4o-mini","provider":"openai","providerLabel":"OpenAI","name":"gpt-4o-mini","pricePer1mInput":0.15,"pricePer1mOutput":0.6,"contextWindow":128000}]` | `arena-view.tsx`, `judge-view.tsx`, `brochure-view.tsx`, `pricing-section.tsx`, `history-view.tsx` | no |
| GET | `/api/providers` | Provider config, keys masked | — | `[{"provider":"openai","label":"OpenAI","enabled":true,"baseUrl":"https://api.openai.com/v1","apiKeyMasked":"sk-••••4f2a","modelName":"gpt-4o-mini","status":"connected","note":"Key verified 3 minutes ago"}]` | `providers-section.tsx` | no |
| PUT | `/api/providers/{provider}` | Update enabled/baseUrl/model/apiKey | `{"enabled":true,"baseUrl":"https://api.openai.com/v1","modelName":"gpt-4o-mini","apiKey":"sk-..."}` | same `ProviderSetting` object | `providers-section.tsx` | no |
| POST | `/api/providers/{provider}/test` | Live key check | — | `{"status":"connected","latencyMs":412,"note":"Key verified just now"}` | `providers-section.tsx` | no |
| GET | `/api/settings` | Workspace defaults | — | `{"systemPrompt":"You are a staff platform engineer…","temperature":0.7,"maxTokens":"1024","modelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat"]}` | `defaults-section.tsx` | no |
| PATCH | `/api/settings` | Save defaults/pricing/appearance | `{"systemPrompt":"…","temperature":0.5,"maxTokens":"2048","modelIds":["gpt-4o-mini"]}` | full settings object | `settings-view.tsx` (`save`) | no |
| POST | `/api/settings/reset` | Reset to shipped defaults | — | `{"ok":true}` | `danger-section.tsx` | no |
| GET | `/api/judge/criteria` | Rubric definitions | — | `[{"id":"accuracy","label":"Accuracy","description":"Correct claims, no confident errors.","defaultWeight":0.4}]` | `judge-config.tsx` | no |

### 4.2 Compare runs (the Arena core)

| Method | Path | Purpose | Request body | Response | Caller | Stream |
| --- | --- | --- | --- | --- | --- | --- |
| POST | `/api/runs/compare` | Fan one prompt out to 2–4 models, stream tokens | `{"prompt":"Design a rate limiter…","systemPrompt":"You are a staff platform engineer…","modelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat"],"temperature":0.7,"maxTokens":1024}` | `text/event-stream` (see events below) | `arena-composer.tsx` + `run-comparison-button.tsx` (replace `preventDefault`) | **SSE required** |
| POST | `/api/runs/{runId}/retry/{modelId}` | Re-run one failed model | `{"temperature":0.7,"maxTokens":1024}` | SSE, same event vocabulary for one model | `result-card.tsx` Retry button (no handler today) | **SSE required** |
| GET | `/api/runs` | History list, filter/sort/paginate | query: `?search=&mode=Compare&modelIds=gpt-4o-mini&sort=newest&page=1&pageSize=8&from=2026-11-12&to=2026-12-12` | `{"items":[HistoryRun],"total":12,"page":1,"pageSize":8}` | `history-view.tsx` | no |
| GET | `/api/runs/{id}` | One run with prompt + responses + summary | — | `{"id":"run_01","title":"Multi-tenant rate limiter","prompt":"…","systemPrompt":"…","mode":"Compare","createdAt":"2026-11-26T09:42:00Z","winnerModelId":"gpt-4o-mini","responses":[{...ModelResponse}],"summary":[{"id":"fastest","label":"Fastest","value":"2.31s","hint":"gemini-2.5-flash · first token"}]}` | `history/[id]/page.tsx` | no |
| GET | `/api/runs/recent?limit=5` | Dashboard recent list | — | `[HistoryRun]` | `dashboard-panels.tsx` | no |
| DELETE | `/api/runs/{id}` | Delete one run | — | `204` | `history/[id]/page.tsx` Delete button (no handler) | no |
| POST | `/api/runs/bulk-delete` | Delete selected | `{"ids":["run_01","run_07"]}` | `{"deleted":2}` | `history-view.tsx` | no |
| DELETE | `/api/history` | Clear all history | — | `{"deleted":12}` | `danger-section.tsx` | no |
| GET | `/api/runs/export?format=json\|csv` | Export filtered runs | query same as list | file download (`text/csv` / `application/json`, `Content-Disposition: attachment`) | `history-view.tsx` Export dropdown | no |
| POST | `/api/runs/{runId}/votes` | "Helpful" on one response (optional) | `{"modelId":"gpt-4o-mini","helpful":true}` | `{"runId":"run_01","modelId":"gpt-4o-mini","helpful":true}` | `result-card.tsx` (`voted`) | no |
| POST | `/api/runs/{runId}/winner` | Record the winner if a human picks (`judge pick` badge assumes one) | `{"modelId":"gpt-4o-mini"}` | `{"runId":"run_01","winnerModelId":"gpt-4o-mini"}` | not in UI today — see §8 | no |

SSE event vocabulary for `POST /api/runs/compare` (one connection, multiplexed by `modelId`):

```
event: run_started
data: {"runId":"run_01","modelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat"]}

event: model_started
data: {"modelId":"gpt-4o-mini"}

event: token
data: {"modelId":"gpt-4o-mini","delta":"Use a token bucket per tenant"}

event: model_done
data: {"modelId":"gpt-4o-mini","metrics":{"latencyMs":2840,"tokensIn":412,"tokensOut":386,"costUsd":0.00029,"tokensPerSecond":71.4},"code":{"language":"typescript","filename":"rate-limit.ts","code":"..."}}

event: model_error
data: {"modelId":"deepseek-chat","error":"Stream ended before the first token (upstream 503). The request was retried twice with backoff.","metrics":{"latencyMs":30000,"tokensIn":398,"tokensOut":0,"costUsd":0,"tokensPerSecond":0}}

event: run_done
data: {"runId":"run_01","summary":[{"id":"fastest","label":"Fastest","value":"2.31s","hint":"gemini-2.5-flash · first token"}]}
```

Why SSE and not polling: `ResultCard` renders a blink cursor while `status === "streaming"` and appends text per paragraph (`components/shared/result-card.tsx`). The UI also needs per-model `tokensPerSecond` and a first-token latency. WebSocket is not needed: the flow is one request → one response stream.

### 4.3 Judge

| Method | Path | Purpose | Request body | Response | Caller | Stream |
| --- | --- | --- | --- | --- | --- | --- |
| POST | `/api/runs/{runId}/judge` | Score included answers, persist verdict | `{"judgeModelId":"gemini-2.5-flash","systemPrompt":"You are a strict evaluator…","rubric":[{"criterionId":"accuracy","label":"Accuracy","weight":0.4},{"criterionId":"clarity","label":"Clarity","weight":0.25}],"includeModelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat","llama3.2"]}` | `{"id":"jdg_01HZXQ4M8K","judgeModelId":"gemini-2.5-flash","prompt":"…","rubric":[...],"scores":[{"modelId":"gpt-4o-mini","total":8.6,"criteria":{"accuracy":8.6,"clarity":9,"conciseness":8.2,"creativity":7.4,"safety":9.4},"strengths":["…"],"weaknesses":["…"],"reasoning":"…"}],"winnerModelId":"gpt-4o-mini","confidence":0.86,"durationMs":3120,"costUsd":0.00184,"rawJson":"{...}"}` | `judge-view.tsx` (`onRun`) | **No** — the UI shows a skeleton, not tokens |
| GET | `/api/runs/{runId}/judge` | Load existing verdict | — | `JudgeVerdict` or `404` | `history/[id]/page.tsx`, `judge-view.tsx` | no |

Judge must be non-streaming: `judge-view.tsx` swaps the whole result block for `JudgeResultsSkeleton`, and `RawJsonPanel` expects one complete JSON string.

### 4.4 Templates

| Method | Path | Purpose | Request body | Response | Caller | Stream |
| --- | --- | --- | --- | --- | --- | --- |
| GET | `/api/templates` | Library list | query `?search=&tag=Coding` | `[{"id":"tpl_ticket_triage","title":"Ticket triage","tags":["Analysis","Support"],"systemPrompt":"…","userPrompt":"Triage these tickets…","lastUsed":"2 hours ago","usageCount":148,"pinned":true}]` | `templates-view.tsx` | no |
| POST | `/api/templates` | Create | `{"title":"Incident timeline","tags":["SRE"],"systemPrompt":"…","userPrompt":"…"}` | created `LibraryTemplate` | `templates-view.tsx` (`submit`) | no |
| PATCH | `/api/templates/{id}` | Edit / pin | `{"title":"…","tags":["SRE"],"systemPrompt":"…","userPrompt":"…","pinned":true}` | updated object | `templates-view.tsx` | no |
| POST | `/api/templates/{id}/duplicate` | Duplicate | — | new object with `title + " copy"` | `templates-view.tsx` (`duplicate`) | no |
| DELETE | `/api/templates/{id}` | Delete | — | `204` | `delete-template-dialog.tsx` | no |
| GET | `/api/prompt-templates` | Quick prompts for Arena | — | `[{"id":"tpl_architecture_review","title":"Architecture review","description":"…","category":"Engineering","prompt":"Review this system design…","tags":["review","scaling"]}]` | `arena-composer.tsx` | no |

`lastUsed` and `usageCount` are display strings/ints. Either store `last_used_at` (ISO) and format on the server, or send the human string. The UI does no date math.

### 4.5 Brochure

| Method | Path | Purpose | Request body | Response | Caller | Stream |
| --- | --- | --- | --- | --- | --- | --- |
| POST | `/api/brochures` | Fetch URL → pick links → write brochure | `{"url":"https://cadencehq.com","tone":"Professional","modelId":"gemini-2.5-flash"}` | SSE (below) | `brochure-url-bar.tsx` (`generate`) | **SSE required** |
| POST | `/api/brochures/{id}/regenerate` | Rewrite the brochure for the same source | `{"tone":"Humorous","modelId":"gpt-4o-mini"}` | SSE, same events | `brochure-panel.tsx` (`regenerate`) | **SSE required** |
| GET | `/api/brochures/{id}` | Reopen saved brochure | — | `BrochureDemo` JSON | not used today (History only links to run detail) | no |

SSE events (the UI's three fixed steps and block-by-block render map to this):

```
event: step
data: {"id":1,"title":"Scrape page","detail":"landing page · 812 tokens","status":"active"}
event: source
data: {"pageTitle":"Cadence — product analytics for engineering teams","pageContent":"…","links":[{"id":"lnk_about","label":"About Cadence","url":"/about","type":"About","relevant":true}]}
event: step
data: {"id":2,"title":"Pick relevant links","detail":"10 links → 5 relevant","status":"done"}
event: block
data: {"kind":"heading","level":1,"text":"Cadence"}
event: block
data: {"kind":"paragraph","text":"Product analytics that runs inside your warehouse…"}
event: call_log
data: {"id":"call_3","call":"generate_brochure","modelId":"gpt-4o-mini","tokensIn":4312,"tokensOut":1846,"latencyMs":3120,"costUsd":0.0018}
event: done
data: {"brochureId":"brc_01","steps":[...],"callLog":[...]}
```

### 4.6 Dashboard stats

| Method | Path | Purpose | Request | Response | Caller | Stream |
| --- | --- | --- | --- | --- | --- | --- |
| GET | `/api/stats/summary?range=7d` | Four top cards | `range=7d\|30d\|90d` | `{"range":"7d","runs":128,"tokensIn":516000,"tokensOut":1324000,"costUsd":4.54,"avgLatencyMs":3420,"deltas":{"runs":"18.2%","tokens":"12.4%","cost":"8.6%","latency":"9.8%"},"sparkline":{"runs":[9,12,8,15,11,16,22],"tokens":[...],"cost":[...],"latency":[...]}}` | `dashboard-view.tsx` | no |
| GET | `/api/stats/usage?range=30d` | Daily series (`usageSeries` is unused but declared) | `range` | `[{"date":"2026-11-13","runs":9,"tokens":96,"costUsd":0.42,"p50LatencyMs":3120}]` | nothing yet — keep for future/none | no |
| GET | `/api/stats/models?range=7d` | Cost, tokens in/out, latency by day, win rate | `range` | `{"usage":[{"modelId":"gpt-4o-mini","provider":"openai","runs":58,"tokens":612000,"avgLatencyMs":3120,"costUsd":1.42}],"tokens":[{"modelId":"gpt-4o-mini","tokensIn":268000,"tokensOut":344000}],"latency":[{"label":"Nov 13","values":[3180,2720,5410,9120]}],"winRates":[{"modelId":"gpt-4o-mini","wins":54,"runs":58,"winRate":74}]}` | `charts.tsx` (4 charts) | no |
| GET | `/api/stats/insight?range=7d` | "Cheapest vs fastest" card | `range` | `{"cheapestModelId":"llama3.2","fastestModelId":"gemini-2.5-flash","title":"Cheapest vs fastest","body":"…"}` | `dashboard-panels.tsx` | no |
| GET | `/api/leaderboard?range=30d` | Aggregate ranking (see §7) | `range`, optional `metric=win_rate\|elo` | `[{"rank":1,"modelId":"gpt-4o-mini","runs":58,"wins":54,"winRate":74,"elo":1187,"votes":58}]` | **no caller today** — proposed for a future leaderboard | no |

Latency series note: `DashboardLatencyPoint.values` is positional and must match the order of `GET /api/models` exactly, because `charts.tsx` maps `models[index] → values[index]`. Keep model order stable or change the frontend to keyed objects.

---

## 5. Data models

No authentication exists in the UI. `top-bar.tsx` hardcodes initials `MS`. Every page is a single workspace. Build a nullable `user_id`/`workspace_id` from the start so auth can be added later, but do not build login screens for the current UI.

| Entity | Fields | Relationships |
| --- | --- | --- |
| `model` | `id` (PK, slug), `provider` enum(openai/gemini/deepseek/ollama), `provider_label`, `name`, `price_per_1m_input`, `price_per_1m_output`, `context_window`, `enabled` | 1—N `run_response`, `model_usage` (derived) |
| `provider_config` | `provider` (PK), `label`, `enabled`, `base_url`, `api_key_encrypted`, `model_name`, `status` enum, `note`, `last_checked_at` | — |
| `run` | `id` (e.g. `run_01`), `title`, `prompt`, `system_prompt`, `mode` enum(Compare/Judge/Brochure), `status` enum(streaming/done/error), `winner_model_id` FK nullable, `tokens_in`, `tokens_out`, `cost_usd`, `created_at`, `finished_at`, `judge_model_id` nullable, `temperature`, `max_tokens`, `parent_run_id` nullable (for retries), `workspace_id` nullable | 1—N `run_response`, 0—1 `judge_verdict`, N—N `model` via `run_response` |
| `run_response` | `id`, `run_id` FK, `model_id` FK, `content` text, `code_language`, `code_filename`, `code_body`, `status` enum(streaming/done/error), `error`, `latency_ms`, `first_token_ms`, `tokens_in`, `tokens_out`, `cost_usd`, `tokens_per_second`, `created_at`; unique(`run_id`,`model_id`) | N—1 `run`, `model` |
| `judge_verdict` | `id` (e.g. `jdg_...`), `run_id` FK unique, `judge_model_id` FK, `prompt`, `confidence` float 0–1, `duration_ms`, `cost_usd`, `raw_json` text, `winner_model_id` FK, `created_at` | 1—N `judge_score` |
| `judge_score` | `id`, `verdict_id` FK, `model_id` FK, `total` numeric(3,2), `criteria` JSONB (`{"accuracy":8.6,...}`), `strengths` JSONB string[], `weaknesses` JSONB string[], `reasoning` text | N—1 `judge_verdict` |
| `rubric_criterion` | `id` (accuracy/…), `label`, `description`, `default_weight` | used by `judge_verdict` via `rubric` JSON snapshot |
| `template` | `id` (`tpl_*`), `title`, `tags` string[], `system_prompt`, `user_prompt`, `pinned` bool, `usage_count` int, `last_used_at` timestamp nullable, `kind` enum(library/prompt) if you merge the two template types | — |
| `vote` | **Does not exist in the UI.** If you want a real leaderboard: `id`, `run_id` FK, `voter_session` string, `winner_model_id` FK, `loser_model_id` FK nullable, `kind` enum(human/judge), `created_at` | N—1 `run` |
| Derived: `model_aggregate` | `model_id`, `range`, `runs`, `wins`, `win_rate`, `elo`, `tokens_in/out`, `cost_usd`, `avg_latency_ms` | materialized view or query over `run` + `run_response` + `judge_verdict` |

Storage choices that the mocks force:
- `run_response.code` must be a **separate** field, not a markdown fence inside `content`. `ResultCard` only renders a code block from `response.code` (`result-card.tsx`, `{response.code && <CodeBlock .../>}`). If you return fenced markdown, it shows as literal backticks.
- `judge_verdict.raw_json` must be the exact JSON string the judge model returned, pretty-printed. `RawJsonPanel` colours it with a regex tokeniser and prints it verbatim.
- `cost_usd` for a response = `tokens_in/1e6 * price_per_1m_input + tokens_out/1e6 * price_per_1m_output`. This matches the mock: gpt-4o-mini, 412 in / 386 out → `412/1e6*0.15 + 386/1e6*0.6 = 0.0000618 + 0.0002316 = 0.0002934` ≈ `0.00029`. Compute it server-side and store it; do not let the browser guess.
- `HistoryRun.relativeDate` ("2 hours ago") is preformatted in the mock. Send ISO `createdAt` and either format on the server or add a client formatter.

---

## 6. LLM-specific logic in the UI

| Concern | Actual behaviour | Backend consequence |
| --- | --- | --- |
| Model selection | Chip toggles in `arena-composer.tsx`; **minimum 2**, no maximum enforced (4 exist). Selected count shown as `n of 4 models selected`. Judge and Brochure use a single `Select` | Validate `2 <= len(modelIds) <= 4`; return 422 otherwise |
| Blind / anonymous mode | **Not implemented.** `ResultCard` always shows `ModelBadge` with the real name; the winner badge is server-selected (`winnerModelId`). No vote-then-reveal | Do not build. If you want it later, the UI needs new components |
| Pairing / randomness | **Not implemented.** The user picks models explicitly. No random pair, no "battle" | Not needed |
| System prompt | One shared system prompt per run, collapsible, prefilled from `arenaDemo.systemPrompt`. Judge has its own separate system prompt | `system_prompt` per run; judge prompt stored on the verdict or in settings |
| Temperature | Slider `0–2`, step `0.05`, default `0.7`; displayed `toFixed(2)` | Accept float 0–2; clamp per provider |
| Max tokens | Plain text input, digits only, default `"1024"` (string, not number) | Accept int; the UI sends a string today — parse/validate |
| Token estimate | `round(words * 1.35)`, client-side, label `≈ N tokens` | Replace with real `tiktoken` count via a cheap endpoint or compute on submit; the existing `apps/api/app/llm/tokens.py` is the right home |
| Markdown rendering | **None.** `response.response.split("\n\n")` → `<p>` (`result-card.tsx`). Code only via `response.code`. The raw-text approach means: no bold, no lists, no inline code, no tables. Newlines inside a paragraph stay newlines but render collapsed in HTML | Either send plain prose with `\n\n` paragraph breaks (works today) **or** add a markdown renderer to the frontend. Code fences are not parsed |
| Code highlighting | No highlighting library. `code-block.tsx` prints monospace text; only the JSON panel has colour | Send `code.language` + `code.filename` + plain `code` string |
| Errors | Per-model, not per-run. `status: "error"` + `error: string`, rendered in a red panel with a **Retry** button that has no `onClick` | Per-model error shape; `model_error` SSE event keeps the other models running |
| Retries | UI says "retried twice with backoff" inside the mock error string; no retry logic | Implement retry/backoff in the backend; optionally emit `model_retry` events (frontend would need a small addition) |
| Loading states | Whole-grid skeleton (`results-skeleton.tsx`), judge skeleton, dashboard skeleton, blank loading pages in `app/*/loading.tsx`, error boundary in `app/error.tsx` + `app/global-error.tsx` | No API impact; keep first-byte latency low |
| Cancellation | None. No abort button | Optional: `DELETE /api/runs/{id}` or client `AbortController` |
| Provider status | `connected` / `not_configured` / `unreachable` from mocks | `POST /api/providers/{p}/test` must return one of these three exact strings; the UI maps them to dot colours |

Error boundary detail: `apps/web/src/app/error.tsx` and `global-error.tsx` catch render errors, not API errors. You must define an error envelope yourself (§8).

---

## 7. Leaderboard

There are two different "leaderboards". Do not conflate them.

### 7.1 Judge leaderboard (per run) — `src/components/judge/leaderboard.tsx`

| Column | Source | How to compute |
| --- | --- | --- |
| `#` (rank) | sorted by `JudgeScore.total` desc; rank 1 shows a trophy | `rank = index + 1` after sort |
| Model | `ModelBadge` from `model_id` | join `model` |
| Score (bar) | width `total / max * 100` % | `max = highest total in this verdict` |
| Total | `total.toFixed(2)`, `/10` | weighted sum, below |

Header: `{n} answers · weighted total / 10`. Winner row gets a `Winner` badge and highlight ring.

Weighted total formula, **verified against the mock numbers** (`mocks/data.ts` `judgeVerdict.scores`):

```
total = Σ (weight[c] * criteria[c])          # both 0–10, weights are shares
gpt-4o-mini: .4*8.6 + .25*9 + .15*8.2 + .1*7.4 + .1*9.4 = 8.60 ✅
deepseek-chat: .4*9 + .25*7.8 + .15*8.8 + .1*8 + .1*9   = 8.57 ✅
```

Caveat: `judge-config.tsx` shows `{Math.round(activeWeight * 100)}% weight` (default active criteria sum to 0.80 → "80% weight") but the footer claims "weights are normalised". The mock totals are **unnormalised** sums. Decide: either normalise by `Σweight` (0.8 → totals rise ~25%) or keep raw sums and change the footer. The UI displays the number it receives, so the backend owns this decision.

`confidence` (0–1, shown as `86%`) and `durationMs` / `costUsd` are part of the verdict payload.

### 7.2 Aggregate model ranking — `src/components/dashboard/charts.tsx` `WinRateChart`

| Column | Source | How to compute |
| --- | --- | --- |
| Model | `DashboardWinRate.modelId` → name | — |
| Win rate % | `winRate`, x-axis 0–100 | `wins / runs * 100` |
| Bars | best model highlighted in `--highlight`, others `--steel` | the first entry in `dashboardWinRates` is treated as best |
| Tooltip | `"{n}% win rate"` | — |

`dashboardWinRates` mock: gpt-4o-mini 54/58 = 93%, but the mock says 74. So the **mock win rates are not arithmetically consistent** with `wins/runs`. Pick one definition and make the data agree:
- `winRate = wins / appearances * 100` (draws count against you), or
- `winRate = wins / (wins + losses) * 100` (ties excluded).

### 7.3 Elo and votes

- **Elo does not appear anywhere in the UI.** No column, no chart, no type. If you add Elo, nothing renders it until the frontend changes. `GET /api/leaderboard` in §4.6 is a forward-looking proposal only.
- **There are no human votes persisted.** The Arena winner is chosen by "the judge pick" (`arena-view.tsx` header badge) and each `ResultCard` has a local-only Helpful toggle. `HistoryRun.winnerModelId` is optional and set by a judge.
- If you want a real public leaderboard, add `POST /api/runs/{id}/votes` with a blind reveal and compute Elo from `kind=human` votes:
  `R' = R + K * (S - E)`, `E = 1 / (1 + 10^((R_opp - R)/400))`, `K=32`, `S=1` for the winner. Seed new models at 1200. Persist `elo` on the aggregate, not on `model`.

Recommended aggregate response for the current UI (no Elo shown):

```json
[
  {"modelId":"gpt-4o-mini","runs":58,"wins":43,"winRate":74.1,"tokensIn":268000,"tokensOut":344000,"costUsd":1.42,"avgLatencyMs":3120},
  {"modelId":"gemini-2.5-flash","runs":41,"wins":25,"winRate":61.0,"tokensIn":241000,"tokensOut":307000,"costUsd":2.18,"avgLatencyMs":2610}
]
```

---

## 8. Gaps and questions

Gaps in the UI that the backend must work around:

1. **No API layer exists on the frontend.** No `fetch`, no base URL, no env var. You must add something (a small `lib/api.ts` plus, for compare/brochure, an SSE reader built on `fetch` + `ReadableStream`). `EventSource` cannot send POST bodies, so use `fetch` with `text/event-stream`.
2. **Two template models.** `PromptTemplate` (5) and `LibraryTemplate` (9) are unrelated types. Same-ish titles (`SQL performance tune`, `Release notes`) exist in both with different fields. Decide whether they share a table.
3. **No run title in the create request.** `HistoryRun.title` ("Multi-tenant rate limiter") is human-written in the mock. Either derive it from the prompt (first ~40 chars) or add an editable title field (new UI).
4. **`winnerModelId` is required on `HistoryRunDetail` but optional on `HistoryRun`.** Runs without a judge have `undefined`; the detail page then shows "No judge verdict was recorded". Keep it nullable and let the detail page branch.
5. **History detail page ignores its `{id}` for content** (`historyRunDetail` is returned for every id). Fix on the frontend, but the backend must serve independent runs by id.
6. **`/history/[id]` is statically generated.** `generateStaticParams()` over mock runs blocks dynamic ids. Switch to dynamic rendering or `dynamicParams = true`.
7. **Brochure scraping is security-sensitive.** `pageContent` in the mock is a full page of text. You need SSRF protection (block private IPs, `localhost`, metadata endpoints), a timeout, a size cap, and an HTML→text step. The UI accepts any URL string.
8. **API keys in the browser today are fake masks.** `ProviderSetting.apiKeyMasked` is display-only and `defaultValue` is editable text. Never return real keys; return `sk-••••{last4}` and accept new keys via `PUT` only.
9. **`apps/api/app/core/config.py` is empty** and there is no `.env`. Add `pydantic-settings` with `OPENAI_API_KEY`, `GEMINI_API_KEY`, `DEEPSEEK_API_KEY`, `OLLAMA_BASE_URL`, `DATABASE_URL`, `CORS_ORIGINS`, `MAX_CONCURRENCY`.
10. **CORS is already set to exactly `http://localhost:3000`** in `apps/api/app/main.py`. Make it configurable (comma-separated) or add `http://127.0.0.1:3000`.
11. **No error envelope.** The UI only sees per-model `error` strings. Pick a shape, e.g. `{"error":{"code":"provider_timeout","message":"…","retryable":true,"details":{"modelId":"deepseek-chat"}}}` and map 4xx/5xx.
12. **No pagination contract.** `history-view.tsx` paginates locally with `pageSize = 8` and shows `Showing x–y of n`, so `GET /api/runs` should return `items`, `total`, `page`, `pageSize`. Search, model filter, mode filter and sort are all currently client-side; move them to query params or keep loading everything (fine for 12 rows, not for 10k).
13. **`relativeDate` and date filters.** The list shows `relativeDate` and a "Last 30 days" button that does nothing. Add `from`/`to` params and return ISO dates.
14. **Dashboard stat numbers are literals in the component**, not even in `mocks/data.ts`. Whatever the API returns, `dashboard-view.tsx` must be edited to use it.
15. **No cancel/stop control** for a streaming run. Decide if an aborted stream still persists a partial run (`status: "error"` or a new `cancelled` status — the UI only knows 3 statuses, so use `error` with a message).
16. **`pending` brochure step status exists in the type** but the mock only uses `done`/`active`. SSE must send `step` events in order 1→2→3.

Questions to answer before you start coding:

1. **Single-user local app or multi-user?** The UI has no auth and a hardcoded `MS` avatar. If it is local-only, skip auth, use SQLite and a single workspace row.
2. **Which providers are real for the MVP?** `openai` and `gemini` make sense first; `deepseek` needs a key; `ollama` needs a local daemon at `:11434`. The mock marks deepseek `unreachable` and ollama `not_configured`.
3. **Streaming protocol:** SSE over `fetch` (recommended; `EventSource` cannot POST) or WebSocket? One SSE connection per run, multiplexed by `modelId`, or one SSE connection per model? The grid needs all models at once, so multiplexed is simpler for the frontend.
4. **Judge output contract:** force JSON schema (`response_format`) and validate with Pydantic. What happens if the judge returns invalid JSON — retry once, or store an `error` verdict?
5. **Weights normalised or not?** The mock is unnormalised, the footer says normalised (§7.1).
6. **Is `winnerModelId` always set?** It powers the trophy badge and the "judge pick" label on Arena. If a run is not judged, the Arena header should not claim a winner — the backend should return `null`.
7. **Persistence:** SQLite + SQLAlchemy for local, or Postgres now? Any JSONB columns (`criteria`, `tags`, `strengths`) need thought on SQLite.
8. **Cost source:** your own `model` price table (as the Settings → Pricing page implies) or provider-reported usage? The mock uses the table.
9. **Do you need the Brochure feature in the MVP?** It is a third product with scraping, link classification and a second streaming flow. It is the most expensive feature to build and the least central to "compare models".
10. **Elo:** is a public ranking in scope? Nothing renders Elo today.
11. **Titles for runs:** auto-derived from the prompt, or a new title field in the composer?
12. **Duration/timezone:** all mock timestamps are UTC ISO strings; the detail page formats with `timeZone: "UTC"`. Keep UTC everywhere.

---

## 9. Suggested MVP scope (ordered)

Goal: the Arena page really runs, History really persists, and Judge really scores. Everything else can be static a little longer.

| Priority | Endpoint(s) | Why | Frontend files touched |
| --- | --- | --- | --- |
| 1 | `GET /health` (exists) + `.env` config + DB init | Boot check | `apps/api/app/main.py`, `core/config.py` |
| 2 | `GET /api/models`, `GET /api/settings` | Every page needs the catalog; the composer needs defaults | `arena-view.tsx`, `arena-composer.tsx`, `defaults-section.tsx` |
| 3 | `POST /api/runs/compare` (SSE) + `GET /api/runs/{id}` | The core feature: prompt → 2–4 streamed answers → saved run | `arena-composer.tsx`, new `lib/api.ts` + SSE reader, new `ArenaRun` client state |
| 4 | `GET /api/runs` (list, filters, pagination), `GET /api/runs/recent` | History + Dashboard recent runs | `history-view.tsx`, `history/[id]/page.tsx`, `dashboard-panels.tsx` |
| 5 | `POST /api/runs/{id}/judge` + `GET /api/runs/{id}/judge` | Judge page end-to-end; also sets `winnerModelId` for Arena/History | `judge-view.tsx`, `history/[id]/page.tsx` |
| 6 | `POST /api/runs/{id}/retry/{modelId}` (SSE) | The Retry button already exists and is dead | `result-card.tsx` |
| 7 | `DELETE /api/runs/{id}`, `POST /api/runs/bulk-delete` | History delete is already visible | `history-view.tsx`, `history/[id]/page.tsx` |
| 8 | `GET /api/stats/summary`, `GET /api/stats/models`, `GET /api/stats/insight` | Dashboard becomes real instead of literals | `dashboard-view.tsx`, `charts.tsx`, `dashboard-panels.tsx` |
| 9 | `GET/POST/PATCH/DELETE /api/templates`, `POST /{id}/duplicate` | Template CRUD persists | `templates-view.tsx`, `template-dialog.tsx` |
| 10 | `GET /api/providers`, `PUT /api/providers/{p}`, `POST /api/providers/{p}/test`, `PATCH /api/settings` | Settings save and key verification | `providers-section.tsx`, `settings-view.tsx` |
| 11 | `POST /api/brochures` (SSE), `GET /api/brochures/{id}` | Third feature; scraping + 3-step chain | `brochure-url-bar.tsx`, `brochure-panel.tsx` |
| 12 | `GET /api/runs/export`, `DELETE /api/history`, `POST /api/settings/reset` | Buttons that exist and toast today | `history-view.tsx`, `danger-section.tsx` |

Minimum viable cut: **items 1–5 + 7**. That gives a working comparison, real history, and a real judge. Add 6 and 8 next. Brochure (11) last.

Implementation notes for the FastAPI side, given what already exists:
- `apps/api/app/main.py` currently has CORS + `/health` only. The router files `routers/compare.py`, `llm/providers.py`, `llm/streaming.py`, `llm/judge.py`, `llm/tokens.py` are all **empty placeholders** — they are the intended homes, not existing logic.
- `openai` SDK is installed and can act as an OpenAI-compatible client for DeepSeek and Ollama; Gemini needs either its own SDK or Google's OpenAI-compatible endpoint. `openai>=3.60.0` is the only LLM dependency present.
- Use `fastapi.responses.StreamingResponse` with `media_type="text/event-stream"` and explicit `event:`/`data:` framing (plus a heartbeat comment every ~15 s to keep proxies alive). Flush per event, and finish every stream with a terminal `run_done` or `model_error` so the UI never stays "Streaming".
- Run models concurrently with `asyncio.gather` / `TaskGroup` and push into one queue; do not serialise the fan-out or the side-by-side effect disappears.
- Persist the run **before** streaming starts (`status=streaming`) and update it at the end, so a mid-stream disconnect leaves a recoverable row.
