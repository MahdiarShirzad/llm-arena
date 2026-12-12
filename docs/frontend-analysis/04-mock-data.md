# 04 — Mock data

One file holds every dataset: `apps/web/src/mocks/data.ts` (1291 lines). Header comment: *"Mock data for the UI-only build of LLM Arena. Nothing here talks to a network; later tasks render from these shapes."* (`:1-4`).

Inline constants outside this file are listed in §4.22.

---

## 4.1 `models` — 4 items

`mocks/data.ts:20-57`. Type `Model`. Used by every page.

First 2 items verbatim:

```ts
  {
    id: "gpt-4o-mini",
    provider: "openai",
    providerLabel: "OpenAI",
    name: "gpt-4o-mini",
    pricePer1mInput: 0.15,
    pricePer1mOutput: 0.6,
    contextWindow: 128_000,
  },
  {
    id: "gemini-2.5-flash",
    provider: "gemini",
    providerLabel: "Gemini",
    name: "gemini-2.5-flash",
    pricePer1mInput: 0.3,
    pricePer1mOutput: 2.5,
    contextWindow: 1_000_000,
  },
```

| id | provider | input $/1M | output $/1M | context |
|---|---|---|---|---|
| `gpt-4o-mini` | openai | 0.15 | 0.60 | 128 000 |
| `gemini-2.5-flash` | gemini | 0.30 | 2.50 | 1 000 000 |
| `deepseek-chat` | deepseek | 0.27 | 1.10 | 64 000 |
| `llama3.2` | ollama | 0 | 0 | 128 000 |

Formats: `id` kebab-case model slug; prices are decimal USD floats; context integer. No `currency`, no `updatedAt`, no `enabled`.

UI use: Arena chips + tokens; Judge model select + badges; Brochure model select; History model dots/filter; Dashboard chart series colours and legend; Settings pricing rows and default-model chips.

## 4.2 `promptTemplates` — 5 items

`mocks/data.ts:97-148`. Type `PromptTemplate`. Used only by `ArenaComposer`'s "Use template" menu (`arena-composer.tsx:157-181`).

First 2 verbatim:

```ts
  {
    id: "tpl_architecture_review",
    title: "Architecture review",
    description:
      "Pressure-test a design doc and surface the failure modes before implementation.",
    category: "Engineering",
    prompt:
      "Review this system design as a skeptical staff engineer. List the three most likely failure modes at 10x current traffic, the trade-offs you would revisit, and the smallest experiment that would de-risk the launch. Design: {{design}}",
    tags: ["review", "scaling"],
  },
  {
    id: "tpl_explain_senior",
    title: "Explain to a senior peer",
    description:
      "Get a precise explanation that assumes engineering maturity but no domain expertise.",
    category: "Engineering",
    prompt:
      "Explain {{topic}} to a staff engineer who has never worked in this domain. Use one concrete analogy, then the precise mechanism, then the two most common misconceptions. No marketing language.",
    tags: ["explanation", "onboarding"],
  },
```

Full set: `tpl_architecture_review` (Engineering), `tpl_explain_senior` (Engineering), `tpl_sql_tune` (Data), `tpl_release_notes` (Product), `tpl_judge_winner` (Evaluation).

Fields: `id` = `tpl_<snake_case>`; `category` ∈ {Engineering, Data, Product, Evaluation}; `prompt` uses `{{variable}}` placeholders; placeholders are **not** filled by any UI (selecting a template writes the raw string into the prompt box).

## 4.3 `usageSeries` — 14 items (UNUSED)

`mocks/data.ts:160-175`. Type `UsagePoint`. Not imported anywhere (grep import check: only `data.ts` declares it).

First 2 verbatim:

```ts
  { date: "2026-11-13", runs: 9, tokens: 96, costUsd: 0.42, p50LatencyMs: 3120 },
  { date: "2026-11-14", runs: 12, tokens: 134, costUsd: 0.58, p50LatencyMs: 3040 },
```

