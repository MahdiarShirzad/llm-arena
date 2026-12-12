# 02 — Pages

Eight routes. All use one layout: `src/app/layout.tsx` → `ThemeProvider` → `TooltipProvider` → `AppShell` (`app/layout.tsx:55-63`).

`AppShell` structure (`layout/app-shell.tsx:12-31`): desktop `AppSidebar` (collapsed state, default `false`), mobile `MobileSidebar` (Sheet, `open` default `false`), sticky `TopBar`, then `<main className="mx-auto w-full max-w-[1440px] flex-1 px-4 py-6 sm:px-6 lg:px-8 lg:py-8">` wrapping `PageTransition` → `children`. `PageTransition` remounts children per pathname with a 300 ms fade/slide (`layout/page-transition.tsx:11-24`).

Route table:

| Route | File | Page component | Title metadata |
|---|---|---|---|
| `/` | `app/page.tsx:8-15` | `ArenaView` | "Arena" |
| `/judge` | `app/judge/page.tsx:8-15` | `JudgeView` | "Judge" |
| `/brochure` | `app/brochure/page.tsx:8-18` | `BrochureView` | "Brochure Generator" |
| `/templates` | `app/templates/page.tsx:7-9` | `TemplatesView` | "Templates" |
| `/history` | `app/history/page.tsx:7-9` | `HistoryView` | "History" |
| `/history/[id]` | `app/history/[id]/page.tsx:63-…` | async server component | run title or "Run not found" |
| `/dashboard` | `app/dashboard/page.tsx:7-9` | `DashboardView` | "Dashboard" |
| `/settings` | `app/settings/page.tsx:8-21` | `SettingsView` | "Settings" |

Global chrome:

| Element | Behaviour | Evidence |
|---|---|---|
| Sidebar logo | Link to `/` | `app-sidebar.tsx:24-45` |
| 7 nav links | Arena, Judge, Brochure, Templates, History, Dashboard, Settings; active = exact `/` or `pathname.startsWith(href)` | `nav-items.ts:18-25`, `app-sidebar.tsx:61-73` |
| Sidebar width | `w-[68px]` collapsed / `w-60` expanded, 200 ms transition | `app-sidebar.tsx:158-164` |
| Collapse button | Toggles `collapsed` in `AppShell` | `app-sidebar.tsx:129-155`, `app-shell.tsx:13-18` |
| Mobile drawer | Sheet, width 280 px, closes on link click; footer text "Mock data · v0.1" | `app-sidebar.tsx:172-201` |
| Top bar | Mobile menu button (`lg:hidden`), "LLM Arena / <current page>", theme toggle, avatar "MS" | `top-bar.tsx:19-64` |
| Avatar | Static div, `role="img"`, `aria-label="Signed in as Mahdiar"`, text "MS". No menu, no auth | `top-bar.tsx:51-59` |
| Theme toggle | Flips `resolvedTheme` between light/dark via `setTheme` | `theme-toggle.tsx:14-40` |
| Page transition | `motion-safe:animate-in fade-in-0 slide-in-from-bottom-1 duration-300`, keyed by pathname | `page-transition.tsx:17-23` |

Keyboard shortcuts: the Arena button **displays** `⌘` and `↵` keycaps (`run-comparison-button.tsx:33-41`) but no keydown listener exists anywhere in `src` (search for `keydown|addEventListener` returns no match inside `src`). Treat the shortcut as NOT FOUND / not implemented.

Query params: no page reads `searchParams`. Filters and tabs are React state only.

---

## 2.1 `/` — Arena

File: `app/page.tsx:8-15`. Header: `PageHeader title="Arena" description="Compare models side by side"` (`app/page.tsx:11`).

Component order inside `ArenaView` (`arena/arena-view.tsx:13-49`):

1. `ArenaComposer` with `models`, `promptTemplates`, `defaultPrompt=arenaDemo.prompt`, `defaultSystemPrompt=arenaDemo.systemPrompt`, `defaultModelIds=arenaDemo.selectedModelIds` (`:14-20`).
2. Results header: h2 "Results", line `{arenaDemo.id} · {arenaDemo.responses.length} models · {winner.name} leads` (`:25-33`), plus a "judge pick" pill with trophy (`:34-37`).
3. `ArenaSummary items={arenaSummary}` (`:40`).
4. `ResultsGrid responses={arenaDemo.responses} models={models} winnerModelId="gpt-4o-mini"` (`:41-45`).
5. `ArenaStatesPreview` (`:48`).

