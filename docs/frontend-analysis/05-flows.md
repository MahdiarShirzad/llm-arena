# 05 — Flows

Format for every step: **user action → UI state change → data read/written → what a real backend must do**. "Nothing" means the current UI performs no I/O.

---

## 5.1 Compare run (Arena)

| # | User action | UI state change | Data | Backend |
|---|---|---|---|---|
| 1 | Opens `/` | Server renders `ArenaView` from `arenaDemo`; composer mounted with defaults | reads `models`, `promptTemplates`, `arenaDemo` (`arena-view.tsx:7`), `arenaSummary` | `GET /api/models`, `GET /api/templates/prompts`, `GET /api/runs/latest` (or `GET /api/settings` for defaults) |
| 2 | Clicks "System prompt" row | `systemOpen` true; textarea appears (`arena-composer.tsx:44`, `:105-130`) | local | — |
| 3 | Edits system prompt | `systemPrompt` updates | local | — |
| 4 | Types prompt | `prompt` updates; token estimate recomputed `max(1, round(words*1.35))` (`:55-58`), label `≈ n tokens` (`:144`) | local | Optional `POST /api/tokens/count` for a real count |
| 5 | Opens "Use template", picks one | `prompt` replaced by `template.prompt` verbatim | reads `promptTemplates` | `GET /api/templates/prompts` (already loaded) |
| 6 | Clicks a model chip (unselected, selected count > 2) | id appended; card border turns gold (`:206-240`) | `selectedIds` | — |
| 7 | Clicks a selected chip while exactly 2 selected | no change: `length <= 2` guard (`:65-67`); chip has `aria-disabled` + tooltip "Keep at least two models selected" (`:204-213`) | — | — |
| 8 | Drags temperature | 0–2, step 0.05, value shown 2 dp (`:260-273`) | `temperature` | Request field |
| 9 | Types in Max tokens | non-digits stripped, kept as string (`:284-292`) | `maxTokens` | Parse to int; validate > 0 |
| 10 | Clicks "Run comparison" or presses Enter in a field | `submit` event → `preventDefault()` (`:74`); **no state change, no request** | — | `POST /api/runs/compare` returning SSE |
| 11 | (does not exist) loading | — | — | Skeleton cards per model (`results-skeleton.tsx`), status `streaming` |
| 12 | (does not exist) tokens arrive | — | — | Append text per model; UI re-renders paragraphs + blinking cursor |
| 13 | (does not exist) one model fails | — | — | Send `model_error`; UI shows error panel + Retry (`result-card.tsx:94-116`) |
| 14 | (does not exist) run finishes | — | — | Final metrics per model, winner, summary; run saved to history |
| 15 | Clicks "Retry" on a failed card | no handler (`result-card.tsx:106-114`) | — | `POST /api/runs/{id}/retry` scoped to one model, or `POST /api/runs/compare` again |
| 16 | Clicks "Helpful" | local `voted` toggle only (`:161`, `:261-280`) | local | Optional `POST /api/runs/{id}/feedback` — the UI has no field for it |
| 17 | Clicks Copy | clipboard write, 1600 ms check icon (`:162-170`) | local | — |
| 18 | Clicks Expand | Dialog with the same body + metrics (`:222-260`) | local | — |

Error states that exist in code but are unreachable here: `ResultCard` error branch and the disabled/loading variants of `RunComparisonButton` (only shown in the dev preview, `arena-states-preview.tsx:150-156`).

## 5.2 Judge run

