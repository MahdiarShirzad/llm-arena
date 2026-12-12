# Frontend Analysis — LLM Arena (for FastAPI backend)

## 1. Tech Stack

- Framework: Next.js 16.4.6 (App Router), React 19.3.0 — `apps/web/package.json`, `next.config.ts`
- Router: Next.js App Router (file-based routes under `apps/web/src/app`)
- State management: none external (React local state / component props); no Redux/Zustand/Context for data
- Data fetching: none — UI-only build, all data from `apps/web/src/mocks/data.ts`
- UI libs: Tailwind CSS v4 (`@tailwindcss/turbopack`), shadcn/ui (Radix primitives), lucide-react icons, recharts, sonner toasts, next-themes
- Build: Turborepo + Turbopack (`turbo dev/build/lint`)
- Package manager: pnpm 12.5.1 (workspace)
- Env vars: none currently used. No `process.env` references in `apps/web/src`.

## 2. Pages & User Flows

Routes (from `apps/web/src/app`):
- `/` — Arena page (`page.tsx` → `ArenaView`)
- `/judge` — Judge page
- `/brochure` — Brochure page
- `/templates` — Templates page
- `/history` — History list
- `/history/[id]` — Run detail
- `/dashboard` — Dashboard
- `/settings` — Settings

### Arena flow
1. User enters prompt + optional system prompt in `ArenaComposer` (models from mock `models`, templates from `promptTemplates`, defaults from `arenaDemo`).
2. Selects model ids (`selectedModelIds`).
3. Runs comparison → `ResultsGrid` renders one `ModelResponse` per model with streaming/done/error status + metrics + optional code snippet.
4. `ArenaSummary` shows fastest/cheapest/most-tokens.
5. Winner indicated (`winnerModelId`).

### Judge flow
1. Config criteria weights (`judgeCriteria`), select source answers (`judgeSourceAnswers`), pick judge model.
2. Run judge → `JudgeVerdict` with scores per model, winner, confidence, duration, cost, raw JSON.
3. Leaderboard (`leaderboard.tsx`) shows ranking; criteria radar.

### Brochure flow
URL input → 3 chained steps (BrochureStep) → output blocks; call log entries with per-model metrics.

### Templates
Searchable library (`libraryTemplates`), create/edit dialog, delete.

### History
Filterable run list (`historyRuns`); detail page reuses `ModelResponse[]`.

### Dashboard
Usage series, latency, token distribution, win rates, insights.

### Settings
Providers (status), defaults, pricing, appearance, danger zone.

## 3. Mock Data

All mock data lives in `apps/web/src/mocks/data.ts`. Key mock exports and shapes:

- `models: Model[]` (id, provider, providerLabel, name, pricePer1mInput, pricePer1mOutput, contextWindow) → backend `/models`
- `arenaDemo: ArenaDemo` (id, prompt, systemPrompt, selectedModelIds, winnerModelId, responses: ModelResponse[]) → run execution endpoint
- `arenaSummary` → computed client-side from responses
- `promptTemplates: PromptTemplate[]` (id, title, description, category, prompt, tags) → templates CRUD
- `judgeCriteria`, `judgeSourceAnswers`, `judgeVerdict: JudgeVerdict` → judge run endpoint
- `brochureDemo: BrochureDemo` → brochure generation endpoint
- `libraryTemplates: LibraryTemplate[]` → templates CRUD
- `historyRuns: HistoryRun[]`, `historyRunDetail: HistoryRunDetail` → history endpoints
- `usageSeries`, `modelUsage`, `dashboard*` → analytics endpoints
- `providerSettings`, `settingsDefaults` → settings endpoints

No `setTimeout` fake streaming found in grep results beyond incidental; data is static arrays. No localStorage usage found (theme only via next-themes).

## 4. Required API Endpoints

