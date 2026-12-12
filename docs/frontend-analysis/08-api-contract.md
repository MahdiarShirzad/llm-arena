# 08 — API contract

Derived only from what the UI reads. No endpoint exists in the code today except `GET /health` (`apps/api/app/main.py:12-14`). Every "caller" below is the component that currently reads the mock; **all callers must be rewritten** to fetch, because no `fetch` exists in `apps/web/src`.

## 1. Conventions

| Topic | Decision (suggested) |
|---|---|
| Base path | `/api` (keep `GET /health` at root) |
| Base URL in frontend | new env `NEXT_PUBLIC_API_BASE_URL`, default `http://localhost:8000` — **does not exist yet** |
| IDs | `run_01`, `jdg_01HZXQ4M8K`, `tpl_ticket_triage`, `lnk_about`, `call_1` (strings, opaque to the UI) |
| Timestamps | ISO-8601 UTC with `Z`, e.g. `2026-11-26T09:42:00Z` |
| Money | USD as a JSON number (float), e.g. `0.00232` |
| Latency | integer milliseconds |
| Tokens | integers |
| `tokensPerSecond` | number, one decimal when displayed |
| Enums | `status: "streaming" \| "done" \| "error"`; `mode: "Compare" \| "Judge" \| "Brochure"`; `provider: "openai" \| "gemini" \| "deepseek" \| "ollama"`; `tone: "Professional" \| "Humorous"`; `brochure step status: "done" \| "active" \| "pending"`; `provider status: "connected" \| "not_configured" \| "unreachable"` |
| Unknown fields | Frontend ignores extras; extra fields are safe |

## 2. Endpoint table

`S` = streaming (SSE). All request bodies are JSON unless stated.