### 2.1.1 Composer (`arena/arena-composer.tsx`, client)

Form: `<form onSubmit={(event) => event.preventDefault()}>` (`:74`). **Submit does nothing.** The run button is `type="submit"` (`:296-299`).

State (defaults):

| State | Default | Line |
|---|---|---|
| `systemOpen` | `false` | `:44` |
| `systemPrompt` | `arenaDemo.systemPrompt` | `:45` |
| `prompt` | `arenaDemo.prompt` | `:46` |
| `selectedIds` | `["gpt-4o-mini","gemini-2.5-flash","deepseek-chat"]` | `:47`, data at `mocks/data.ts:238-…` |
| `temperature` | `0.7` | `:48` |
| `maxTokens` | `"1024"` (string) | `:49` |

UI elements:

| Element | Text / value | Action | Reads / writes | Line |
|---|---|---|---|---|
| Card title | "Compose a comparison" | — | — | `:83` |
| Sub-line | "{n} of 4 models selected" | — | `selectedIds.length`, `models.length` | `:86` |
| Status | green dot + "ready" | — | static | `:89-93` |
| System prompt row | "System prompt", "optional", "show"/"hide" | toggles `systemOpen`, chevron rotates 90° | `systemOpen` | `:105-118` |
| System textarea | value = default system prompt | edit | `systemPrompt`; placeholder "Give every model the same role and constraints…", rows 2 | `:120-130` |
| Prompt label | "Your prompt" | — | — | `:140` |
| Token estimate | `≈ {tokenEstimate} tokens` | live | `prompt` via formula `:55-58` | `:144` |
| "Use template" menu | 5 `promptTemplates` | selecting sets prompt to `template.prompt` | `prompt` | `:156-181` |
| Prompt textarea | `arenaDemo.prompt` | edit | `prompt`; rows 4, `min-h-28 max-h-64 resize-y`; no `maxLength` | `:182-190` |
| Model chips | 4 chips, name + dot + check circle | toggle; blocked at 2 selected | `selectedIds` via `toggleModel` `:63-72` | `:198-250` |
| Min hint | "{n} selected · min 2" | — | `selectedIds.length` | `:198` |
| Locked chip | `aria-disabled`, `title="Keep at least two models selected"`, `cursor-not-allowed` | click ignored | `atMinimum = selectedIds.length <= 2` `:60` | `:204-214` |
| Temperature | label, value `toFixed(2)` | slider 0–2, step 0.05 | `temperature` | `:260-273` |
| Max tokens | label + numeric input, `inputMode="numeric"` | strips non-digits `replace(/[^0-9]/g,"")` | `maxTokens` | `:284-292` |
| Run button | "Run comparison" + ⌘ ↵ | submit → `preventDefault` → nothing | — | `:74`, `run-comparison-button.tsx:20-44` |

Validation rules: only the min-2 model rule (`:60-72`) and max-token digit stripping. **No prompt-length limit, no max-token range check, no empty-prompt check on the Arena page.**

States: the composer has no loading/success/error state. `RunComparisonButton` supports `idle | loading | disabled` (`run-comparison-button.tsx:8-12`), but the Arena passes none, so it is always idle.

### 2.1.2 Summary (`arena/arena-summary.tsx`)

Three `StatCard`s built from `arenaSummary` (`:15-27`): "Fastest" 2.31s / "Cheapest" $0.00029 / "Most tokens" 512. Icons chosen by `item.id` (`:5-9`). No computation; strings come from mock.

### 2.1.3 Results grid (`arena/results-grid.tsx`, client)