14 consecutive days `2026-11-13 … 2026-11-26`; `runs` 4–22; `tokens` is **thousands** (41–241); `costUsd` 0.19–1.03; `p50LatencyMs` 2610–3580.

## 4.4 `modelUsage` — 4 items

`mocks/data.ts:186-219`. Used by Dashboard `CostPerModelChart` (`charts.tsx:119-129`) and `InsightCard` (`dashboard-panels.tsx:98-108`).

First 2 verbatim:

```ts
  {
    modelId: "gpt-4o-mini",
    provider: "openai",
    runs: 58,
    tokens: 612_000,
    avgLatencyMs: 3120,
    costUsd: 1.42,
  },
  {
    modelId: "gemini-2.5-flash",
    provider: "gemini",
    runs: 41,
    tokens: 548_000,
    avgLatencyMs: 2610,
    costUsd: 2.18,
  },
```

Ranges: runs 17–58; tokens 296 000–612 000; avgLatency 2610–8940 ms; cost 0–2.18 USD.

## 4.5 `arenaDemo` — 1 run, 3 responses

`mocks/data.ts:238-305`. Used by `/` and (as `historyRunDetail`) by `/history/[id]`.

```ts
export const arenaDemo: ArenaDemo = {
  id: "run_01",
  prompt:
    "Design a rate limiter for a multi-tenant API with burst traffic. It has to survive a Redis failover and stay fair across tenants.",
  systemPrompt:
    "You are a staff platform engineer. Answer in short paragraphs, then one small code snippet. Prefer concrete trade-offs over generic advice.",
  selectedModelIds: ["gpt-4o-mini", "gemini-2.5-flash", "deepseek-chat"],
  winnerModelId: "gpt-4o-mini",
```

Responses (field by field):

| # | modelId | status | response | error | code | latencyMs | tokensIn | tokensOut | costUsd | tok/s |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `gpt-4o-mini` | `done` | 3 paragraphs | — | TS `rate-limit.ts` (10 lines) | 2840 | 412 | 386 | 0.00029 | 71.4 |
| 2 | `gemini-2.5-flash` | `streaming` | 3 paragraphs, last one cut mid-sentence ("…so clients can back off") | — | — | 2310 | 405 | 512 | 0.0014 | 68.2 |
| 3 | `deepseek-chat` | `error` | `""` | `"Stream ended before the first token (upstream 503). The request was retried twice with backoff."` | — | 30000 | 398 | 0 | 0 | 0 |

The winner is `gpt-4o-mini`, which is *not* the fastest (gemini) nor the cheapest? It is the cheapest by cost (0.00029). Fastest shown in summary is gemini 2.31 s.

## 4.6 `arenaSummary` — 3 items

`mocks/data.ts:307-326`. Hardcoded strings, not derived from `arenaDemo.responses`.

```ts
  {
    id: "fastest",
    label: "Fastest",
    value: "2.31s",
    hint: "gemini-2.5-flash · first token",
  },
  {
    id: "cheapest",
    label: "Cheapest",
    value: "$0.00029",
    hint: "gpt-4o-mini · 386 output tokens",
  },
```

Third: `{ id: "tokens", label: "Most tokens", value: "512", hint: "gemini-2.5-flash · output" }`.

## 4.7 `judgeCriteria` — 5 items

`mocks/data.ts:343-374`. Default weights sum to **1.00**.

```ts
  {
    id: "accuracy",
    label: "Accuracy",
    description: "Correct claims, no confident errors.",
    defaultWeight: 0.4,
  },
  {
    id: "clarity",
    label: "Clarity",
    description: "Easy to follow on one read.",
    defaultWeight: 0.25,
  },
```

Others: conciseness 0.15, creativity 0.1, safety 0.1.

## 4.8 `judgeSourceAnswers` — 4 items

`mocks/data.ts:383-412`. One answer per model, all `included: true`.