| # | Method | Path | Purpose | Request JSON | Response JSON (realistic, complete for the shape) | Caller (file:line) | Replaces mock | S |
|---|---|---|---|---|---|---|---|---|
| 1 | GET | `/health` | liveness | — | `{"status":"ok"}` | none | — | no |
| 2 | GET | `/api/models` | model catalogue + prices | — | `[{"id":"gpt-4o-mini","provider":"openai","providerLabel":"OpenAI","name":"gpt-4o-mini","pricePer1mInput":0.15,"pricePer1mOutput":0.6,"contextWindow":128000}]` (4 items) | `arena-view.tsx:9`, `judge-view.tsx:35`, `brochure-view.tsx:8`, `history-view.tsx:343`, `charts.tsx:18`, `providers-section.tsx:191`, `defaults-section.tsx:14` | `models` (`data.ts:20`) | no |
| 3 | GET | `/api/settings` | workspace defaults | — | `{"systemPrompt":"You are a staff platform engineer. Answer in short paragraphs, then one small code snippet. Prefer concrete trade-offs over generic advice.","temperature":0.7,"maxTokens":"1024","modelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat"]}` | `defaults-section.tsx:20-23` | `settingsDefaults` (`data.ts:1281`) | no |
| 4 | PUT | `/api/settings` | save defaults | same shape as #3 | same shape as #3 | `settings-view.tsx:43-46` (Save) | `settingsDefaults` | no |
| 5 | POST | `/api/settings/reset` | reset defaults/pricing/appearance | `{}` | `{"reset":true}` | `danger-section.tsx:151-158` | — | no |
| 6 | GET | `/api/providers` | provider config, keys masked | — | `[{"provider":"openai","label":"OpenAI","enabled":true,"baseUrl":"https://api.openai.com/v1","apiKeyMasked":"sk-••••••••••••4f2a","modelName":"gpt-4o-mini","status":"connected","note":"Key verified 3 minutes ago"}]` (4 items) | `providers-section.tsx:29-33`, `:191` | `providerSettings` (`data.ts:1231`) | no |
| 7 | PATCH | `/api/providers/{provider}` | update enable/baseUrl/model/key | `{"enabled":true,"baseUrl":"https://api.openai.com/v1","modelName":"gpt-4o-mini","apiKey":"sk-live-…"}` | `{"provider":"openai","label":"OpenAI","enabled":true,"baseUrl":"https://api.openai.com/v1","apiKeyMasked":"sk-••••••••••••4f2a","modelName":"gpt-4o-mini","status":"connected","note":"Key saved"}` | `providers-section.tsx:79-145` | `providerSettings` | no |
| 8 | POST | `/api/providers/{provider}/test` | test credentials | `{}` | `{"provider":"openai","status":"connected","latencyMs":184,"checkedAt":"2026-11-26T09:40:00Z","message":"Key verified just now"}` | `providers-section.tsx:50-53` | fake 1400 ms | no |
| 9 | PUT | `/api/models/{id}/pricing` | edit price per 1M | `{"pricePer1mInput":0.15,"pricePer1mOutput":0.6}` | `{"id":"gpt-4o-mini","pricePer1mInput":0.15,"pricePer1mOutput":0.6}` | `pricing-section.tsx:34-49` | `models` prices | no |
| 10 | GET | `/api/prompt-templates` | Arena template dropdown (5) | — | `[{"id":"tpl_architecture_review","title":"Architecture review","description":"Pressure-test a design doc and surface the failure modes before implementation.","category":"Engineering","prompt":"Review this system design as a skeptical staff engineer. … Design: {{design}}","tags":["review","scaling"]}]` | `arena-composer.tsx:157-181` | `promptTemplates` (`data.ts:97`) | no |
| 11 | GET | `/api/templates` | template library, filter/sort | query, see §4 | `{"items":[{"id":"tpl_ticket_triage","title":"Ticket triage","tags":["Analysis","Support"],"systemPrompt":"You are a support lead triaging an inbound ticket queue. …","userPrompt":"Triage these tickets and rank them by churn risk:\n{{tickets}}","lastUsed":"2 hours ago","usageCount":148,"pinned":true}],"total":9,"page":1,"pageSize":50}` | `templates-view.tsx:44`, `:76-81` | `libraryTemplates` (`data.ts:831`) | no |
| 12 | POST | `/api/templates` | create | `{"title":"Incident timeline","tags":["Summarization","SRE"],"systemPrompt":"Turn a raw incident channel into a timeline…","userPrompt":"Build the timeline from this channel log:\n{{log}}"}` | full `LibraryTemplate` with generated id, `lastUsed":"never"`, `usageCount":0`, `pinned":false` | `templates-view.tsx:116-130` | `libraryTemplates` | no |
| 13 | PUT | `/api/templates/{id}` | edit / pin | same fields as #12 (all optional) | full `LibraryTemplate` | `templates-view.tsx:108-115`, `:84-91` | `libraryTemplates` | no |
| 14 | POST | `/api/templates/{id}/duplicate` | copy | `{}` | full new `LibraryTemplate` titled "<title> copy" | `templates-view.tsx:93-106` | `libraryTemplates` | no |
| 15 | DELETE | `/api/templates/{id}` | delete | — | `{"deleted":true,"id":"tpl_release_notes"}` | `templates-view.tsx:277-290` | `libraryTemplates` | no |
| 16 | POST | `/api/runs/compare` | run one prompt on N models | `{"prompt":"Design a rate limiter …","systemPrompt":"You are a staff platform engineer. …","modelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat"],"temperature":0.7,"maxTokens":1024,"autoJudge":true}` | SSE, §3.1 | `arena-composer.tsx:74` (submit, currently blocked), results `arena-view.tsx:40-45` | `arenaDemo`, `arenaSummary` | **yes** |
| 17 | GET | `/api/runs/{id}/stream` | SSE variant if you split create/stream | — | same events as §3.1 | same as #16 | `arenaDemo` | **yes** |
| 18 | POST | `/api/runs/{id}/models/{modelId}/retry` | retry one model | `{"temperature":0.7,"maxTokens":1024}` | SSE: `model_started`, `token*`, `model_done`/`model_error` | `result-card.tsx:106-114` (Retry, no handler) | `arenaDemo.responses[*]` | **yes** |
| 19 | GET | `/api/runs` | history list | query, §4 | `{"items":[{"id":"run_01","title":"Multi-tenant rate limiter","prompt":"Design a rate limiter for a multi-tenant API with burst traffic. It has to survive a Redis failover.","mode":"Compare","modelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat","llama3.2"],"winnerModelId":"gpt-4o-mini","tokensIn":1841,"tokensOut":1727,"costUsd":0.00232,"createdAt":"2026-11-26T09:42:00Z","relativeDate":"2 hours ago","status":"done"}],"total":12,"page":1,"pageSize":8}` | `history-view.tsx:65`, `:359-360` | `historyRuns` (`data.ts:951`) | no |
| 20 | GET | `/api/runs/{id}` | run detail | — | `{"id":"run_01","title":"Multi-tenant rate limiter","prompt":"Design a rate limiter …","systemPrompt":"You are a staff platform engineer. …","mode":"Compare","createdAt":"2026-11-26T09:42:00Z","winnerModelId":"gpt-4o-mini","responses":[{"modelId":"gpt-4o-mini","response":"Use a token bucket per tenant and route, …","metrics":{"latencyMs":2840,"tokensIn":412,"tokensOut":386,"costUsd":0.00029,"tokensPerSecond":71.4},"status":"done","code":{"language":"typescript","filename":"rate-limit.ts","code":"const { allowed, remaining } = await redis.eval(…)"}}],"judge":{…JudgeVerdict…}}` | `history/[id]/page.tsx:72` | `historyRunDetail` (`data.ts:1130`) | no |
| 21 | DELETE | `/api/runs/{id}` | delete one run | — | `{"deleted":true,"id":"run_01"}` | `history/[id]/page.tsx:141-150` (no handler) | `historyRuns` | no |
| 22 | DELETE | `/api/runs` | bulk delete / clear history | `{"ids":["run_02","run_04"]}` or `{"all":true}` | `{"deleted":2}` | `history-view.tsx:133-136`, `danger-section.tsx:149` | `historyRuns` | no |
| 23 | GET | `/api/runs/export` | export filtered runs | `format=json\|csv` | `{"format":"json","count":12,"items":[…HistoryRun…]}` or `text/csv` body | `history-view.tsx:165-179` (no handler) | `historyRuns` | no |
| 24 | POST | `/api/runs/{id}/feedback` | helpful vote | `{"modelId":"gpt-4o-mini","helpful":true}` | `{"ok":true}` | `result-card.tsx:261-280` (local only) | — | no |
| 25 | GET | `/api/runs/{id}/answers` | judge source answers | — | `{"runId":"run_01","answers":[{"modelId":"gpt-4o-mini","answer":"Use a token bucket per tenant and route, …","tokenCount":386,"included":true}]}` | `judge-view.tsx:56` | `judgeSourceAnswers` (`data.ts:383`) | no |
| 26 | POST | `/api/judge` | score included answers | `{"runId":"run_01","judgeModelId":"gemini-2.5-flash","systemPrompt":"You are a strict evaluator …","criteria":["accuracy","clarity","conciseness"],"weights":{"accuracy":0.4,"clarity":0.25,"conciseness":0.15,"creativity":0.1,"safety":0.1},"includedModelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat","llama3.2"]}` | §3.2 | `judge-view.tsx:53` | `judgeVerdict` (`data.ts:444`) | no |
| 27 | GET | `/api/judge/{verdictId}` | load a saved verdict | — | §3.2 | `judge-view.tsx:34-41` | `judgeVerdict` | no |
| 28 | POST | `/api/brochures` | scrape + write brochure | `{"url":"https://cadencehq.com","tone":"Professional","modelId":"gemini-2.5-flash"}` | SSE, §3.3 | `brochure-url-bar.tsx:46-49` | `brochureDemo` (`data.ts:648`) | **yes** |
| 29 | GET | `/api/brochures/{id}` | load brochure | — | §3.4 | `brochure-view.tsx:12-37` | `brochureDemo` | no |
| 30 | POST | `/api/brochures/{id}/regenerate` | rewrite with selected links | `{"links":["lnk_about","lnk_pricing","lnk_warehouse"],"tone":"Professional","modelId":"gemini-2.5-flash"}` | SSE: `step`, `block*`, `call_log`, `done` | `brochure-panel.tsx:151-154` | `brochureDemo.blocks` | **yes** |
| 31 | GET | `/api/dashboard` | dashboard metrics | `range=7d\|30d\|90d` | §3.5 | `dashboard-view.tsx:40-46`, `charts.tsx:18-24` | `dashboardSparkline`, `dashboardLatencySeries`, `dashboardModelTokens`, `dashboardWinRates`, `dashboardInsight`, `modelUsage`, `usageSeries` | no |
| 32 | GET | `/api/dashboard/recent-runs` | 5 most recent runs | `limit=5` | `{"items":[{"id":"run_01","title":"Multi-tenant rate limiter","mode":"Compare","relativeDate":"2 hours ago","tokensIn":1841,"tokensOut":1727,"costUsd":0.00232}]}` | `dashboard-panels.tsx:28` | `historyRuns.slice(0,5)` | no |