- Column count from response count: ≥4 → `xl:grid-cols-4`, 3 → `xl:grid-cols-3`, else 2 (`:30-35`); base `md:grid-cols-2`.
- Mobile tab strip (`md:hidden`): one pill per response with status dot colour (`streaming bg-steel`, `done bg-success`, `error bg-error`), trophy if winner, counter `activeIndex+1/n` (`:38-46`, `:74-102`).
- Tapping a pill calls `scrollToCard(index)` → `scrollIntoView({behavior:"smooth", inline:"center", block:"nearest"})` (`:48-59`).
- `onScroll` recomputes active index as `Math.round(scrollLeft / clientWidth)` clamped to `0..n-1` (`:61-70`).
- Each card is `ResultCard` with `isWinner={response.modelId === winnerModelId}` (`:125-131`).

### 2.1.4 Result card (`shared/result-card.tsx`, client)

| Element | Behaviour | Line |
|---|---|---|
| Header badge | `ModelBadge` name only (no provider text) | `:183-189` |
| Status pill | Streaming / Done / Error | `:190` |
| "Winner" badge | gold pill with trophy when `isWinner` | `:194`, `:57-65` |
| Copy button | writes answer (or error text) to clipboard, icon becomes check for 1600 ms | `:198-210`, `:162-170` |
| Expand button | opens `Dialog` max-w-3xl, max-h-85dvh, body + metrics | `:222-260` |
| Helpful button | local toggle only, no persistence | `:261-280` |
| Body | error panel + Retry, or paragraphs (+ code block) | `:92-144` |
| Error Retry button | **no onClick** | `:106-114` |
| Footer metrics | latency, tokens in/out, cost, tok/s | `:66-89`, `:288-290` |
| Body scroller | `max-h-[19rem]` with overflow-y | `:283` |

States rendered: `done` (plain paragraphs), `streaming` (paragraphs + blinking cursor after last paragraph), `error` (error text + non-working Retry). Multiple `streaming` cards are not simulated over time; the mock is static (`arenaDemo.responses[1].status = "streaming"`).

### 2.1.5 UI-states preview (`arena/arena-states-preview.tsx`, client)

Dev-only block titled "UI states / Dev preview". Dropdown options `empty` and `loading` (`:17-20`). Empty renders `EmptyState` "No responses yet"; loading renders `ResultsSkeleton` (3 cards). Footer shows three static run buttons: idle, loading, disabled (`:150-156`).

---

## 2.2 `/judge` — Judge

File: `app/judge/page.tsx:8-15`. Header: "Judge" / "Let a model score the answers".

`JudgeView` (`judge/judge-view.tsx:20-120`), client, order:

1. `JudgeConfig` (`:44-54`) with `models`, `judgeCriteria`, `defaultJudgeModelId=judgeVerdict.judgeModelId` (`"gemini-2.5-flash"`), inline `defaultSystemPrompt` (`:22-23`), `defaultActiveCriteria=["accuracy","clarity","conciseness"]`, `running`, `onRun={() => setRunning(true)}`.
2. `SourceAnswers answers={judgeSourceAnswers}` (`:56`).
3. Verdict section (`:58-115`):
   - header "Verdict", sub-line `jdg_01HZXQ4M8K · gemini-2.5-flash judged · 86% confidence` (`:60-69`), gold pill "{winner} wins" (`:70-73`).
   - while `running`: `JudgeResultsSkeleton` (`:76-78`).
   - else: `CriteriaRadar`, `Leaderboard` (`:80-90`), ranked `JudgeCard`s in 2 columns (`:92-110`), `RawJsonPanel` (`:113`).
4. `JudgeStatesPreview` (`:117`).

Fake judge timer: `useEffect` sets `running` false after **1600 ms** (`:27-33`). Clicking "Run judge" only toggles this timer; inputs are not sent anywhere.

### 2.2.1 Judge config (`judge/judge-config.tsx`, client)