```ts
  {
    modelId: "gpt-4o-mini",
    tokenCount: 386,
    included: true,
    answer:
      "Use a token bucket per tenant and route, refilled lazily from the elapsed timestamp so idle tenants cost nothing. Keep burst capacity separate from the steady refill rate, and make the read-refill-decrement step atomic with a single Lua script.",
  },
  {
    modelId: "gemini-2.5-flash",
    tokenCount: 512,
    included: true,
    answer:
      "Two tiers keeps the failure modes small: a coarse limiter at the gateway per tenant, then a per-route limiter in the service. Store bucket state in Redis with a TTL of the refill window so abandoned tenants expire on their own.",
  },
```

`deepseek-chat` 471 tok and `llama3.2` 358 tok follow. Note these answers are different text from `arenaDemo.responses` and include `llama3.2`, which is not in `arenaDemo.selectedModelIds`.

## 4.9 `judgeVerdict` — 1 verdict, 4 scores

`mocks/data.ts:444-591`.

```ts
  id: "jdg_01HZXQ4M8K",
  judgeModelId: "gemini-2.5-flash",
  prompt:
    "Design a rate limiter for a multi-tenant API with burst traffic. It has to survive a Redis failover and stay fair across tenants.",
  confidence: 0.86,
  durationMs: 3120,
  costUsd: 0.00184,
  winnerModelId: "gpt-4o-mini",
```

Rubric (`:449-455`): accuracy 0.4, clarity 0.25, conciseness 0.15, creativity 0.1, safety 0.1.

First score verbatim (`:456-476`):

```ts
    {
      modelId: "gpt-4o-mini",
      total: 8.6,
      criteria: {
        accuracy: 8.6,
        clarity: 9,
        conciseness: 8.2,
        creativity: 7.4,
        safety: 9.4,
      },
      strengths: [
        "Atomic refill is the correct primitive for burst traffic.",
        "Separates burst capacity from the steady rate, which is the part teams usually get wrong.",
        "Names the concrete mechanism (single Lua script) instead of hand-waving.",
      ],
      weaknesses: [
        "Does not address what happens when Redis is unavailable during failover.",
        "No mention of fairness between routes of the same tenant.",
      ],
      reasoning:
        "The answer states the design in the order an implementer needs it: bucket key, lazy refill, then atomicity. Its trade-off between burst size and refill rate is the detail that separates a working limiter from a naive one. It loses marks only for skipping the failover behaviour the prompt explicitly asked about.",
    },
```

All four scores:

| modelId | total | accuracy | clarity | conciseness | creativity | safety | strengths | weaknesses |
|---|---|---|---|---|---|---|---|---|
| gpt-4o-mini | 8.60 | 8.6 | 9.0 | 8.2 | 7.4 | 9.4 | 3 | 2 |
| deepseek-chat | 8.57 | 9.0 | 7.8 | 8.8 | 8.0 | 9.0 | 3 | 2 |
| gemini-2.5-flash | 8.55 | 8.2 | 9.4 | 7.6 | 8.6 | 9.2 | 2 | 2 |
| llama3.2 | 7.32 | 6.8 | 7.2 | 8.4 | 6.6 | 8.8 | 2 | 3 |

`rawJson` (`:568-591`) is a **string** containing a different JSON shape from `JudgeVerdict`:

```json
{
  "verdict_id": "jdg_01HZXQ4M8K",
  "judge_model": "gemini-2.5-flash",
  "prompt_id": "run_01",
  "rubric": { "accuracy": 0.4, "clarity": 0.25, "conciseness": 0.15, "creativity": 0.1, "safety": 0.1 },
  "scores": [
    { "model": "gpt-4o-mini", "total": 8.6, "criteria": { ... }, "flags": ["missing_failover_policy"] },
    ...
  ],
  "winner": "gpt-4o-mini",
  "confidence": 0.86,
  "reasoning": "Correct primitive, stated in implementation order, with the burst/refill split made explicit.",
  "usage": { "input_tokens": 1841, "output_tokens": 612, "cost_usd": 0.00184 }
}
```