32 rows: `/health` plus 31 endpoints under `/api` (rows 16/17 are two shapes of the same stream, and 19/32 both list runs).

## 3. Detailed payloads

### 3.1 `POST /api/runs/compare` — SSE

Request:

```json
{
  "prompt": "Design a rate limiter for a multi-tenant API with burst traffic. It has to survive a Redis failover and stay fair across tenants.",
  "systemPrompt": "You are a staff platform engineer. Answer in short paragraphs, then one small code snippet. Prefer concrete trade-offs over generic advice.",
  "modelIds": ["gpt-4o-mini", "gemini-2.5-flash", "deepseek-chat"],
  "temperature": 0.7,
  "maxTokens": 1024,
  "autoJudge": true
}
```

Validation the UI implies: `modelIds.length >= 2` (`arena-composer.tsx:60`), `0 <= temperature <= 2` (`:269-271`), `maxTokens` integer > 0 (input strips non-digits, `:288-290`), prompt non-empty (not enforced in UI — enforce server-side), `modelIds` ⊆ enabled models.

Response headers: `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `X-Accel-Buffering: no`.

Events (see 07 §7.3 for the table). Example stream:

```
event: run_started
data: {"runId":"run_01","createdAt":"2026-11-26T09:42:00Z","modelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat"],"winnerModelId":null}