| Element | Text | Behaviour | State | Line |
|---|---|---|---|---|
| Title | "Judge configuration" | — | — | `:84` |
| Sub-line | "{a} of 5 criteria · {w}% weight" | recomputed from active weights | `activeCriteria`, `weights` | `:87` |
| Status | "ready" | static | — | `:90-94` |
| Judge model select | 4 models | sets judge model | `judgeModelId` default `gemini-2.5-flash` | `:104-120` |
| Badge + note | model badge, "reads 4 answers" | — | `models.length` | `:121-128` |
| Rubric chips | Accuracy, Clarity, Conciseness, Creativity, Safety | toggle; cannot remove last one (`length === 1` guard) | `activeCriteria` | `:135-165` |
| Weight sliders | per active criterion, value `Math.round(weight*100)%` | 0–100 step 5 → `weight = v/100`; initial 0.4/0.25/0.15/0.1/0.1 | `weights` | `:170-200` |
| System prompt row | "Judge system prompt", "optional", show/hide | toggles textarea | `systemOpen` | `:208-232` |
| System textarea | default strict-evaluator prompt | edit | `systemPrompt` | `:233-241` |
| Footer note | "weights are normalised · output is strict JSON" | static, **contradicts reality** | — | `:246` |
| Run judge button | "Run judge" / "Judging…" | `onRun` | `running` | `:247-252`, `run-judge-button.tsx:18-42` |

### 2.2.2 Source answers (`judge/source-answers.tsx`, client)

Header "Source answers", "4 of 4 included", `run_01` (`:47-54`). One row per answer: checkbox, model badge, truncated answer text, "{n} tok" (hidden < sm), chevron expand (`:60-110`). Checking/unchecking only changes local `included` map; it does not change the verdict. Expanding reveals the full answer in a bordered paragraph (`:120-130`).

### 2.2.3 Verdict components

- `Leaderboard` (`judge/leaderboard.tsx:28-140`): sorts by `total` desc (`:35`), bar width `score.total / max * 100%` where `max = ranked[0].total` (`:36`, `:126`), 2-dp total (`:132`), trophy for rank 1, winner row tinted.
- `CriteriaRadar` (`judge/criteria-radar.tsx`): 5 axes (criterion labels), one `Radar` per scored model with provider colour, `fillOpacity 0.1`, animations off (`:43-86`).
- `JudgeCard` (`judge/judge-card.tsx`): rank `#n`, model badge, winner pill, ring showing `total/10*100` with 1-dp number (`:14-50`), criterion chips `toFixed(1)`, strengths/weaknesses lists, reasoning paragraph.
- `RawJsonPanel` (`judge/raw-json-panel.tsx`): collapsed by default (`:78`); "Show"/"Hide" toggles a syntax-coloured `CodeBlock` (regex highlighter `:11-70`), filename `judge-output.json`.

---

## 2.3 `/brochure` — Brochure Generator

File: `app/brochure/page.tsx:8-18`. Header: "Brochure Generator" / "From a URL to a company brochure".

`BrochureView` (`brochure/brochure-view.tsx:12-46`), server component, order:

1. `BrochureUrlBar` (`:17-22`).
2. `StepStepper steps={brochureDemo.steps}` (`:24`).
3. Two-column grid `lg:grid-cols-[minmax(0,1fr)_minmax(0,1.05fr)]`: `SourcePanel` + `BrochurePanel` (`:26-33`).
4. `CallLog entries={brochureDemo.callLog}` (`:35`).
5. `BrochureStatesPreview` (`:37`).

### 2.3.1 URL bar (`brochure/brochure-url-bar.tsx`, client)

Form grid `lg:grid-cols-[minmax(0,1fr)_9.5rem_11rem_auto]` (`:49`). Submit calls `preventDefault()` then `generate()` (`:46-49`), which sets `generating` true for **1500 ms** (`:39-41`).

| Element | Default | Behaviour | Line |
|---|---|---|---|
| URL input | `https://cadencehq.com`, `type="url"` | edits `url`; no URL validation beyond the native input type | `:55-64` |
| Tone select | Professional / Humorous, default Professional | sets `tone` | `:67-79` |
| Model select | 4 models, default `gemini-2.5-flash` | sets `modelId` | `:81-93` |
| Generate button | "Generate" / "Generating…" + spinner | disabled when `generating` or `url.trim().length === 0` | `:95-108` |

Nothing is generated. The stepper, source panel, brochure and call log stay on the demo data.

### 2.3.2 Stepper (`brochure/step-stepper.tsx:11-71`)

Three columns: 1 "Scrape page" (done, "landing page · 812 tokens"), 2 "Pick relevant links" (done, "10 links → 5 relevant"), 3 "Write brochure" (active, "streaming · 1,846 tokens"). Done shows a check; active shows the step id over a `animate-ping` halo; connector line is green only when the previous step is done.