| Method | Path | Purpose | Request body | Response body | Caller |
|--------|------|---------|--------------|---------------|--------|
| GET | /models | List available models | — | `Model[]` | arena-composer, settings |
| POST | /runs | Create comparison run (streaming) | `{prompt, systemPrompt?, modelIds[], temperature?}` | SSE: ModelResponse chunks + final | arena-view, results-grid |
| GET | /runs | List history runs | query: mode, limit, offset | `HistoryRun[]` | history-view |
| GET | /runs/{id} | Run detail | — | `HistoryRunDetail` | history/[id]/page |
| DELETE | /runs/{id} | Delete run | — | 204 | history |
| POST | /judge | Run judge on answers | `{prompt, judgeModelId, answers: JudgeSourceAnswer[], rubric: JudgeRubricWeight[]}` | `JudgeVerdict` (maybe streaming) | judge-view |
| GET | /leaderboard | Leaderboard | — | `DashboardWinRate[]`-like | judge/leaderboard |
| POST | /brochure | Generate brochure | `{url, tone, modelIds[]}` | SSE steps + blocks | brochure-view |
| GET | /templates | List templates | — | `PromptTemplate[]`/`LibraryTemplate[]` | templates-view |
| POST | /templates | Create template | `PromptTemplate` | created | template-dialog |
| PUT | /templates/{id} | Update | partial | updated | template-dialog |
| DELETE | /templates/{id} | Delete | — | 204 | delete-template-dialog |
| GET | /dashboard/summary | Dashboard data | query: range | `{sparkline, latency, tokens, winRates, insight, usageSeries, modelUsage}` | dashboard-view |
| GET | /settings/providers | Provider status | — | `ProviderSetting[]` | providers-section |
| PUT | /settings/providers/{provider} | Update provider key | `{apiKey}` | `ProviderSetting` | providers-section |
| GET | /settings/defaults | Defaults | — | `SettingsDefaults` | defaults-section |
| PUT | /settings/defaults | Update defaults | partial | updated | defaults-section |

Streaming: `/runs` (SSE — typing effect; status streaming/done/error) and `/brochure` (SSE steps). Judge may stream progress.

## 5. Data Models

Entities:
- **Model**: id, provider, providerLabel, name, pricePer1mInput, pricePer1mOutput, contextWindow
- **Run**: id, title, prompt, systemPrompt, mode (Compare/Judge/Brochure), modelIds[], winnerModelId?, createdAt, status
- **ModelResponse**: runId, modelId, response, metrics (latencyMs, tokensIn, tokensOut, costUsd, tokensPerSecond), status, error?, code?
- **Vote**: runId, winnerModelId, createdAt (for leaderboard)
- **JudgeVerdict**: id, judgeModelId, prompt, rubric[], scores[], winnerModelId, confidence, durationMs, costUsd, rawJson
- **JudgeScore**: modelId, total, criteria (record), strengths[], weaknesses[], reasoning
- **Template**: id, title, description, category, prompt, tags[]
- **Brochure**: id, url, tone, steps[], blocks[], callLog[]
- **ProviderSetting**: provider, status, apiKey? (masked), models[]
- **SettingsDefaults**: defaultModelIds[], temperature, systemPrompt, etc.
- **Usage aggregates**: derived from runs (per day/model)

Auth: UI shows no login/signup; no auth expected for MVP. Settings provider keys imply per-user or global config — decide.

## 6. LLM-Specific Logic

- Model selection: `ArenaComposer` receives `models[]` + `defaultModelIds[]`; user picks subset.
- Anonymous/blind mode: no explicit blind mode in mock data; model names shown in results (`ModelResponse.modelId` + `models`). No hiding until vote implemented.
- Random pairing: none in frontend.
- System prompts: `systemPrompt` field in `ArenaDemo`, passed to composer; stored per run.
- Parameters: only systemPrompt + prompt visible; temperature not in UI types. Defaults in `SettingsDefaults` (need read full type).
- Markdown/code rendering: `ResultCard` renders response text + optional `ResponseCodeSample` (language, filename, code) via `CodeBlock`.
- Errors/retries: `RunStatus="error"` with `error` string; mock shows "Stream ended before first token (upstream 503). Retried twice."
- Streaming cursor component (`StreamingCursor`) indicates typing.

## 7. Leaderboard

Columns from `DashboardWinRate`: modelId, wins, runs, winRate (0–100). Dashboard also shows cheapest/fastest insights. Judge leaderboard (`leaderboard.tsx`) uses JudgeScore totals. Compute: wins = count of runs where model is winnerModelId; runs = count of runs including model; winRate = wins/runs*100. Elo not in UI; only win rate. (No Elo column.)

## 8. Gaps & Questions

- No auth in UI; decide if multi-user.
- Base URL/API config: none; need env var (e.g. `NEXT_PUBLIC_API_URL`).
- CORS: backend must allow frontend origin.
- Pagination: history/dashboard expected? No pagination UI; but likely needed for scale.
- Error format: UI expects `error` string on ModelResponse; define standard error JSON.
- Temperature/top-p/max tokens: not exposed in UI; backend defaults.
- Whether runs persist or ephemeral.
- Streaming protocol: SSE vs WebSocket; UI renders incremental response text.
- Provider key storage (server-side vs client).
- Anonymous/blind voting: not implemented in UI; decide if needed.
- Elo: UI only shows win rate, not Elo; compute optional.

## 9. Suggested MVP Scope (priority order)

1. GET /models
2. POST /runs (SSE streaming) + GET /runs + GET /runs/{id}
3. POST /judge
4. GET /leaderboard
5. GET/POST/PUT/DELETE /templates
6. POST /brochure (SSE)
7. GET /dashboard/summary
8. Settings endpoints (providers, defaults)
9. DELETE /runs