event: model_started
data: {"modelId":"gpt-4o-mini","status":"streaming"}

event: token
data: {"modelId":"gpt-4o-mini","delta":"Use a token bucket per tenant and route, refilled lazily from the elapsed timestamp so idle tenants cost nothing.\n\n"}

event: token
data: {"modelId":"gpt-4o-mini","delta":"Keep burst capacity separate from the steady refill rate. A tenant gets 60 requests a minute and a burst of 20.\n\nThe read-refill-decrement step has to be atomic. One Lua script gives you that."}

event: model_done
data: {"modelId":"gpt-4o-mini","status":"done","metrics":{"latencyMs":2840,"tokensIn":412,"tokensOut":386,"costUsd":0.00029,"tokensPerSecond":135.9},"code":{"language":"typescript","filename":"rate-limit.ts","code":"const { allowed, remaining } = await redis.eval(\n  TOKEN_BUCKET_LUA,\n  1,\n  `bucket:${tenantId}:${route}`,\n  capacity, refillPerSecond, Date.now()\n);"}}

event: model_error
data: {"modelId":"deepseek-chat","status":"error","error":"Stream ended before the first token (upstream 503). The request was retried twice with backoff.","metrics":{"latencyMs":30000,"tokensIn":398,"tokensOut":0,"costUsd":0,"tokensPerSecond":0}}