### 2.3.3 Source panel (`brochure/source-panel.tsx`, client)

Header "Source", "scraped from cadencehq.com" (`:47-53`). Tabs:

- "Page content": title, page text in a `max-h-56` scroller, "{n} words · truncated for prompt" (`:69-84`).
- "Links" with counter `5/10` (`:60-67`): 10 rows, checkbox (initial = `link.relevant`), label, url, type badge; "relevant" sparkle pill for the 5 relevant ones (`:96-140`).

Checkbox changes are local only.

### 2.3.4 Brochure panel (`brochure/brochure-panel.tsx`, client)

Header "Brochure", "Professional · gemini-2.5-flash" (`:163-170`). Actions:

| Action | Behaviour | Line |
|---|---|---|
| Copy | markdown of blocks to clipboard; "Copied" for 1600 ms | `:175-186`, `:132-138` |
| `.md` download | Blob `text/markdown;charset=utf-8`, filename `brochure.md` | `:187-199`, `:140-149` |
| Regenerate | spinner for **1400 ms**, content unchanged | `:200-213`, `:151-154` |
| Fullscreen | Dialog 96vw × 92dvh, same blocks | `:215-238` |

Body renders blocks: heading level 1 → `<h3>`, level 2 → `<h4 uppercase>`, paragraph `<p>`, list with gold dots, callout tinted box. A `StreamingCursor` is appended to the **last block only** (`:56`, `:76`, `:90`, `:104`). Footer: "markdown · 8 blocks" and a pulsing dot + "streaming" — always on, even in the final state (`:246-258`).

`blocksToMarkdown` (`:32-47`): h1/h2 → `#`/`##`, paragraph as-is, list → `- item` lines, callout → `> text`, blocks joined with blank lines.

### 2.3.5 Call log (`brochure/call-log.tsx`)

Table columns Call | Model | Tokens in | Tokens out | Latency | Cost, 3 rows, footer totals (sum), "chained calls · 3 steps" (`:45-115`). Latency formatting `>=10000 → 1 dp else 2 dp`; cost `$0` or 4 dp (`:13-19`).

---

## 2.4 `/templates` — Templates

File: `app/templates/page.tsx:7-9`.

`TemplatesView` (`templates/templates-view.tsx:42-…`), client. Page header "Templates" / "Save the prompts you run most, with the variables already spelled out." + "New template" button (`:143-157`).

| Element | Behaviour | State | Line |
|---|---|---|---|
| Search input | filters title, systemPrompt, userPrompt, tags (case-insensitive) | `search` | `:159-172`, `:57-73` |
| Filter chips | All, Summarization, Coding, Writing, Analysis, Translation | `filter` | `:174-193` |
| Grid / list toggle | two icon buttons | `view` default `"grid"` | `:195-224` |
| Result list | sorted pinned first, then `usageCount` desc | derived `visible` | `:76-81` |
| Empty (no templates) | "No templates yet" + create button | — | `:228-243` |
| Empty (no match) | "No templates match" + "Clear filters" | — | `:244-260` |
| Card actions | Pin/unpin, Edit, Duplicate, Delete, "Use in Arena"/"Arena" link to `/` | `templates` array | `template-card.tsx:100-200` |
| New/Edit dialog | `TemplateDialog` | `editor` | `:262-275` |
| Delete dialog | `DeleteTemplateDialog` | `deleting` | `:277-290` |

Create/duplicate/delete are local array mutations; ids from `tpl_${Math.random().toString(36).slice(2,9)}` (`:39-41`). Duplicate appends " copy", `pinned:false`, `lastUsed:"never"`, `usageCount:0` (`:93-106`). Edit sets `lastUsed:"just now"` (`:112-118`).

### 2.4.1 Template card (`templates/template-card.tsx`)

Grid card: title, pin star, tags, system prompt clamped to 3 lines, "last used {lastUsed}" and "{usageCount} uses", footer "Use in Arena" link + kebab. List row: title, tags, one-line prompt, last used/uses (≥ sm), pin, "Arena" button, kebab. Kebab menu: Edit / Duplicate / Delete (destructive) (`:60-84`).