| # | User action | UI state change | Data | Backend |
|---|---|---|---|---|
| 1 | Opens `/judge` | Renders config, 4 source answers, full verdict from `judgeVerdict` | reads `judgeCriteria`, `judgeSourceAnswers`, `judgeVerdict`, `models` (`judge-view.tsx:14-18`) | `GET /api/judge/{runId}` returning verdict; `GET /api/runs/{id}/answers` for sources |
| 2 | Changes judge model select | `judgeModelId` (`judge-config.tsx:40`); badge and "reads 4 answers" update | local | Validate the judge model is enabled |
| 3 | Toggles a rubric chip | `activeCriteria` add/remove, last chip cannot be removed (`:57-66`); weight sliders list follows | local | — |
| 4 | Moves a weight slider | `weights[id] = value/100`, 0–100 step 5 (`:183-197`); header shows summed active weight `Math.round(sum*100)%` (`:86-88`) | local | Send full weight map; **do not** trust the header's "normalised" claim |
| 5 | Expands judge system prompt | `systemOpen` (`:53`), textarea bound to `systemPrompt` | local | Request field |
| 6 | Unchecks a source answer | local `included[modelId]=false`; row dims, counter "3 of 4 included" (`source-answers.tsx:28-36`, `:49`) | local | Send included model ids; backend must exclude them |
| 7 | Expands an answer | `expandedId` toggles; full text appears (`:31`, `:120-130`) | local | — |
| 8 | Clicks "Run judge" | `running=true`; verdict area replaced by `JudgeResultsSkeleton`; button "Judging…" (`judge-view.tsx:53`, `:76-78`) | — | `POST /api/judge` |
| 9 | Waits 1600 ms | `running=false`; **the same old verdict reappears** | static `judgeVerdict` | Return `JudgeVerdict` JSON; no streaming needed |
| 10 | Failure case | NOT FOUND — no error UI for judge | — | Return 4xx/5xx; frontend must add an error state |
| 11 | Opens "Show" on Raw JSON | `open=true`, highlighted JSON (`raw-json-panel.tsx:78-110`) | `judgeVerdict.rawJson` string | Return the raw model output string unchanged |

## 5.3 Brochure

| # | User action | UI state change | Data | Backend |
|---|---|---|---|---|
| 1 | Opens `/brochure` | Full demo: stepper at step 3 active, source content, 10 links, 8 blocks, 3 call rows | reads `brochureDemo`, `models` (`brochure-view.tsx:8`) | `GET /api/brochures/latest` or empty state |
| 2 | Edits URL | `url` state; button disabled only when trimmed value is empty (`brochure-url-bar.tsx:96`) | local | Validate scheme/host, block private IPs |
| 3 | Picks tone / model | `tone`, `modelId` | local | — |
| 4 | Submits form | `generating=true` for 1500 ms, spinner + "Generating…" (`:39-41`, `:95-108`) | — | `POST /api/brochures` (SSE) |
| 5 | (does not exist) scrape step | — | — | Event `step` with status `active`/`done` for step 1 |
| 6 | (does not exist) link selection | — | — | Event `links` with chosen/rejected links |
| 7 | (does not exist) writing | — | — | Events `block` appended, `streaming` cursor at end |
| 8 | (does not exist) call log | — | — | Events `call_log` per chained LLM call |
| 9 | Clicks a link checkbox | local `included` map; "5/10" counter recomputed (`source-panel.tsx:37-41`) | local | Send selected link ids on regenerate |
| 10 | Clicks "Regenerate" | `regenerating=true` 1400 ms (`brochure-panel.tsx:151-154`); content unchanged | — | `POST /api/brochures/{id}/regenerate` |
| 11 | Clicks Copy / `.md` | clipboard or Blob download `brochure.md` (`:132-149`) | local markdown built by `blocksToMarkdown` (`:32-47`) | — |
| 12 | Clicks Fullscreen | Dialog with same blocks (`:215-238`) | local | — |
| 13 | Scrape failure | NOT reachable in the live page; only previewed as `ScrapeErrorCard` in the dev section (`brochure-states.tsx:10-46`) | — | HTTP 502/403 → the frontend needs a real error state; the card's "Try again" has no handler |

## 5.4 History list

| # | User action | UI state change | Data | Backend |
|---|---|---|---|---|
| 1 | Opens `/history` | Table of 8 runs, "Showing 1–8 of 12", 2 pages | local `useState(historyRuns)` (`history-view.tsx:65`) | `GET /api/runs?page=1&pageSize=8` |
| 2 | Types in search | `search`, `page=1`; filters on `"title prompt"` lowercase contains (`:74-90`) | local | `q` query param |
| 3 | Checks model filters | `modelFilter`; a run matches if **any** selected model is in `run.modelIds` (`:80-87`) | local | Repeat `model` param, OR semantics |
| 4 | Changes mode select | `mode` filter; non-matching rows removed (`:77-79`) | local | `mode` param |
| 5 | Changes sort | re-sorts (`:92-103`) | local | `sort=newest|oldest|cost|tokens` |
| 6 | Clicks "Last 30 days" | nothing — no handler (`:260-264`) | — | Needs a date-range param the UI does not expose |
| 7 | Clicks Previous / page number / Next | `page`; rows and "Showing x–y" update (`:364-396`) | local | `page` param |
| 8 | Checks rows | `selected` grows; bulk bar appears (`:287-318`) | local | — |
| 9 | Clicks "Select all" | adds only current page ids (`:120-131`) | local | — |
| 10 | Clicks Delete in bulk bar | rows removed from local array, toast? no toast | local `setRuns` (`:133-136`) | `DELETE /api/runs` with id list |
| 11 | Opens Export → JSON/CSV | menu closes, nothing happens (`:165-179`) | — | `GET /api/runs/export?format=json|csv` |
| 12 | Clicks a row / title / chevron | navigates to `/history/{id}` (`history-list.tsx:129-137`, `:189-199`) | — | — |
| 13 | No runs at all | "No run history yet" (`:320-327`) | — | Empty array |
| 14 | No filter matches | "No runs match these filters" + Clear filters (`:328-346`) | local | — |