event: run_done
data: {"runId":"run_01","winnerModelId":"gpt-4o-mini","summary":[{"id":"fastest","label":"Fastest","value":"2.31s","hint":"gemini-2.5-flash · first token"},{"id":"cheapest","label":"Cheapest","value":"$0.00029","hint":"gpt-4o-mini · 386 output tokens"},{"id":"tokens","label":"Most tokens","value":"512","hint":"gemini-2.5-flash · output"}]}
```

Save the run before emitting `run_done` so `/history/{runId}` works immediately.

### 3.2 `GET /api/runs/{id}` (detail) and `JudgeVerdict`

```json
{
  "id": "run_01",
  "title": "Multi-tenant rate limiter",
  "prompt": "Design a rate limiter for a multi-tenant API with burst traffic. It has to survive a Redis failover and stay fair across tenants.",
  "systemPrompt": "You are a staff platform engineer. Answer in short paragraphs, then one small code snippet. Prefer concrete trade-offs over generic advice.",
  "mode": "Compare",
  "createdAt": "2026-11-26T09:42:00Z",
  "winnerModelId": "gpt-4o-mini",
  "responses": [
    {
      "modelId": "gpt-4o-mini",
      "response": "Use a token bucket per tenant and route, refilled lazily from the elapsed timestamp instead of a cron job, so idle tenants cost nothing.\n\nKeep burst capacity separate from the steady refill rate. A tenant gets 60 requests a minute and a burst of 20; a noisy neighbour can drain its own bucket without touching anyone else's.\n\nThe read-refill-decrement step has to be atomic. One Lua script gives you that without a distributed lock, and it keeps the hot path to a single Redis round trip.",
      "metrics": { "latencyMs": 2840, "tokensIn": 412, "tokensOut": 386, "costUsd": 0.00029, "tokensPerSecond": 135.9 },
      "status": "done",
      "code": {
        "language": "typescript",
        "filename": "rate-limit.ts",
        "code": "const { allowed, remaining } = await redis.eval(\n  TOKEN_BUCKET_LUA,\n  1,\n  `bucket:${tenantId}:${route}`,\n  capacity, refillPerSecond, Date.now(),\n);\n\nif (!allowed) {\n  reply.header(\"Retry-After\", Math.ceil((1 - remaining) / refillPerSecond));\n  return reply.code(429).send({ error: \"rate_limited\" });\n}"
      }
    },
    {
      "modelId": "gemini-2.5-flash",
      "response": "Two tiers keeps the failure modes small: a coarse limiter at the gateway per tenant, then a per-route limiter inside the service that owns the resource.\n\nStore bucket state in Redis with a TTL equal to the refill window so abandoned tenants expire on their own. On failover, fail open for paid plans and closed for free ones — the blast radius is a billing conversation rather than an outage.",
      "metrics": { "latencyMs": 2310, "tokensIn": 405, "tokensOut": 512, "costUsd": 0.0014, "tokensPerSecond": 221.6 },
      "status": "done"
    },
    {
      "modelId": "deepseek-chat",
      "response": "",
      "metrics": { "latencyMs": 30000, "tokensIn": 398, "tokensOut": 0, "costUsd": 0, "tokensPerSecond": 0 },
      "status": "error",
      "error": "Stream ended before the first token (upstream 503). The request was retried twice with backoff."
    }
  ],
  "judge": {
    "id": "jdg_01HZXQ4M8K",
    "judgeModelId": "gemini-2.5-flash",
    "prompt": "Design a rate limiter for a multi-tenant API with burst traffic. It has to survive a Redis failover and stay fair across tenants.",
    "rubric": [
      { "criterionId": "accuracy", "label": "Accuracy", "weight": 0.4 },
      { "criterionId": "clarity", "label": "Clarity", "weight": 0.25 },
      { "criterionId": "conciseness", "label": "Conciseness", "weight": 0.15 },
      { "criterionId": "creativity", "label": "Creativity", "weight": 0.1 },
      { "criterionId": "safety", "label": "Safety", "weight": 0.1 }
    ],
    "winnerModelId": "gpt-4o-mini",
    "confidence": 0.86,
    "durationMs": 3120,
    "costUsd": 0.00208,
    "scores": [
      {
        "modelId": "gpt-4o-mini",
        "total": 8.6,
        "criteria": { "accuracy": 8.6, "clarity": 9.0, "conciseness": 8.2, "creativity": 7.4, "safety": 9.4 },
        "strengths": ["Atomic refill is the correct primitive for burst traffic.", "Separates burst capacity from the steady rate, which is the part teams usually get wrong.", "Names the concrete mechanism (single Lua script) instead of hand-waving."],
        "weaknesses": ["Does not address what happens when Redis is unavailable during failover.", "No mention of fairness between routes of the same tenant."],
        "reasoning": "The answer states the design in the order an implementer needs it: bucket key, lazy refill, then atomicity. Its trade-off between burst size and refill rate is the detail that separates a working limiter from a naive one."
      },
      {
        "modelId": "gemini-2.5-flash",
        "total": 8.55,
        "criteria": { "accuracy": 8.2, "clarity": 9.4, "conciseness": 7.6, "creativity": 8.6, "safety": 9.2 },
        "strengths": ["The two-tier gateway/service split is easy to reason about and to operate."],
        "weaknesses": ["Twice as many words as the winner for the same core design."],
        "reasoning": "The clearest read of the four and the best structure for a design review."
      }
    ],
    "rawJson": "{\n  \"verdict_id\": \"jdg_01HZXQ4M8K\",\n  \"judge_model\": \"gemini-2.5-flash\",\n  \"prompt_id\": \"run_01\",\n  \"winner\": \"gpt-4o-mini\",\n  \"confidence\": 0.86\n}"
  }
}
```

The detail page tolerates `judge: null` and shows "No judge verdict was recorded for this run." (`history/[id]/page.tsx:264-268`).

`POST /api/judge` returns the same `judge` object (no `run` wrapper). Request/response coupling: `scores` must be sorted descending by `total` **or not** — both the leaderboard and the card list sort themselves (`leaderboard.tsx:35`, `judge-view.tsx:41`), so server order does not matter. `rawJson` must be the model's raw text as a string.

### 3.3 `POST /api/brochures` — SSE

Request:

```json
{ "url": "https://cadencehq.com", "tone": "Professional", "modelId": "gemini-2.5-flash" }
```

Stream (see 07 §7.4):

```
event: step
data: {"stepId":1,"status":"active"}