### 2.4.2 Template dialog (`templates/template-dialog.tsx`, client)

Fields: Name (`maxLength={80}`), Tags (Enter or comma adds; blur adds; duplicates case-insensitive; removable chips), System prompt (rows 4), User prompt (rows 3) with `{{variable}}` hint. Right column is a live preview: title or "Untitled template", tag chips, system and user text with `{{…}}` highlighted via `text.split(/(\{\{[^}]+}\})/g)` (`:16-35`).

Validation: `canSave = title.trim().length > 0 && systemPrompt.trim().length > 0` (`:85`); save is disabled otherwise (`:282`). User prompt is optional. Submit trims all fields (`:99-110`).

---

## 2.5 `/history` — History

File: `app/history/page.tsx:7-9`.

`HistoryView` (`history/history-view.tsx:64-…`), client. Header "History" / "Every run is recorded with its prompt, lineup, spend and verdict." Actions: Export dropdown with label "Export {filtered.length} runs" and items JSON, CSV (`:148-180`). **Neither item has a handler.**

| Element | Behaviour | State | Line |
|---|---|---|---|
| Search | matches `title + " " + prompt`, resets page to 1 | `search` | `:180-190`, `:74-90` |
| Model filter | multi-select checkbox menu over 4 models; "Clear models" | `modelFilter` (any overlap matches) | `:192-234`, `:80-87` |
| Mode select | All modes / Compare / Judge / Brochure | `mode` | `:236-258` |
| Date button | label "Last 30 days", no handler | — | `:260-264` |
| Sort select | Newest, Oldest, Cost, Tokens | `sort` | `:266-285` |
| Bulk bar | shown when `selected.length > 0`: "{n} selected", Clear, Delete | `selected` | `:287-318` |
| Delete | removes selected from local `runs` | `setRuns` | `:133-136` |
| Table / cards | `HistoryList` | `pageRuns` | `:349-356` |
| Footer | "Showing {start}–{end} of {n}", Previous, page numbers, Next | `page` | `:358-402` |
| Empty history | "No run history yet" | `runs.length === 0` | `:320-327` |
| No matches | "No runs match these filters" + "Clear filters" | `filtered.length === 0` | `:328-346` |

Pagination constant `pageSize = 8` (`:62`); `pageCount = Math.max(1, ceil(filtered/8))` (`:106`). 12 mock runs → 2 pages.

Sorting (`:92-103`): Oldest/Newest by `createdAt.localeCompare`; Cost by `costUsd` desc; Tokens by `(tokensIn+tokensOut)` desc.

`HistoryList` (`history/history-list.tsx`): desktop table columns checkbox, Prompt (title + prompt, link to `/history/{id}`), Mode, Models (provider dots, title tooltip), Winner (trophy + badge or "—"), Tokens (`tokensIn+tokensOut` with `toLocaleString`), Cost (4 dp), When (`relativeDate`, `title` = ISO), chevron link. Mobile: cards with checkbox, title, prompt, mode, dots, winner, "n tok", cost, relative date (`:64-200`). "Select all" only selects the current page (`history-view.tsx:120-131`).

---

## 2.6 `/history/[id]` — Run detail

File: `app/history/[id]/page.tsx`. Server component, async.

- `export const instant = false` (`:31`); `generateStaticParams()` from `historyRuns` (`:33-36`); `generateMetadata` returns `run.title` or "Run not found" (`:38-46`).
- `notFound()` when id is not in `historyRuns` (`:67-70`).
- **Every valid id renders the same content**: `const detail = historyRunDetail` (`:72`), which is `run_01`'s data (`mocks/data.ts:1130-1139`).

Layout order:

