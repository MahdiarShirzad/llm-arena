# 10 — Inconsistencies and questions

## 1. Data inconsistencies

| # | Claim A | Claim B | Evidence |
|---|---|---|---|
| 1 | Win rate 74% for gpt-4o-mini | 54 wins / 58 runs = 93.1% | `mocks/data.ts:1197` (`wins:54, runs:58, winRate:74`) |
| 2 | 61% for gemini | 27/41 = 65.9% | `data.ts:1198` |
| 3 | 48% for deepseek | 11/22 = 50.0% | `data.ts:1199` |
| 4 | 23% for llama | 4/17 = 23.5% | `data.ts:1200` |
| 5 | Insight text: gemini "wins 6 of 10 runs" | chart says 61% and data says 27/41 | `data.ts:1214` vs `:1198` |
| 6 | Dashboard "Total runs 128" | 12 runs in `historyRuns`; `modelUsage.runs` sum = 138 | `dashboard-view.tsx:105`, `data.ts:951-1117`, `:186-219` |
| 7 | "Total tokens 1.84M" | `dashboardModelTokens` sum = 782 000 in + 1 058 000 out = 1 840 000 ✓, but history runs sum to ~6.8k in | `data.ts:1181-1186`, `:951-1117` |
| 8 | "72% output" | 1 058 000 / 1 840 000 = 57.5% | `dashboard-view.tsx:114` |
| 9 | "Total cost $4.54" | `modelUsage` costs sum to 4.54 ✓ | `data.ts:186-219` |
| 10 | Arena summary "Fastest 2.31s · first token" | `latencyMs: 2310` is total latency; the dashboard calls its latency "time to the last token" | `data.ts:311-315` vs `:232`; `charts.tsx:200` |
| 11 | gpt `tokensPerSecond: 71.4` | 386 out / 2.84 s = 135.9 | `data.ts:280` |
| 12 | gemini `tokensPerSecond: 68.2` | 512 / 2.31 = 221.6 | `data.ts:302` |
| 13 | Judge `costUsd: 0.00184` | 1841 in × 0.30/1M + 612 out × 2.50/1M = 0.00208 | `data.ts:458-459`, `:590` |
| 14 | Judge usage `1841 in / 612 out` | run_07 in history says `4210 in / 912 out`; run_11 cost is also `0.00184` | `data.ts:590` vs `:968-973`, `:1109` |
| 15 | Judge duration `3120 ms` | identical to gemini's Arena response latency | `data.ts:447` vs `:245` |
| 16 | `judgeSourceAnswers` has 4 answers incl. llama3.2, different text | `arenaDemo` has 3 models and different text | `data.ts:383-412` vs `:238-305` |
| 17 | run_01 is "4 models" | `historyRunDetail.responses` has 3; the detail page prints `run.modelIds.length` = 4 next to 3 cards | `data.ts:957` vs `:1138`; `history/[id]/page.tsx:160`, `:213-226` |
| 18 | run_01 tokens 1841/1727 | responses sum 1215 in / 898 out (412+405+398, 386+512+0) | `data.ts:961-962` vs `:270-274`, `:292-296`, `:299-303` |
| 19 | run_01 prompt ends "…It has to survive a Redis failover." | `arenaDemo.prompt` and `judgeVerdict.prompt` add "and stay fair across tenants." | `data.ts:955` vs `:240`, `:446` |
| 20 | run_02 permanently `streaming` | nothing advances a run's status; no timer or poll | `data.ts:982` |
| 21 | run_06 `status: "error"` yet has `winnerModelId: "gpt-4o-mini"` | an error run should not have a winner | `data.ts:1013-1026` |
| 22 | run_08 Brochure mode lists 2 models | the brochure generator uses one `modelId` | `data.ts:975` vs `:650` |
| 23 | Judge config footer "weights are normalised" | the header sums raw weights; no code divides by the active sum | `judge-config.tsx:246` vs `:56-59`, `:87-88` |
| 24 | Judge rubric prompt template says "Score each response from 1 to 5" | judge UI and data use 0–10 (`/ 10 weighted`) | `data.ts:143-145` vs `judge-card.tsx:43-46` |
| 25 | Settings "Every new comparison starts from these values" | the Arena composer hardcodes 0.7 / "1024" / 3 models and never reads `settingsDefaults` | `defaults-section.tsx:49-51` vs `arena-composer.tsx:48-49` |
| 26 | Providers: ollama `enabled: false` | llama3.2 still appears in every model picker, judge select and chart | `data.ts:1265` with `:51-57` |
| 27 | Provider deepseek `status: "unreachable"` but `enabled: true` | the Arena happily offers it; run_01's deepseek response is an error | `data.ts:1251-1260`, `:283-305` |
| 28 | Brochure step 1 "landing page · 812 tokens" | `call_1` records 812 **output** tokens and 142 input for a ~130-word page | `data.ts:660` vs `:792-800` |
| 29 | Brochure links are relative (`/about`) | brochure URL is absolute (`https://cadencehq.com`) | `data.ts:681-720` vs `:649` |
| 30 | "10 links → 5 relevant" | data is 10 links, 5 relevant ✓ (no defect; listed for completeness) | `data.ts:662`, `:678-719` |
| 31 | `ArenaSummary` "Most tokens 512" | equals gemini's `tokensOut`; llama is not in the run | `data.ts:322-326` |
| 32 | Dashboard latency series gpt `3180…2610` | `modelUsage.avgLatencyMs` for gpt is 3120 | `data.ts:1165-1172` vs `:190` |
| 33 | Top bar "Signed in as Mahdiar" | no auth, no account, no logout | `top-bar.tsx:51-59` |
| 34 | Dashboard "4 workspaces" | no workspace concept anywhere in code or data | `dashboard-view.tsx:107` |
| 35 | `relativeDate` strings ("2 hours ago") | fixed strings, never recomputed; two runs share identical "2 hours ago" with 5-minute-apart timestamps | `data.ts:964`, `:971` |
| 36 | `settingsDefaults.maxTokens` is the **string** `"1024"` | a numeric limit | `data.ts:1277` |
| 37 | Templates filter chips (5 tags) | library tags include Support, Launch, Review, SRE, Growth, Postgres, Docs, Marketing — unreachable by filter | `templates-view.tsx:29-36` vs `data.ts:831-932` |
| 38 | Two template libraries | same ids reused (`tpl_sql_tune`, `tpl_release_notes`) with different content | `data.ts:117`, `:126` vs `:844`, `:885` |
| 39 | Appearance offers "System" | `enableSystem={false}`; choosing it sets class `system`, which matches no token block, so dark `:root` wins | `appearance-section.tsx:20-25` vs `theme-provider.tsx:12`; `globals.css:76-79`, `:154-157` |
| 40 | Brochure footer always says "streaming" | the page is in a finished state; the caret is always on the last block | `brochure-panel.tsx:246-258`, `:53` |
| 41 | `CLAUDE.md` "Current foundation" says `/judge`, `/brochure`, `/templates`, `/history`, `/dashboard`, `/settings` are placeholders | all six are fully built | `CLAUDE.md:95-101` |
| 42 | README "watch the answers stream side by side" | no streaming code exists | `README.md:3-5` |
| 43 | Sidebar footer "Mock data · v0.1" | production UI string that reveals the mock state | `app-sidebar.tsx:195` |
| 44 | Judge raw JSON `verdict_id`, `judge_model`, `model`, `flags`, `winner`, `usage` | typed verdict uses `id`, `judgeModelId`, `modelId`, `winnerModelId`, and has no `flags`/`usage` | `data.ts:568-591` vs `:431-442` |
| 45 | `/history/{any id}` shows run_01 | `const detail = historyRunDetail` for every id | `history/[id]/page.tsx:72` |
| 46 | `generateStaticParams` + `instant = false` | detail page opts out of the instant shell and is statically generated from mocks; needs a dynamic rewrite | `history/[id]/page.tsx:31-36` |
| 47 | Arena header says "judge pick" and shows a winner | no judge has run on the current page; data is pre-baked | `arena-view.tsx:34-37` |