event: page
data: {"pageTitle":"Cadence — product analytics for engineering teams","pageContent":"Cadence turns product events into answers engineers can act on. …","wordCount":128}

event: step
data: {"stepId":1,"status":"done"}

event: links
data: {"links":[{"id":"lnk_about","label":"About Cadence","url":"/about","type":"About","relevant":true},{"id":"lnk_pricing","label":"Pricing","url":"/pricing","type":"Pricing","relevant":true},{"id":"lnk_blog","label":"Blog: metrics that survive a reorg","url":"/blog/metrics-reorg","type":"Blog","relevant":false}]}

event: block
data: {"index":0,"block":{"kind":"heading","level":1,"text":"Cadence"}}

event: block
data: {"index":1,"block":{"kind":"paragraph","text":"Product analytics that runs inside your warehouse. Define a metric once and every dashboard, alert and pull request reads from the same definition."}}

event: block
data: {"index":4,"block":{"kind":"callout","text":"Per seat pricing with unlimited events. A 14-day trial needs no credit card."}}

event: call_log
data: {"entry":{"id":"call_1","call":"fetch_page_content","modelId":"gemini-2.5-flash","tokensIn":142,"tokensOut":812,"latencyMs":1240,"costUsd":0.0024}}

event: done
data: {"brochureId":"brc_01","url":"https://cadencehq.com","tone":"Professional","modelId":"gemini-2.5-flash","blocks":8,"totalCostUsd":0.0063,"totalLatencyMs":5340}
```

Block index is optional for rendering (the client appends), but required if you send `block_delta`.

### 3.4 `GET /api/brochures/{id}`

```json
{
  "id": "brc_01",
  "url": "https://cadencehq.com",
  "tone": "Professional",
  "modelId": "gemini-2.5-flash",
  "pageTitle": "Cadence — product analytics for engineering teams",
  "pageContent": "Cadence turns product events into answers engineers can act on. Connect your warehouse, define a metric once, and every dashboard, alert and PR comment reads from the same definition.",
  "steps": [
    { "id": 1, "title": "Scrape page", "detail": "landing page · 812 tokens", "status": "done" },
    { "id": 2, "title": "Pick relevant links", "detail": "10 links → 5 relevant", "status": "done" },
    { "id": 3, "title": "Write brochure", "detail": "streaming · 1,846 tokens", "status": "done" }
  ],
  "links": [
    { "id": "lnk_about", "label": "About Cadence", "url": "/about", "type": "About", "relevant": true },
    { "id": "lnk_pricing", "label": "Pricing", "url": "/pricing", "type": "Pricing", "relevant": true }
  ],
  "blocks": [
    { "kind": "heading", "level": 1, "text": "Cadence" },
    { "kind": "paragraph", "text": "Product analytics that runs inside your warehouse. Define a metric once and every dashboard, alert and pull request reads from the same definition." },
    { "kind": "heading", "level": 2, "text": "What it does" },
    { "kind": "list", "items": ["Connects to Snowflake, BigQuery and Postgres with read-only credentials.", "Keeps computation in your warehouse — raw events never leave it."] },
    { "kind": "callout", "text": "Per seat pricing with unlimited events. A 14-day trial needs no credit card." }
  ],
  "callLog": [
    { "id": "call_1", "call": "fetch_page_content", "modelId": "gemini-2.5-flash", "tokensIn": 142, "tokensOut": 812, "latencyMs": 1240, "costUsd": 0.0024 }
  ]
}
```

`tone` must be exactly `"Professional"` or `"Humorous"` — it is rendered as a label (`brochure-panel.tsx:167`).

### 3.5 `GET /api/dashboard?range=7d`

```json
{
  "range": "7d",
  "generatedAt": "2026-11-26T10:00:00Z",
  "stats": {
    "totalRuns": 128,
    "runsDelta": { "value": "18.2%", "direction": "up", "tone": "positive" },
    "totalTokens": "1.84M",
    "outputShare": "72%",
    "tokensDelta": { "value": "12.4%", "direction": "up", "tone": "neutral" },
    "totalCostUsd": 4.54,
    "budgetUsd": 12.0,
    "costDelta": { "value": "8.6%", "direction": "up", "tone": "negative" },
    "avgLatencyMs": 3420,
    "fastestModelId": "gemini-2.5-flash",
    "latencyDelta": { "value": "9.8%", "direction": "down", "tone": "positive" }
  },
  "sparkline": {
    "runs": [9, 12, 8, 15, 11, 16, 22],
    "tokens": [96, 134, 88, 172, 121, 179, 241],
    "cost": [0.42, 0.58, 0.36, 0.74, 0.51, 0.77, 1.03],
    "latency": [3120, 3040, 3260, 2980, 2870, 2690, 2610]
  },
  "modelUsage": [
    { "modelId": "gpt-4o-mini", "provider": "openai", "runs": 58, "tokens": 612000, "avgLatencyMs": 3120, "costUsd": 1.42 },
    { "modelId": "gemini-2.5-flash", "provider": "gemini", "runs": 41, "tokens": 548000, "avgLatencyMs": 2610, "costUsd": 2.18 }
  ],
  "latencySeries": [
    { "label": "Nov 13", "values": [3180, 2720, 5410, 9120] },
    { "label": "Nov 26", "values": [2610, 2310, 4620, 8210] }
  ],
  "modelTokens": [
    { "modelId": "gpt-4o-mini", "tokensIn": 268000, "tokensOut": 344000 }
  ],
  "winRates": [
    { "modelId": "gpt-4o-mini", "wins": 54, "runs": 58, "winRate": 74 }
  ],
  "insight": {
    "cheapestModelId": "llama3.2",
    "fastestModelId": "gemini-2.5-flash",
    "title": "Cheapest vs fastest",
    "body": "llama3.2 is free to run locally but takes three times as long to first token."
  }
}
```

Hard constraint: `latencySeries.values` is **positional against the `models` array order** (`charts.tsx:180-186`). Either keep global model order stable and document it, or change the frontend. The safest API is to add `modelIds` to each point and let the client key by id — a frontend change.

The dashboard endpoint can be split (`/api/dashboard/stats`, `/charts`, `/insight`), but the page renders in one pass, so one payload is simpler.

## 4. Pagination, filtering, sorting

### History — `GET /api/runs`

| Param | Type | Default | Behaviour |
|---|---|---|---|
| `q` | string | — | case-insensitive substring over `title + " " + prompt` |
| `mode` | `Compare\|Judge\|Brochure` | all | exact match |
| `model` | repeatable string | — | keep run if **any** listed model is in `modelIds` |
| `sort` | `newest\|oldest\|cost\|tokens` | `newest` | cost/tokens descending |
| `page` | int ≥ 1 | 1 | page size 8 (frontend constant `pageSize = 8`) |
| `pageSize` | int | 8 | max 100 |

Response envelope used in §2: `{ items, total, page, pageSize }`. The UI computes `Showing start–end of total` (`history-view.tsx:360`), so `total` must be the **filtered** total.

The date filter button "Last 30 days" has no handler (`:260-264`). If you add `from`/`to`, the frontend must be changed.

### Templates — `GET /api/templates`

| Param | Default | Behaviour |
|---|---|---|
| `q` | — | title, systemPrompt, userPrompt, tags |
| `tag` | — | `tags.includes(tag)` |
| `sort` | `pinned` | pinned first, then `usageCount` desc |

The mock library has 9 items; the UI has no pagination, so return all (`pageSize=50`).

### Prompt templates — `GET /api/prompt-templates`

No params needed. 5 items. Separate collection from the library.

### Dashboard — `GET /api/dashboard`

`range` ∈ `7d | 30d | 90d`, default `7d`. The UI sends only the range (`dashboard-view.tsx:37`).

### Brochure answers / judge sources

No pagination; 4 items in the mock.

## 5. Error shape

Use one envelope for every non-2xx:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Pick at least two models.",
    "field": "modelIds",
    "requestId": "req_01HZXQ4M8K"
  }
}
```