1. Breadcrumb "History > {run.id}" (`:92-110`).
2. Title, date (`Intl.DateTimeFormat en-US, dateStyle medium, timeStyle short, timeZone UTC` `:48-54`), mode pill, id (`:112-128`). Buttons: "Re-run in Arena" link to `/` (`:130-140`) and "Delete" (`:141-150`, **no handler**).
3. Prompt card: two `CodeBlock`s, `system.txt` and `user.txt` (`:153-177`).
4. Four `StatCard`s (`:179-192`): Total tokens (`in+out`), Total cost (4 dp), Avg latency `(sum / count / 1000).toFixed(2)s`, Winner (model name or "—").
5. Responses: `ResultCard` grid, winner highlighted (`:194-228`).
6. Judge result: heading with `judgeVerdict.id` and confidence (`:230-234`); if a score exists for the detail winner, a `JudgeCard` rank 1 plus a "Why this one won" card with reasoning and "Open full verdict" link to `/judge` (`:236-263`); else "No judge verdict was recorded for this run." (`:264-268`).

Totals reduce (`:76-85`): sum of `tokensIn`, `tokensOut`, `costUsd`, `latencyMs`.

---

## 2.7 `/dashboard` — Dashboard

File: `app/dashboard/page.tsx:7-9`.

`DashboardView` (`dashboard/dashboard-view.tsx:36-…`), client. Header "Dashboard" / "Usage, spend and judge agreement across every run." Actions: segmented 7d/30d/90d group (`:57-78`, `aria-pressed`, default 7d) and a refresh icon button (`:79-92`).

Fake refresh: `loading` true for **1200 ms** (`:40-46`), during which the whole body is replaced by `DashboardSkeleton` (`:96`).

Stat cards (hardcoded strings, `:100-139`):

| Label | Value | Hint | Delta | Sparkline |
|---|---|---|---|---|
| Total runs | `128` | `{range} · 4 workspaces` | 18.2% up positive | `dashboardSparkline.runs` |
| Total tokens | `1.84M` | `72% output` | 12.4% up neutral | `.tokens` |
| Total cost | `$4.54` | `Budget $12.00` | 8.6% up negative | `.cost` |
| Avg latency | `3.42s` | `Fastest: gemini` | 9.8% down positive | `.latency` |

Charts (`dashboard/charts.tsx`):
- "Cost per model" bars from `modelUsage.costUsd` (2 dp), provider colours (`:118-172`).
- "Latency over time" 4 lines from `dashboardLatencySeries.values`; y label `s` (`:174-235`).
- "Tokens in vs out" stacked bars from `dashboardModelTokens / 1000` rounded (`:237-300`).
- "Win rate per model" horizontal bars from `dashboardWinRates.winRate`, domain 0–100, first row highlighted (`:302-380`).

Bottom: `RecentRuns` = first 5 of `historyRuns` (`dashboard-panels.tsx:28`), each linking to `/history/{id}` with relative date, tokens, mode pill, cost 4 dp; "View all" → `/history`. `InsightCard` shows cheapest/fastest models with `modelUsage` cost/latency and the fixed body text (`dashboard-panels.tsx:80-160`).

`range` changes only the "{range} · 4 workspaces" hint; charts do not change.

---

## 2.8 `/settings` — Settings

File: `app/settings/page.tsx:8-21`. Header "Settings" / "Providers, defaults and pricing for every run in this workspace."

`SettingsView` (`settings/settings-view.tsx:30-…`), client. Five sections (`:21-27`): Providers, Defaults, Pricing, Appearance, Danger zone.

| Element | Behaviour | State | Line |
|---|---|---|---|
| Desktop side nav | vertical buttons, active tinted | `section` default `"providers"` | `:48-84` |
| Mobile chips | horizontal scroll pills | same | `:86-110` |
| Section body | keyed by `resetKey` so Discard remounts and resets local state | `resetKey` | `:112-119` |
| Dirty tracking | every section except Danger calls `onDirty` | `dirty` | `:32-33` |
| Save | clears dirty, `toast.success("Settings saved")` | — | `:43-46` |
| Discard | `resetKey+1`, dirty false | — | `:38-41` |
| Save bar | sticky when dirty: "Unsaved changes", Discard, "Save changes" | `save-bar.tsx:16-45` |

### 2.8.1 Providers (`settings/providers-section.tsx`, client)

Four cards from `providerSettings` (`:29-33`). Each: provider dot + label + status dot/label (`Connected`, `Not configured`, `Unreachable`, `:29-33`), note, Enabled/Paused switch, Base URL input, Model input, API key password input with eye toggle (or "No API key needed — expects a local server at localhost:11434" for Ollama), helper "in the model lineup"/"excluded from new runs", and "Test connection" button (`:54-190`).