## 5.5 History detail (`/history/{id}`)

| # | User action | UI state change | Data | Backend |
|---|---|---|---|---|
| 1 | Navigates from list or Dashboard | Server component awaits `params`, finds run in `historyRuns` (`page.tsx:67-72`) | `historyRuns`, then **always** `historyRunDetail` | `GET /api/runs/{id}` |
| 2 | Unknown id | `notFound()` → `history/[id]/not-found.tsx` (`page.tsx:68-70`) | — | 404 + `{error:{code:"not_found"}}` |
| 3 | Page renders | Title, UTC date, mode pill, prompt in two code blocks, 4 stats, 3 result cards, judge card | derived totals (`:76-85`), `judgeVerdict` | Include responses + metrics + verdict in one payload, or separate calls |
| 4 | Clicks "Re-run in Arena" | Link to `/` — the prompt is **not** carried over (`:130-140`) | — | Optional: `/?from=run_01` and prefill |
| 5 | Clicks "Delete" | nothing (`:141-150`) | — | `DELETE /api/runs/{id}` then redirect |
| 6 | Clicks "Open full verdict" | navigates to `/judge` — no id passed, so it shows the static verdict (`:255-261`) | — | `/judge?runId=...` |

## 5.6 Dashboard

| # | User action | UI state change | Data | Backend |
|---|---|---|---|---|
| 1 | Opens `/dashboard` | 4 stat cards, 4 charts, recent 5 runs, insight | local mocks (`dashboard-view.tsx:96-160`) | `GET /api/dashboard?range=7d` |
| 2 | Clicks 7d / 30d / 90d | `range`; only the "Total runs" hint changes (`:57-78`, `:107`) | local | `range` query param; all metrics must change |
| 3 | Clicks refresh | `loading=true` → skeleton for 1200 ms → same data (`:79-92`, `:96`) | local | `GET /api/dashboard?range=...` and a visible updated-at |
| 4 | Clicks a recent run | navigates to `/history/{id}` (`dashboard-panels.tsx:56-80`) | — | — |
| 5 | Clicks "View all" | navigates to `/history` (`:38-48`) | — | — |
| 6 | Empty workspace | "Nothing to chart yet" empty state only in the dev preview (`dashboard-states.tsx:11-30`) | — | Empty payload must not crash charts |

## 5.7 Model selection (Arena and Settings)

| # | User action | UI state change | Backend |
|---|---|---|---|
| 1 | Arena chip toggle | `selectedIds` add/remove, min 2 enforced (`arena-composer.tsx:60-72`) | Send `modelIds` array; backend re-validates ≥2 and enabled |
| 2 | Settings → Defaults chips | `modelIds` add/remove, **no** min-2 rule (`defaults-section.tsx:27-34`) | `PUT /api/settings` — backend must reject an empty lineup or allow it |
| 3 | Settings → Providers switch | provider card `enabled` flips locally (`providers-section.tsx:79-88`); model lineup elsewhere does not change | `PATCH /api/providers/{id}` |
| 4 | Settings → Providers "Test connection" | spinner 1400 ms then back; status label unchanged (`:50-53`) | `POST /api/providers/{id}/test` returning status + latency |
| 5 | Settings → Pricing edit | price row string edits, sanitised to digits and dots (`pricing-section.tsx:42-49`) | `PUT /api/models/{id}/pricing` |
| 6 | Judge judge-model select | `judgeModelId` (`judge-config.tsx:40`) | Validate model exists |