| Status | When | `code` values |
|---|---|---|
| 400 | malformed JSON / bad enum | `bad_request` |
| 404 | unknown run, template, brochure, verdict | `not_found` |
| 409 | duplicate template title (if enforced) | `conflict` |
| 422 | validation (models < 2, temperature out of range, empty prompt, bad URL) | `validation_error` |
| 429 | provider rate limit | `rate_limited` (include `retryAfterMs`) |
| 502 | upstream provider failed for the **whole** request (e.g. scrape) | `upstream_error` |
| 500 | unexpected | `internal_error` |

Per-model provider failures are **not** HTTP errors: they travel as `model_error` inside a 200 SSE stream, matching the error card (`result-card.tsx:94`).

Streaming errors after headers are sent: send `event: error` with the same `error` object, then close. The UI currently has no handler for this; it must be added.

## 6. Auth, CORS, base URL

| Topic | Finding | Action |
|---|---|---|
| Auth in UI | None. The avatar is a static div labelled "Signed in as Mahdiar" (`top-bar.tsx:51-59`); no login route, no token, no cookie use | Single-user local app → **no auth** for MVP. If multi-user later, add `Authorization: Bearer` and a real account menu |
| CORS | `allow_origins=["http://localhost:3000"]`, credentials, all methods/headers (`apps/api/app/main.py:7-13`) | Keep; add the deployed origin if you host the frontend |
| Base URL | Not configured anywhere in `apps/web/src`; no `.env` file exists | Add `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` and a small API client module |
| Credentials | `allow_credentials=True` but no cookies are sent by the UI | Fine to keep; do not use wildcard origins with credentials |
| CSRF | Not applicable today (no cookies, same-origin assumptions) | Revisit if you add cookie auth |
| Rate limits | None in UI | Add per-provider and per-IP limits; map to 429 |
| Timeouts | UI has no abort/timeout logic | Server should cap generation (e.g. 60 s) and send `model_error` on timeout |
| SSE buffering | Next.js dev proxy not in play (direct browser → 8000) | Disable proxy buffering (`X-Accel-Buffering: no`) and send heartbeats |