Keys `verdict_id`, `judge_model`, `prompt_id`, `model`, `flags`, `winner`, `usage` exist **only** inside this string; the typed object uses `id`, `judgeModelId`, `modelId`, `winnerModelId`, and has no usage field.

## 4.10 `brochureDemo` — 1 demo

`mocks/data.ts:648-810`.

Top-level: `url: "https://cadencehq.com"`, `tone: "Professional"`, `modelId: "gemini-2.5-flash"`, `pageTitle: "Cadence — product analytics for engineering teams"`, `pageContent` = one 130-word paragraph, `steps` 3, `links` 10, `blocks` 8, `callLog` 3.

Steps (`:658-676`):

```ts
  steps: [
    { id: 1, title: "Scrape page", detail: "landing page · 812 tokens", status: "done" },
    { id: 2, title: "Pick relevant links", detail: "10 links → 5 relevant", status: "done" },
    { id: 3, title: "Write brochure", detail: "streaming · 1,846 tokens", status: "active" },
  ],
```

First 2 links (`:678-692`):

```ts
  links: [
    { id: "lnk_about", label: "About Cadence", url: "/about", type: "About", relevant: true },
    { id: "lnk_pricing", label: "Pricing", url: "/pricing", type: "Pricing", relevant: true },
```

Remaining links: warehouse (Product, relevant), careers (Careers, relevant), customers (Product, relevant), blog (Blog, false), changelog (Product, false), docs BigQuery (Docs, false), security (Docs, false), press kit (About, false). Exactly 5 relevant.

First 2 blocks (`:720-728`):

```ts
  blocks: [
    { kind: "heading", level: 1, text: "Cadence" },
    {
      kind: "paragraph",
      text: "Product analytics that runs inside your warehouse. Define a metric once and every dashboard, alert and pull request reads from the same definition.",
    },
```

Full block sequence: h1 "Cadence"; paragraph; h2 "What it does"; 4-item list; callout "Per seat pricing with unlimited events. A 14-day trial needs no credit card."; h2 "Who it is for"; 3-item list; paragraph ("Remote-first across 11 countries…"). 8 blocks total.

First 2 call-log rows (`:790-810`):

```ts
  callLog: [
    { id: "call_1", call: "fetch_page_content", modelId: "gemini-2.5-flash", tokensIn: 142, tokensOut: 812, latencyMs: 1240, costUsd: 0.0024 },
    { id: "call_2", call: "select_relevant_links", modelId: "gemini-2.5-flash", tokensIn: 2860, tokensOut: 486, latencyMs: 980, costUsd: 0.0021 },
```

Third: `call_3` `generate_brochure`, `gpt-4o-mini`, 4312 in, 1846 out, 3120 ms, 0.0018.

Inconsistency: step 1 detail says the page scrape is 812 tokens, while `call_1` records 812 **output** tokens and 142 input.

## 4.11 `libraryTemplates` — 9 items

`mocks/data.ts:831-932`. Used by `/templates`.

First 2 verbatim:

```ts
  {
    id: "tpl_ticket_triage",
    title: "Ticket triage",
    tags: ["Analysis", "Support"],
    systemPrompt:
      "You are a support lead triaging an inbound ticket queue. Classify each ticket by product area, urgency and churn signal, then propose the shortest reply that resolves it. Never promise a fix you cannot verify.",
    userPrompt:
      "Triage these tickets and rank them by churn risk:\n{{tickets}}",
    lastUsed: "2 hours ago",
    usageCount: 148,
    pinned: true,
  },
  {
    id: "tpl_sql_tune",
    title: "SQL performance tune",
    tags: ["Coding", "Postgres"],
    systemPrompt:
      "You are a database performance engineer. Read the query and its EXPLAIN plan, identify the dominant cost, propose one index or rewrite, and state what could regress.",
    userPrompt: "Query:\n{{query}}\n\nPlan:\n{{plan}}",
    lastUsed: "yesterday",
    usageCount: 96,
    pinned: true,
  },
```

