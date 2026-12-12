# 07 — Streaming

## 7.1 What exists today

There is **no streaming client**. No `EventSource`, no `ReadableStream`, no `TextDecoder`, no WebSocket, no `useEffect` that appends text. The only "streaming" is:

1. a static status value `"streaming"` in mock data (`mocks/data.ts:282` for gemini, `:982` for run_02);
2. conditional UI driven by that value.

| Surface | What it shows while `status === "streaming"` | File:line |
|---|---|---|
| Result card | blinking gold caret after the last paragraph | `shared/result-card.tsx:125-133`, `shared/streaming-cursor.tsx:5-14` |
| Status pill | steel dot with `animate-pulse` + label "Streaming" | `shared/status-pill.tsx:15-27`, `:5-9` |
| Results grid mobile tab | steel dot | `arena/results-grid.tsx:18-22` |
| Brochure panel | pulsing dot + "streaming" footer (always, not conditional) | `brochure/brochure-panel.tsx:246-258` |
| Brochure blocks | caret appended to the last block | `brochure/brochure-panel.tsx:53-108` |
| Stepper | step 3 "active" with `animate-ping` halo | `brochure/step-stepper.tsx:39-59` |

Caret animation: `motion-safe:animate-blink`, keyframes blink at 1.1 s `steps(1,end)` (`app/globals.css:61-72`).

Consequences for the backend:

- The UI does not parse SSE. You may choose the transport; the frontend must be extended either way.
- The UI already models per-model status and per-model metrics, so **one stream per run containing all models** matches the data shapes better than one HTTP stream per model.
- Loading skeletons (`results-skeleton.tsx`, `judge/results-skeleton.tsx`, `dashboard-skeleton.tsx`) suggest a full-panel skeleton before the first data arrives, then incremental content.

## 7.2 What each screen needs

### Arena compare run

Needs, per model: status transition `streaming → done | error`, incremental text, and on completion `latencyMs`, `tokensIn`, `tokensOut`, `costUsd`, `tokensPerSecond`, plus optional `code`. The run needs `id`, `systemPrompt`, `prompt`, `modelIds`, `winnerModelId` (judge pick), and the three summary items. The summary (`arenaSummary`) currently is a separate array; it can be derived once every model is done.

Ordering constraints visible in the UI:

- Cards are keyed by `response.modelId` (`results-grid.tsx:121`, `result-card.tsx`), so events must carry `modelId`; arrival order may vary.
- Grid column count depends on `responses.length` (`results-grid.tsx:30-35`), so all cards should exist from the start (status `streaming`, empty text).
- Placeholder text: none. An empty `response` renders an empty body and **no caret** (because no paragraph exists). The backend should send at least one non-empty chunk before completion, or the frontend must render a placeholder.

### Judge

Not streamed. After 1600 ms the UI swaps a skeleton for a complete verdict (`judge-view.tsx:31`, `:76-78`). A single JSON response is enough. Only the raw JSON string inside it is long.

### Brochure

Needs three visible phases (stepper), the scraped page, the link decision, then blocks appended one at a time, then the call log. The mock already has these as separate structures (`steps`, `pageContent`, `links`, `blocks`, `callLog`).

### Dashboard / History / Templates / Settings

No streaming.

## 7.3 Proposed event sequence — compare run (SSE)

Transport: `POST /api/runs/compare` with `Accept: text/event-stream`, response `text/event-stream`. POST + SSE avoids URL length limits for long prompts; if you prefer `EventSource`, split into `POST /api/runs` (create, returns `runId`) then `GET /api/runs/{runId}/stream`.

Event framing: `event: <name>` + `data: <json>` + blank line. One JSON object per event.

| # | Event | When | Payload |
|---|---|---|---|
| 1 | `run_started` | immediately | `{"runId":"run_01","createdAt":"2026-11-26T09:42:00Z","modelIds":["gpt-4o-mini","gemini-2.5-flash","deepseek-chat"],"winnerModelId":null}` |
| 2 | `model_started` | once per model | `{"modelId":"gpt-4o-mini","status":"streaming"}` |
| 3 | `token` | many | `{"modelId":"gpt-4o-mini","delta":"Use a token bucket per tenant"}` |
| 4 | `model_done` | once per model | `{"modelId":"gpt-4o-mini","status":"done","metrics":{"latencyMs":2840,"tokensIn":412,"tokensOut":386,"costUsd":0.00029,"tokensPerSecond":71.4},"code":{"language":"typescript","filename":"rate-limit.ts","code":"…"}}` |
| 5 | `model_error` | once per failing model | `{"modelId":"deepseek-chat","status":"error","error":"Stream ended before the first token (upstream 503). The request was retried twice with backoff.","metrics":{"latencyMs":30000,"tokensIn":398,"tokensOut":0,"costUsd":0,"tokensPerSecond":0}}` |
| 6 | `run_done` | after all models settle | `{"runId":"run_01","winnerModelId":"gpt-4o-mini","summary":[{"id":"fastest","label":"Fastest","value":"2.31s","hint":"gemini-2.5-flash · first token"},{"id":"cheapest","label":"Cheapest","value":"$0.00029","hint":"gpt-4o-mini · 386 output tokens"},{"id":"tokens","label":"Most tokens","value":"512","hint":"gemini-2.5-flash · output"}]}` |