## 2. Dead code and unused assets

| Item | Evidence | Status |
|---|---|---|
| `Badge`, `badgeVariants` | `ui/badge.tsx:7-56` | never imported |
| `Progress` | `ui/progress.tsx:6-31` | never imported |
| `ScrollArea`, `ScrollBar` | `ui/scroll-area.tsx:6-54` | never imported |
| `Separator` | `ui/separator.tsx:6-27` | never imported |
| `usageSeries` / `UsagePoint` | `data.ts:150-175` | no importer |
| `ArenaStatesPreview`, `JudgeStatesPreview`, brochure/history/dashboard state previews | `arena-view.tsx:48`, `judge-view.tsx:117`, etc. | dev-only, shipped in production pages |
| `CodeBlock` copy button | `code-block.tsx:30-38` | renders, no `onClick` |
| `providerLabel` field on `Model` | `data.ts:11` | never read; `model-badge.tsx:12-17` has its own map |
| `templateCategory` | `data.ts:91` | never displayed |
| Scaffold SVGs | `public/file.svg`, `globe.svg`, `next.svg`, `vercel.svg`, `window.svg` | unreferenced |
| `progress`/`scroll-area`/`separator`/`badge` style code | as above | increases bundle |

No `TODO`, `FIXME`, `HACK`, `XXX`, `@ts-ignore` or `eslint-disable` exists anywhere in `apps/web` (search returned 0 matches).