| id | title | tags | lastUsed | usage | pinned |
|---|---|---|---|---|---|
| tpl_ticket_triage | Ticket triage | Analysis, Support | 2 hours ago | 148 | true |
| tpl_sql_tune | SQL performance tune | Coding, Postgres | yesterday | 96 | true |
| tpl_release_notes | Release notes | Writing, Launch | 3 days ago | 64 | false |
| tpl_exec_summary | Executive summary | Summarization, Product | 4 days ago | 57 | false |
| tpl_code_review | Skeptical code review | Coding, Review | 1 week ago | 212 | true |
| tpl_doc_translate | Docs localisation | Translation, Docs | 1 week ago | 41 | false |
| tpl_incident_timeline | Incident timeline | Summarization, SRE | 2 weeks ago | 23 | false |
| tpl_ab_test_readout | A/B test readout | Analysis, Growth | 2 weeks ago | 18 | false |
| tpl_changelog_copy | Changelog to tweet | Writing, Marketing | 3 weeks ago | 12 | false |

Formats: `id` = `tpl_<snake>`; tags free strings (filter chips use only the 5 `TemplateFilterTag` values, so "Support", "Launch", "Review", "SRE", "Growth" are unreachable by filter); `lastUsed` human relative string; `usageCount` int.

`tpl_sql_tune` and `tpl_release_notes` **reuse ids** from `promptTemplates` with different content. A backend must keep the two libraries separate.

## 4.12 `historyRuns` — 12 items

`mocks/data.ts:951-1117`. Used by `/history` and Dashboard "Recent runs" (first 5).

First 2 verbatim:

```ts
  {
    id: "run_01",
    title: "Multi-tenant rate limiter",
    prompt: "Design a rate limiter for a multi-tenant API with burst traffic. It has to survive a Redis failover.",
    mode: "Compare",
    modelIds: ["gpt-4o-mini", "gemini-2.5-flash", "deepseek-chat", "llama3.2"],
    winnerModelId: "gpt-4o-mini",
    tokensIn: 1841,
    tokensOut: 1727,
    costUsd: 0.00232,
    createdAt: "2026-11-26T09:42:00Z",
    relativeDate: "2 hours ago",
    status: "done",
  },
  {
    id: "run_07",
    title: "Judge: rate limiter answers",
    prompt: "Score the rate limiter answers on a weighted rubric and name a winner.",
    mode: "Judge",
    modelIds: ["gpt-4o-mini", "gemini-2.5-flash", "deepseek-chat", "llama3.2"],
    winnerModelId: "gpt-4o-mini",
    tokensIn: 4210,
    tokensOut: 912,
    costUsd: 0.00184,
    createdAt: "2026-11-26T09:47:00Z",
    relativeDate: "2 hours ago",
    status: "done",
  },
```

Array order (not chronological; sorted only by the UI): run_01, run_07, run_02, run_08, run_03, run_04, run_09, run_05, run_10, run_06, run_11, run_12.

| id | mode | status | winner | tokens in/out | cost | createdAt |
|---|---|---|---|---|---|---|
| run_01 | Compare | done | gpt-4o-mini | 1841 / 1727 | 0.00232 | 2026-11-26T09:42Z |
| run_07 | Judge | done | gpt-4o-mini | 4210 / 912 | 0.00184 | 2026-11-26T09:47Z |
| run_02 | Compare | streaming | gemini-2.5-flash | 385 / 2085 | 0.00297 | 2026-11-25T16:08Z |
| run_08 | Brochure | done | — | 7314 / 3144 | 0.0063 | 2026-11-25T11:20Z |
| run_03 | Compare | done | deepseek-chat | 4693 / 2331 | 0.00446 | 2026-11-24T11:26Z |
| run_04 | Compare | error | — | 1073 / 1265 | 0.00202 | 2026-11-22T18:54Z |
| run_09 | Judge | done | gemini-2.5-flash | 2980 / 744 | 0.00141 | 2026-11-22T19:02Z |
| run_05 | Compare | done | gemini-2.5-flash | 3755 / 1717 | 0.00271 | 2026-11-21T08:15Z |
| run_10 | Brochure | done | — | 5120 / 2210 | 0.0041 | 2026-11-20T15:40Z |
| run_06 | Compare | error | gpt-4o-mini | 1411 / 2300 | 0.0027 | 2026-11-19T14:33Z |
| run_11 | Compare | done | gpt-4o-mini | 2104 / 1300 | 0.00184 | 2026-11-18T10:02Z |
| run_12 | Compare | done | deepseek-chat | 1620 / 980 | 0.00061 | 2026-11-17T07:47Z |