Test connection: `testing` true for **1400 ms**, no result (`:50-53`). Status label never changes from the mock. Key input uses `defaultValue={setting.apiKeyMasked}` and `onChange={onDirty}` (`:138-141`) — the value is never read.

### 2.8.2 Defaults (`settings/defaults-section.tsx`, client)

System prompt textarea (rows 4), temperature slider 0–2 step 0.05, "Default max tokens" (digits only), and 4 default-model chips (toggle, no min-2 rule here). Count "{n} of 4 selected". All changes mark dirty (`:20-33`).

### 2.8.3 Pricing (`settings/pricing-section.tsx`, client)

Table per model: name + dot, editable "Input / 1M" and "Output / 1M" (prefix `$`), context `formatContext` → `Math.round(tokens/1000)k` for ≥1000 (`:29-31`). Input sanitizer keeps digits and dots only (`:42-49`). Header "4 models · editable".

### 2.8.4 Appearance (`settings/appearance-section.tsx`, client)

Three cards: Dark ("Gold on navy — the default"), Light ("Navy accents on paper"), System ("Follow the OS setting"). Selecting calls `setTheme(id)` and `onDirty`. Note: `next-themes` is configured with `enableSystem={false}` (`theme-provider.tsx:12`), so choosing "System" applies the class `system`, which matches neither `:root/.dark` nor `.light` and falls back to the dark `:root` tokens. Active state uses `mounted && theme === id` (`:99-150`).

### 2.8.5 Danger zone (`settings/danger-section.tsx`, client)

Two rows: "Clear history" and "Reset settings", each opening a confirm dialog. Confirm only shows a toast: "Run history cleared" / "Settings reset to defaults" (`:149`, `:157`). No data changes.

---

## 2.9 Page-level loading / error states

| File | Content |
|---|---|
| `app/loading.tsx:3-5` | `PageSkeleton blocks={["panel","cards"]}` |
| `app/judge/loading.tsx:3-5` | `PageSkeleton blocks={["panel","table"]}` |
| `app/brochure/loading.tsx:3-5` | `PageSkeleton blocks={["panel","cards","table"]}` |
| `app/templates/loading.tsx:3-5` | `["panel","cards"]` |
| `app/history/loading.tsx:3-5` | `["panel","table"]` |
| `app/history/[id]/loading.tsx:3-5` | `["panel","stats","cards"]` |
| `app/dashboard/loading.tsx:3-5` | `["stats","charts","table"]` |
| `app/settings/loading.tsx:3-5` | `["panel","panel"]` |
| `app/error.tsx:8-45` | "Something went wrong on this page", "The view failed to render. Nothing was sent to a model, so no tokens were spent.", "Try again" (`reset`), "Back to Arena", reference `error.digest ?? "local"` |
| `app/global-error.tsx:3-70` | Inline-styled fatal page "The app could not load", "Reload the app" (`reset`) |
| `app/not-found.tsx:6-30` | "Page not found" + Arena / history links |
| `app/history/[id]/not-found.tsx:7-25` | "Run not found" + back to history |

`PageSkeleton` (`shared/page-skeleton.tsx:5-11`) supports blocks `stats | cards | charts | table | panel`; default `["cards"]`.

## 2.10 Complete list of fake timers / simulated behaviour

| File:line | Delay | What it fakes |
|---|---|---|
| `arena/arena-states-preview.tsx` + `run-comparison-button.tsx:8-44` | none | static loading/disabled button variants |
| `judge/judge-view.tsx:31` | 1600 ms | judge run |
| `brochure/brochure-url-bar.tsx:40` | 1500 ms | generate brochure |
| `brochure/brochure-panel.tsx:153` | 1400 ms | regenerate brochure |
| `settings/providers-section.tsx:52` | 1400 ms | test connection |
| `dashboard/dashboard-view.tsx:44` | 1200 ms | dashboard refresh |
| `shared/result-card.tsx:168` | 1600 ms | "Copied" feedback reset |
| `brochure/brochure-panel.tsx:135` | 1600 ms | "Copied" feedback reset |