Rules the UI implies:

- `latencyMs` in the mock is 2.8 s for a whole answer, so treat it as total response time, not TTFT. If you also measure TTFT, add `ttftMs` — nothing displays it today.
- `tokensPerSecond` should be `tokensOut / (latencyMs/1000)` if you want it to be consistent; today's mocks are not (see 06 §6.2.3).
- `winnerModelId` must only be sent in `run_done`, after the judge (auto-judge) has run; until then the UI shows no winner badge and the header says "{n} models · no winner leads" (`arena-view.tsx:10`, `:27-33`).
- `model_error` must include `metrics` because the card footer always renders them.
- A run with **all** models failing still needs `run_done` with `winnerModelId: null`; the header falls back to "no winner".
- Keep `id` stable (`run_...`) so the card can be linked to `/history/{id}`.
- Send a comment heartbeat (`: keep-alive\n\n`) every 15 s; the UI has no timeout logic, so heartbeats prevent proxy buffering.

Event names are a proposal; nothing in the code consumes or reserves them.

Minimal client logic the frontend will need (not present today): create a placeholder `ModelResponse` per `modelIds` with `status:"streaming"`, `response:""`; on `token` append `delta` to that model's `response`; on `model_done` set status + metrics; on `run_done` set the winner and summary; abort with `AbortController` on unmount.

### Error and retry semantics

| Case | Backend | UI today |
|---|---|---|
| Upstream 5xx after retries | `model_error` with a human sentence, run continues | error card + Retry (no handler → must be wired) |
| Timeout | `model_error`, `latencyMs` = timeout budget | same |
| Client disconnects | stop generating, keep the partial run as `status: "error"` or `"done"` with partial text | no handling |
| Whole request fails before any event | HTTP 4xx/5xx JSON (`08 §5`) | route error boundary only |
| Retry a single model | new endpoint `POST /api/runs/{id}/models/{modelId}/retry` (SSE) or a fresh compare run | Retry button has no handler |

## 7.4 Proposed event sequence — brochure (SSE)

`POST /api/brochures` with `{url, tone, modelId}` → `text/event-stream`.

| # | Event | Payload | UI target |
|---|---|---|---|
| 1 | `step` | `{"stepId":1,"status":"active"}` | `StepStepper` |
| 2 | `page` | `{"pageTitle":"Cadence — product analytics for engineering teams","pageContent":"…","wordCount":128}` | Source panel "Page content" tab |
| 3 | `step` | `{"stepId":1,"status":"done"}` | stepper |
| 4 | `step` | `{"stepId":2,"status":"active"}` | stepper |
| 5 | `links` | `{"links":[{"id":"lnk_about","label":"About Cadence","url":"/about","type":"About","relevant":true}, …]}` | Links tab, `5/10` counter |
| 6 | `step` | `{"stepId":2,"status":"done"}` | stepper |
| 7 | `step` | `{"stepId":3,"status":"active"}` | stepper |
| 8 | `block` | `{"index":0,"block":{"kind":"heading","level":1,"text":"Cadence"}}` | brochure panel, appended in order |
| 9 | `call_log` | `{"entry":{"id":"call_1","call":"fetch_page_content","modelId":"gemini-2.5-flash","tokensIn":142,"tokensOut":812,"latencyMs":1240,"costUsd":0.0024}}` | Call log row |
| 10 | `done` | `{"brochureId":"brc_01","blocks":8,"totalCostUsd":0.0063,"totalLatencyMs":5340}` | footer counts, stepper all done |

Notes:

- `block` events must be whole blocks, not text deltas: the renderer switches on `block.kind`; a partial block cannot be rendered.
- If you want visible typing inside a paragraph, send `block_delta` events with `{"index":3,"textDelta":"…"}` and let the client patch the block at that index. The cursor only shows on the **last** block (`brochure-panel.tsx:53`), so deltas to earlier blocks will not show a caret.
- `links` should be sent once; the UI keeps a local checkbox map initialised from `relevant`.
- Regenerate is a separate call (`POST /api/brochures/{id}/regenerate`), and the UI shows a spinner for 1400 ms with no content change — the frontend must be changed to consume a new stream.

## 7.5 WebSocket alternative

If you prefer WebSocket: one socket per run, messages `{"event":"token","data":{…}}` with the same payloads. Nothing in the UI favours either transport. SSE is simpler here because:

- all streams are server → client only;
- the existing fake behaviours are one-shot request/response pairs;
- CORS with credentials is already configured for `http://localhost:3000` (`apps/api/app/main.py:6-11`).

## 7.6 State machine the UI must implement

```
idle
 └─ submit ─► running (placeholders per model, status "streaming")
      ├─ token* ─► running (append text, caret on last paragraph)
      ├─ model_done ─► per-model "done"
      ├─ model_error ─► per-model "error" + error text + metrics
      └─ run_done ─► complete (winner badge, summary, links to history)
```

Per model the states are exactly `streaming → done` or `streaming → error` (`RunStatus`, `mocks/data.ts:59`). There is no `queued` or `cancelled` state; adding one requires a type change.