Formats: `id` = `run_<2 digits>`; `createdAt` ISO-8601 UTC with `Z`; `relativeDate` human string; `costUsd` float; `winnerModelId` absent for Brochure and error runs.

Two runs have `status: "error"` but also a `winnerModelId` (run_06). `run_02` is `streaming` forever — nothing advances it.

## 4.13 `historyRunDetail` — 1 detail

`mocks/data.ts:1130-1139`. Every `/history/[id]` renders this object regardless of id.

```ts
export const historyRunDetail: HistoryRunDetail = {
  id: arenaDemo.id,
  title: "Multi-tenant rate limiter",
  prompt: arenaDemo.prompt,
  systemPrompt: arenaDemo.systemPrompt,
  mode: "Compare",
  createdAt: "2026-11-26T09:42:00Z",
  winnerModelId: arenaDemo.winnerModelId,
  responses: arenaDemo.responses,
};
```

## 4.14 `dashboardSparkline` — 1 object, 4 arrays of 7

`mocks/data.ts:1150-1155`.

```ts
export const dashboardSparkline: DashboardSparkline = {
  runs: [9, 12, 8, 15, 11, 16, 22],
  tokens: [96, 134, 88, 172, 121, 179, 241],
  cost: [0.42, 0.58, 0.36, 0.74, 0.51, 0.77, 1.03],
  latency: [3120, 3040, 3260, 2980, 2870, 2690, 2610],
};
```

Used only as `StatCard sparkline` points; mini chart normalises min/max itself (`stat-card.tsx:31-60`).

## 4.15 `dashboardLatencySeries` — 8 points × 4 values

`mocks/data.ts:1164-1173`.

```ts
  { label: "Nov 13", values: [3180, 2720, 5410, 9120] },
  { label: "Nov 15", values: [3260, 2790, 5620, 9310] },
```

Values are **positional**: index 0 = gpt-4o-mini, 1 = gemini, 2 = deepseek, 3 = llama (`charts.tsx:181-193` maps `models[index]`). Labels skip days (13, 15, 17, 19, 21, 23, 25, 26). Units ms.

## 4.16 `dashboardModelTokens` — 4 items

`mocks/data.ts:1181-1186`.

```ts
  { modelId: "gpt-4o-mini", tokensIn: 268_000, tokensOut: 344_000 },
  { modelId: "gemini-2.5-flash", tokensIn: 241_000, tokensOut: 307_000 },
```

Plus deepseek 152 000 / 232 000 and llama 121 000 / 175 000. Chart converts to thousands with `Math.round(v/1000)`.

## 4.17 `dashboardWinRates` — 4 items

`mocks/data.ts:1196-1201`.

```ts
  { modelId: "gpt-4o-mini", wins: 54, runs: 58, winRate: 74 },
  { modelId: "gemini-2.5-flash", wins: 27, runs: 41, winRate: 61 },
```

Plus deepseek 11/22/48 and llama 4/17/23. `winRate` is a stored 0–100 number; it is **not** computed from `wins/runs` (54/58 = 93.1, shown 74).

## 4.18 `dashboardInsight` — 1 object

`mocks/data.ts:1210-1215`.