## 5.8 Settings save / discard / danger

| # | User action | UI state change | Data | Backend |
|---|---|---|---|---|
| 1 | Opens `/settings` | Providers section active | renders `providerSettings`, `models`, `settingsDefaults` | `GET /api/settings`, `GET /api/providers`, `GET /api/models` |
| 2 | Changes any field | section calls `onDirty` → sticky SaveBar "Unsaved changes" (`settings-view.tsx:35`, `save-bar.tsx:16-45`) | local | — |
| 3 | Clicks Save changes | `dirty=false`, toast "Settings saved" (`:43-46`) | — | `PUT /api/settings` (all sections) |
| 4 | Clicks Discard | `resetKey+1` remounts the section; all local edits lost; dirty false (`:38-41`, `:114-119`) | re-reads mock defaults | Re-fetch settings or reset from last saved copy |
| 5 | Switches section | **edits are lost** unless dirty; section mounts fresh from mock defaults (`:114-119`) | — | — |
| 6 | Appearance card click | `setTheme(id)` + dirty (`appearance-section.tsx:113-118`) | localStorage `theme` via next-themes | Not a backend concern |
| 7 | Danger → Clear history → confirm | toast "Run history cleared"; nothing deleted (`danger-section.tsx:140-150`) | — | `DELETE /api/runs` |
| 8 | Danger → Reset settings → confirm | toast "Settings reset to defaults" (`:151-158`) | — | `POST /api/settings/reset` |

## 5.9 Templates (create / edit / duplicate / delete / pin)

| # | User action | UI state change | Backend |
|---|---|---|---|
| 1 | Opens `/templates` | Grid of 9, pinned first then usage desc (`templates-view.tsx:76-81`) | `GET /api/templates` |
| 2 | Searches | `search` filters title/prompts/tags (`:57-73`) | `q` param |
| 3 | Clicks a filter chip | `filter` matches `tags.includes(filter)` (`:58-62`) | `tag` param |
| 4 | Toggles grid/list | `view` (`:47`, `:195-224`) | Client-only |
| 5 | Clicks star | `pinned` flipped in local array (`:84-91`) | `PATCH /api/templates/{id}` |
| 6 | Clicks "New template" | dialog opens with empty fields (`:262-275`) | — |
| 7 | Types name/system prompt | Save enabled once both non-empty (`template-dialog.tsx:85`, `:282`) | — |
| 8 | Adds a tag with Enter/comma/blur | chip added, dupes ignored (`:72-83`) | — |
| 9 | Submits | new item prepended with random id, `lastUsed:"never"`, `usageCount:0` (`templates-view.tsx:116-130`) | `POST /api/templates` |
| 10 | Edit → submit | fields replaced, `lastUsed:"just now"` (`:108-115`) | `PUT /api/templates/{id}` |
| 11 | Duplicate | copy prepended with " copy" suffix and zeroed stats (`:93-106`) | `POST /api/templates/{id}/duplicate` |
| 12 | Delete → confirm | removed from local array (`:277-290`) | `DELETE /api/templates/{id}` |
| 13 | "Use in Arena" | Link to `/` — template **not** applied anywhere (`template-card.tsx:143-148`, `:183-188`) | `/?template={id}` |
| 14 | Empty after delete | "No templates yet" (`:228-243`) | — |

## 5.10 Global error / retry behaviour that exists today

| Surface | Behaviour | File |
|---|---|---|
| Route render error | `app/error.tsx` "Try again" calls `reset()`; "Back to Arena" | `app/error.tsx:27-39` |
| Shell crash | `global-error.tsx` reload button calls `reset()` | `app/global-error.tsx:40-58` |
| Unknown route | `not-found.tsx`, links to `/` and `/history` | `app/not-found.tsx:6-30` |
| Unknown run | `history/[id]/not-found.tsx` | `history/[id]/not-found.tsx:7-25` |
| Failed model response | inline error card, Retry button **without handler** | `result-card.tsx:94-116` |
| Failed scrape | `ScrapeErrorCard`, "Try again" **without handler** | `brochure-states.tsx:10-46` |
| Failed judge / dashboard / settings / history | NOT FOUND (no error UI) | — |

Conclusion: the only error handling a backend can rely on today is the route-level error boundary. Every per-feature error path must be added by the frontend when it is wired to the API.