## 7. Mock → endpoint replacement map

| Mock variable | Endpoint(s) |
|---|---|
| `models` | `GET /api/models`, `PUT /api/models/{id}/pricing` |
| `promptTemplates` | `GET /api/prompt-templates` |
| `libraryTemplates` | `GET/POST /api/templates`, `PUT/DELETE /api/templates/{id}`, `POST /api/templates/{id}/duplicate` |
| `arenaDemo` / `arenaSummary` | `POST /api/runs/compare` (SSE), fallback `GET /api/runs/{id}` |
| `judgeCriteria` | constant in the client or `GET /api/judge/criteria` (not required) |
| `judgeSourceAnswers` | `GET /api/runs/{id}/answers` |
| `judgeVerdict` | `POST /api/judge`, `GET /api/judge/{id}` |
| `brochureDemo` | `POST /api/brochures` (SSE), `GET /api/brochures/{id}`, `POST /api/brochures/{id}/regenerate` |
| `historyRuns` | `GET /api/runs`, `DELETE /api/runs[/{id}]`, `GET /api/runs/export` |
| `historyRunDetail` | `GET /api/runs/{id}` |
| `dashboardSparkline`, `dashboardLatencySeries`, `dashboardModelTokens`, `dashboardWinRates`, `dashboardInsight`, `modelUsage` | `GET /api/dashboard` |
| `usageSeries` | unused today; optional `GET /api/dashboard/usage-series` |
| `providerSettings` | `GET /api/providers`, `PATCH /api/providers/{provider}`, `POST /api/providers/{provider}/test` |
| `settingsDefaults` | `GET/PUT /api/settings`, `POST /api/settings/reset` |