```ts
export const dashboardInsight: DashboardInsight = {
  cheapestModelId: "llama3.2",
  fastestModelId: "gemini-2.5-flash",
  title: "Cheapest vs fastest",
  body: "llama3.2 is free to run locally but takes three times as long to first token. gemini-2.5-flash is the fastest paid model at $0.30 per 1M input tokens, and it wins 6 of 10 runs — the best cost per accepted answer in this workspace.",
};
```

Body claims "wins 6 of 10" while `dashboardWinRates` says 27/41 (65.9%) and the chart shows 61%.

## 4.19 `providerSettings` — 4 items

`mocks/data.ts:1231-1272`.

First 2 verbatim:

```ts
  {
    provider: "openai",
    label: "OpenAI",
    enabled: true,
    baseUrl: "https://api.openai.com/v1",
    apiKeyMasked: "sk-••••••••••••4f2a",
    modelName: "gpt-4o-mini",
    status: "connected",
    note: "Key verified 3 minutes ago",
  },
  {
    provider: "gemini",
    label: "Gemini",
    enabled: true,
    baseUrl: "https://generativelanguage.googleapis.com/v1beta",
    apiKeyMasked: "AIza••••••••••7c1",
    modelName: "gemini-2.5-flash",
    status: "connected",
    note: "1M context window available",
  },
```

| provider | enabled | baseUrl | key masked | status | note |
|---|---|---|---|---|---|
| openai | true | `https://api.openai.com/v1` | `sk-••••••••••••4f2a` | connected | Key verified 3 minutes ago |
| gemini | true | `https://generativelanguage.googleapis.com/v1beta` | `AIza••••••••••7c1` | connected | 1M context window available |
| deepseek | true | `https://api.deepseek.com` | `sk-••••••••••••9b3e` | unreachable | Last attempt timed out after 10s |
| ollama | false | `http://localhost:11434` | `null` | not_configured | No API key needed — runs on this machine |

Key masking: prefix `sk-`/`AIza` + 12 or 8 bullets + last 4 hex chars.

## 4.20 `settingsDefaults` — 1 object

`mocks/data.ts:1281-1289`.

```ts
export const settingsDefaults: SettingsDefaults = {
  systemPrompt:
    "You are a staff platform engineer. Answer in short paragraphs, then one small code snippet. Prefer concrete trade-offs over generic advice.",
  temperature: 0.7,
  maxTokens: "1024",
  modelIds: ["gpt-4o-mini", "gemini-2.5-flash", "deepseek-chat"],
};
```

Matches the Arena composer defaults, except the composer hardcodes them (`arena-composer.tsx:48-49`) instead of reading this object.

## 4.21 Inline data outside `mocks/data.ts`

| Constant | File:line | Value |
|---|---|---|
| `defaultSystemPrompt` (judge) | `judge/judge-view.tsx:22-23` | `"You are a strict evaluator for a model arena. Score each answer independently against the rubric, penalise confident errors harder than missing detail, and return JSON only."` |
| Initial judge weights | `judge/judge-config.tsx:44-51` | `{accuracy:0.4, clarity:0.25, conciseness:0.15, creativity:0.1, safety:0.1}` |
| `defaultActiveCriteria` | `judge/judge-view.tsx:52` | `["accuracy","clarity","conciseness"]` |
| `tones` | `brochure/brochure-url-bar.tsx:17` | `["Professional","Humorous"]` |
| `ranges` | `dashboard/dashboard-view.tsx:29-33` | `7d`, `30d`, `90d` |
| `sortOptions` | `history/history-view.tsx:49` | `Newest`, `Oldest`, `Cost`, `Tokens` |
| `modeOptions` | `history/history-view.tsx:52-57` | `all`, `Compare`, `Judge`, `Brochure` |
| `filters` | `templates/templates-view.tsx:29-36` | `All` + 5 tag names |
| `sections` | `settings/settings-view.tsx:21-27` | providers, defaults, pricing, appearance, danger |
| `statusMeta` | `settings/providers-section.tsx:29-33` | connected/not_configured/unreachable labels |
| `statusLabel` (runs) | `shared/status-pill.tsx:5-9` | Streaming / Done / Error |
| `statusLabel` (steps) | `brochure/step-stepper.tsx:6-10` | Done / In progress / Pending |
| `providerLabel` | `shared/model-badge.tsx:12-17` | OpenAI / Gemini / DeepSeek / Ollama |
| `previewStates` | `arena/arena-states-preview.tsx:17-20`, `judge/judge-states.tsx:17-20` | empty, loading |
| `options` | `brochure/brochure-states.tsx:53-…`, `history/history-states.tsx:45-…`, `dashboard/dashboard-states.tsx:11-…` | state previews |
| Dashboard stat strings | `dashboard/dashboard-view.tsx:100-139` | `"128"`, `"1.84M"`, `"$4.54"`, `"3.42s"` |