## 3. Non-working controls (rendered but inert)

| Control | File:line | Missing |
|---|---|---|
| Arena "Run comparison" / form submit | `arena-composer.tsx:74`, `:296-299` | `onSubmit` logic |
| Arena ⌘↵ shortcut hint | `run-comparison-button.tsx:33-41` | keydown handler |
| Result card "Retry" | `result-card.tsx:106-114` | `onClick` |
| Code block "Copy" | `code-block.tsx:30-38` | `onClick` |
| History "Export → JSON/CSV" | `history-view.tsx:165-179` | `onSelect` |
| History "Last 30 days" | `history-view.tsx:260-264` | `onClick` |
| History bulk delete | `history-view.tsx:133-136` | only local removal, no API |
| Run detail "Delete" | `history/[id]/page.tsx:141-150` | `onClick` |
| Run detail "Re-run in Arena" | `history/[id]/page.tsx:130-140` | prompt not carried |
| Detail "Open full verdict" | `history/[id]/page.tsx:255-261` | verdict id not carried |
| Settings "Save changes" | `settings-view.tsx:43-46` | toast only |
| Settings "Clear history" confirm | `danger-section.tsx:149` | toast only |
| Settings "Reset settings" confirm | `danger-section.tsx:157` | toast only |
| Brochure empty state "Use example URL" | `brochure-states.tsx:60-70` | no handler |
| Brochure error "Try again" | `brochure-states.tsx:38-44` | no handler |
| Dashboard empty "Open the Arena" | `dashboard-states.tsx:24-26` | no handler/link |
| Templates "Use in Arena"/"Arena" | `template-card.tsx:143-148`, `:183-188` | link to `/` without the template |
| Judge "Run judge" | `judge-view.tsx:53` | timer only |
| Providers "Test connection" | `providers-section.tsx:50-53` | timer only, status never changes |
| Brochure "Generate"/"Regenerate" | `brochure-url-bar.tsx:39-41`, `brochure-panel.tsx:151-154` | timer only |
| Dashboard refresh | `dashboard-view.tsx:40-46` | timer only |

## 4. Questions to answer before building the backend

Each has a suggested default so you can start without waiting.