## 4.22 Every fake async / simulated behaviour, exact code

### Judge (1600 ms)

`components/judge/judge-view.tsx:25-33`:

```ts
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!running) {
      return;
    }
    const timer = window.setTimeout(() => setRunning(false), 1600);
    return () => window.clearTimeout(timer);
  }, [running]);
```

Trigger: `onRun={() => setRunning(true)}` (`:53`).

### Brochure generate (1500 ms)

`components/brochure/brochure-url-bar.tsx:39-41`:

```ts
  function generate() {
    setGenerating(true);
    window.setTimeout(() => setGenerating(false), 1500);
  }
```

### Brochure regenerate (1400 ms)

`components/brochure/brochure-panel.tsx:151-154`:

```ts
  function regenerate() {
    setRegenerating(true);
    window.setTimeout(() => setRegenerating(false), 1400);
  }
```

### Provider test connection (1400 ms)

`components/settings/providers-section.tsx:50-53`:

```ts
  function testConnection() {
    setTesting(true);
    window.setTimeout(() => setTesting(false), 1400);
  }
```

### Dashboard refresh (1200 ms)

`components/dashboard/dashboard-view.tsx:40-46`:

```ts
  useEffect(() => {
    if (!loading) {
      return;
    }
    const timer = window.setTimeout(() => setLoading(false), 1200);
    return () => window.clearTimeout(timer);
  }, [loading]);
```

### Copy feedback (1600 ms) × 2

`components/shared/result-card.tsx:162-170`:

```ts
  function copyResponse() {
    const text =
      response.status === "error" ? (response.error ?? "") : response.response;
    void navigator.clipboard.writeText(text).then(() => {
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1600);
    });
  }
```

`components/brochure/brochure-panel.tsx:132-138`:

```ts
  function copy() {
    void navigator.clipboard.writeText(blocksToMarkdown(blocks)).then(() => {
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1600);
    });
  }
```

### Random id generation

`components/templates/templates-view.tsx:39-41`:

```ts
function newId() {
  return `tpl_${Math.random().toString(36).slice(2, 9)}`;
}
```

### Theme persistence (the only storage)

`lib/theme-script.ts:7`:

```ts
export const themeInitScript = `(function(){try{var t=localStorage.getItem("theme");if(t!=="light"&&t!=="dark")t="dark";var d=document.documentElement;d.classList.remove("light","dark");d.classList.add(t);d.style.colorScheme=t}catch(e){}})()`;
```

`components/layout/theme-provider.tsx:8-19` sets `attribute="class"`, `defaultTheme="dark"`, `enableSystem={false}`, `disableTransitionOnChange`, `scriptProps={{type:"application/json"}}`.

### Fake "streaming"

No chunking, no interval, no timers. `arenaDemo.responses[1].status = "streaming"` is a static value (`data.ts:282`), and the UI only reacts to the status string: blinking cursor in `result-card.tsx:125-133`, pulsing dot in `status-pill.tsx:15`, pulsing dot + "streaming" footer in `brochure-panel.tsx:246-258`.

### Toast-only actions

`settings/settings-view.tsx:43-46` (`"Settings saved"`), `settings/danger-section.tsx:149` (`"Run history cleared"`), `:157` (`"Settings reset to defaults"`).