| # | Question | Suggested default |
|---|---|---|
| 1 | Single user or accounts? | Single user, no auth for v1. Keep an `owner_id` column nullable for later. |
| 2 | Database? | SQLite via SQLModel/SQLAlchemy for local dev; schema above ports to Postgres unchanged. |
| 3 | Streaming transport? | SSE over `POST`, events from 07 §7.3. |
| 4 | Is a judge run automatic after every compare run? | Yes when `autoJudge: true`; also expose `POST /api/judge` for manual runs. Store one verdict per run. |
| 5 | Judge scale: 0–10 or 1–5? | 0–10 (UI divides by 10 for the ring, tables show `/10`). |
| 6 | Do you renormalise weights when criteria are deselected? | Yes: divide active weights by their sum before scoring, and store the normalised rubric. Fix the conflicting footer text later. |
| 7 | One judge model or several? | One per verdict (`judgeModelId`). The UI has a single select. |
| 8 | Token counts: provider usage or local tokenizer? | Provider `usage` when available; `tiktoken` fallback. `tiktoken` is already a dependency. |
| 9 | Cost: stored price table or provider-reported? | Price table in the DB (editable in Settings), computed per response. |
| 10 | Which models are actually callable? | `gpt-4o-mini` (OpenAI), `gemini-2.5-flash` (Google), `deepseek-chat` (DeepSeek), `llama3.2` (Ollama at `localhost:11434`). |
| 11 | Hide models whose provider is disabled? | Yes — filter `/api/models` by enabled providers, and remove llama by default since Ollama is disabled. |
| 12 | Brochure scraping method? | Plain `httpx` + readability/trafilatura, one page, 10 candidate links, cap 5 fetches, 10 s timeout, block private IPs. |
| 13 | How are "relevant" links chosen? | One LLM call returning JSON `{relevant: [ids]}`; record it in the call log. |
| 14 | Can the brochure write from user-pasted text? | Not in the UI today; skip for v1. |
| 15 | Are brochures saved to history? | Yes, `mode: "Brochure"`, with a run row linking to the brochure. |
| 16 | Merge the two template libraries? | No. Keep `prompt_templates` (Arena dropdown, 5 fixed) and `templates` (library, user CRUD) separate; ignore the id collision or prefix library ids. |
| 17 | History page size? | 8, as the frontend constant expects. Expose `pageSize` with max 100. |
| 18 | Return `relativeDate` from the API? | No: return ISO `createdAt` only and change the frontend to format it. If you must keep the current UI, compute the label server-side in UTC. |
| 19 | How is a run title generated? | First 60 characters of the prompt, or one cheap LLM title call. UI shows short human titles. |
| 20 | Retry scope? | Per model (`POST /api/runs/{id}/models/{modelId}/retry`) plus whole-run re-run. |
| 21 | Delete semantics? | Hard delete with `ON DELETE CASCADE`; bulk delete by ids; "clear history" = delete all runs. |
| 22 | Should deletes be confirmed? | Add a confirm dialog in the frontend; today bulk delete is immediate and per-run delete is inert. |
| 23 | API key storage? | Encrypt at rest (Fernet with a key in `.env`), return only the masked form. |
| 24 | Provider "test connection" behaviour? | Call the provider's model-list or a 1-token completion; return status + latency + timestamp. |
| 25 | Settings save model? | Explicit `PUT /api/settings` (the UI has Save/Discard). Also fix the frontend so switching sections does not discard edits. |
| 26 | Hard budget enforcement ("Budget $12.00")? | Soft warning at 80%, block new runs at 100% only if you add a setting. No budget field exists today. |
| 27 | Max input limits? | Prompt ≤ 32 000 chars, `maxTokens` 1–8192, temperature 0–2, ≤ 4 models per run. |
| 28 | Error message language? | English, one sentence, same tone as the mocks ("Stream ended before the first token (upstream 503)…"). |
| 29 | Timezone for display? | Store UTC; the detail page formats with `timeZone: "UTC"` explicitly. |
| 30 | Feedback endpoint in v1? | Optional. The Helpful button is local-only; skip unless you want ranking data. |
| 31 | CSV export columns? | id, title, mode, status, modelIds (joined by `;`), winner, tokensIn, tokensOut, costUsd, createdAt. |
| 32 | Should `/judge` work without a saved run? | No. Require `runId`; the UI has no free-text answers input. |
| 33 | Do you need the unused `usageSeries`? | No. Derive daily series from runs if you later add the chart. |
| 34 | Do you keep the dev "UI states" sections? | Remove them from production pages, or gate on `NODE_ENV !== "production"`. |
| 35 | How do you handle a stream that dies mid-answer? | Mark that model `error` with partial text kept, emit `model_error` with metrics, finish the run. |

## 5. Frontend changes you will have to make (not backend)

These are outside the backend but block a working integration:

1. Add an API client and `NEXT_PUBLIC_API_BASE_URL`; remove direct `mocks/data.ts` imports from pages.
2. Wire the Arena submit to `POST /api/runs/compare` and consume SSE (07 §7.3).
3. Replace `history/[id]`'s static `generateStaticParams`/`instant = false` with a dynamic fetch and a real per-id payload.
4. Add error/empty states for judge, dashboard, history, settings (only route-level errors exist).
5. Fix the detail page's `modelIds` source (use the detail payload, not the list item).
6. Add a markdown renderer **only if** you want formatted model output; today the contract is plain text plus an optional `code` object.
7. Decide `relativeDate`: format on the client or accept a server label.
8. Remove or gate the dev state previews.
