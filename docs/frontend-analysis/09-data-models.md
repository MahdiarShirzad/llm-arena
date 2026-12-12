# 09 — Data models

Entities are derived from `mocks/data.ts` types plus the fields the UI reads. PostgreSQL syntax is used for types. "Nullable" means the current UI tolerates `null`/missing.

## 1. Enumerations

| Name | Values | Source |
|---|---|---|
| `model_provider` | `openai`, `gemini`, `deepseek`, `ollama` | `data.ts:6` |
| `run_status` | `streaming`, `done`, `error` | `data.ts:59` |
| `run_mode` | `Compare`, `Judge`, `Brochure` | `data.ts:934` |
| `provider_status` | `connected`, `not_configured`, `unreachable` | `data.ts:1217` |
| `brochure_tone` | `Professional`, `Humorous` | `data.ts:593` |
| `brochure_link_type` | `About`, `Careers`, `Pricing`, `Product`, `Blog`, `Docs` | `data.ts:595` |
| `brochure_step_status` | `done`, `active`, `pending` | `data.ts:611` |
| `judge_criterion` | `accuracy`, `clarity`, `conciseness`, `creativity`, `safety` | `data.ts:328` |
| `brochure_block_kind` | `heading`, `paragraph`, `list`, `callout` (plus `level` 1\|2 only for headings) | `data.ts:620` |
| `template_category` | `Engineering`, `Data`, `Product`, `Evaluation` | `data.ts:86` |

`run_mode` and `brochure_tone` are TitleCase strings in the UI; store them exactly or map explicitly.

## 2. `models`

Source: `Model` (`data.ts:8-18`), `models` (`data.ts:20-57`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `text` PK | no | model slug, e.g. `gpt-4o-mini` |
| `provider` | `model_provider` | no | |
| `provider_label` | `text` | no | duplicated display name: OpenAI / Gemini / DeepSeek / Ollama (`data.ts:12`) |
| `name` | `text` | no | shown on chips, badges, tables |
| `price_per_1m_input` | `numeric(12,6)` | no | USD per 1M input tokens |
| `price_per_1m_output` | `numeric(12,6)` | no | USD per 1M output tokens |
| `context_window` | `integer` | no | tokens; shown as `128k` by `formatContext` |
| `enabled` | `boolean` | no | **not in the type**; inferred from `ProviderSetting.enabled` (`data.ts:1219-1229`). The UI currently never filters models by enabled state |
| `provider_model_name` | `text` | yes | the provider-side identifier. Today `ProviderSetting.modelName` holds it (`data.ts:1226`), while `Model.id` doubles as the API model name |

Indexes: PK `id`; index on `provider`.

Relationships: one model → many `run_responses`, `judge_scores`, `brochure_call_log_entries`; one model → one `providers` row by provider.

## 3. `providers`

Source: `ProviderSetting` (`data.ts:1219-1229`), `providerSettings` (`data.ts:1231-1272`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `provider` | `model_provider` PK | no | one row per provider |
| `label` | `text` | no | OpenAI / Gemini / DeepSeek / Ollama |
| `enabled` | `boolean` | no | "in the model lineup" vs "excluded from new runs" (`providers-section.tsx:176-178`) |
| `base_url` | `text` | no | e.g. `https://api.openai.com/v1` |
| `api_key_encrypted` | `text` | yes | null for Ollama (`data.ts:1264`) |
| `api_key_masked` | `text` | yes | display string `sk-••••••••••••4f2a`; must never be the real key |
| `model_name` | `text` | no | default model for this provider |
| `status` | `provider_status` | no | |
| `note` | `text` | yes | e.g. "Key verified 3 minutes ago" |
| `last_checked_at` | `timestamptz` | yes | **not in the type**; the note implies it |
| `last_check_latency_ms` | `integer` | yes | **not in the type**; test endpoint should return it |

Indexes: PK `provider`.

## 4. `workspace_settings` (single row)

Source: `SettingsDefaults` (`data.ts:1274-1279`), `settingsDefaults` (`data.ts:1281-1289`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `integer` PK | no | always 1 |
| `system_prompt` | `text` | no | `""` allowed? The Arena defaults from `arenaDemo` instead |
| `temperature` | `numeric(3,2)` | no | 0–2, step 0.05 |
| `max_tokens` | `text` | no | **string in the type** (`"1024"`); store integer and adapt, or keep text to match |
| `model_ids` | `text[]` | no | default lineup; UI does not enforce ≥ 2 here |
| `budget_usd` | `numeric(10,2)` | yes | dashboard hint "Budget $12.00" is hardcoded (`dashboard-view.tsx:122`) — no field exists |
| `updated_at` | `timestamptz` | no | not used by UI |

## 5. `prompt_templates` (Arena dropdown)

Source: `PromptTemplate` (`data.ts:88-95`), `promptTemplates` (`data.ts:97-148`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `text` PK | no | `tpl_architecture_review` |
| `title` | `text` | no | |
| `description` | `text` | no | |
| `category` | `template_category` | no | stored but **never displayed** in the Arena menu (`arena-composer.tsx:169-179` shows title + description only) |
| `prompt` | `text` | no | may contain `{{var}}` |
| `tags` | `text[]` | no | not displayed |
| `sort_order` | `integer` | yes | menu order is array order today |

## 6. `templates` (library)

Source: `LibraryTemplate` (`data.ts:819-829`), `libraryTemplates` (`data.ts:831-932`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `text` PK | no | `tpl_ticket_triage`; **can collide with `prompt_templates.id`** (`tpl_sql_tune` exists in both) |
| `title` | `text` | no | max 80 chars in the dialog (`template-dialog.tsx:128`) |
| `tags` | `text[]` | no | free strings; filters only match the 5 `TemplateFilterTag` values |
| `system_prompt` | `text` | no | required by `canSave` (`:85`) |
| `user_prompt` | `text` | no | may be empty |
| `last_used_label` | `text` | no | human string `"2 hours ago"`, `"never"`, `"just now"` |
| `last_used_at` | `timestamptz` | yes | **missing**; needed if you want a real relative label |
| `usage_count` | `integer` | no | |
| `pinned` | `boolean` | no | ordering: pinned first, then usage desc |
| `created_at` / `updated_at` | `timestamptz` | yes | **missing** |

Indexes: PK `id`; `(pinned desc, usage_count desc)`; GIN on `tags` if you filter server-side.

## 7. `runs`

Source: `HistoryRun` (`data.ts:936-949`) + `HistoryRunDetail` (`data.ts:1119-1128`) + `ArenaDemo` (`data.ts:228-236`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `text` PK | no | `run_01` |
| `title` | `text` | no | list title; generated for compare runs |
| `prompt` | `text` | no | user prompt |
| `system_prompt` | `text` | no | exists on detail only (`data.ts:1125`), not on `HistoryRun` |
| `mode` | `run_mode` | no | |
| `model_ids` | `text[]` | no | lineup order; used for model dots and `"{n} models"` (`history/[id]/page.tsx:160`) |
| `winner_model_id` | `text` FK → models.id | yes | absent for Brochure and some error runs |
| `tokens_in` | `integer` | no | run total |
| `tokens_out` | `integer` | no | |
| `cost_usd` | `numeric(12,6)` | no | |
| `latency_ms` | `integer` | yes | **not in `HistoryRun`**; the detail page sums response latencies instead (`history/[id]/page.tsx:76-85`) |
| `status` | `run_status` | no | |
| `created_at` | `timestamptz` | no | ISO UTC |
| `temperature` | `numeric(3,2)` | yes | **missing** from every run type, but it is a request parameter |
| `max_tokens` | `integer` | yes | **missing** |
| `judge_verdict_id` | `text` FK | yes | link to the verdict (UI fetches it separately) |
| `error` | `text` | yes | run-level error text; no type field |

Indexes: PK `id`; `(created_at desc)` for the default list order; `(mode)`; GIN on `model_ids` if you filter by model; `(status)` for cleanup jobs.

## 8. `run_responses`

Source: `ModelResponse` (`data.ts:76-84`), `ModelMetrics` (`data.ts:61-68`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `bigserial` PK | no | not exposed |
| `run_id` | `text` FK → runs.id | no | ON DELETE CASCADE |
| `model_id` | `text` FK → models.id | no | |
| `response` | `text` | no | `""` for errors |
| `status` | `run_status` | no | per-model |
| `error` | `text` | yes | human sentence shown in the card |
| `latency_ms` | `integer` | no | total response time; error mock uses 30000 |
| `tokens_in` | `integer` | no | |
| `tokens_out` | `integer` | no | |
| `cost_usd` | `numeric(12,6)` | no | |
| `tokens_per_second` | `numeric(8,2)` | no | stored value; currently inconsistent with `tokens_out / latency` |
| `code_language` | `text` | yes | optional separate snippet |
| `code_filename` | `text` | yes | |
| `code_body` | `text` | yes | |
| `ttft_ms` | `integer` | yes | **missing**; the summary hint says "first token" |
| `created_at` | `timestamptz` | no | |

Unique index `(run_id, model_id)` — the UI keys cards by `modelId` (`results-grid.tsx:121`); duplicates would render twice. Index on `model_id`.

## 9. `judge_verdicts`

Source: `JudgeVerdict` (`data.ts:431-442`), `judgeVerdict` (`data.ts:444-591`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `text` PK | no | `jdg_01HZXQ4M8K` |
| `run_id` | `text` FK → runs.id | yes | inferred from `rawJson.prompt_id` = `run_01`; the typed `JudgeVerdict` has **no** runId |
| `judge_model_id` | `text` FK → models.id | no | |
| `prompt` | `text` | no | duplicated copy of the run prompt |
| `winner_model_id` | `text` FK → models.id | no | |
| `confidence` | `numeric(4,3)` | no | 0–1, displayed as percent |
| `duration_ms` | `integer` | no | |
| `cost_usd` | `numeric(12,6)` | no | mock value contradicts the price table (06 §6.2.2) |
| `raw_json` | `text` | no | the model's raw output string, shown verbatim |
| `system_prompt` | `text` | yes | user-editable judging prompt; **not stored in the type** |
| `active_criteria` | `text[]` | yes | **missing**; the config sends it |
| `weights` | `jsonb` | yes | rubric weights; duplicated in `judge_rubric` |
| `created_at` | `timestamptz` | no | |

Indexes: PK `id`; `(run_id)`; unique `(run_id)` if one verdict per run (the UI shows one).

## 10. `judge_rubric_weights`

Source: `JudgeRubricWeight` (`data.ts:425-429`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `verdict_id` | `text` FK → judge_verdicts.id | no | PK part, cascade |
| `criterion_id` | `judge_criterion` | no | PK part |
| `label` | `text` | no | display label duplicated |
| `weight` | `numeric(4,3)` | no | 0–1 |

## 11. `judge_scores`

Source: `JudgeScore` (`data.ts:414-423`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `verdict_id` | `text` FK | no | PK part |
| `model_id` | `text` FK | no | PK part |
| `total` | `numeric(4,2)` | no | weighted, 0–10 |
| `criteria` | `jsonb` | no | `{accuracy, clarity, conciseness, creativity, safety}` each 0–10 |
| `strengths` | `text[]` | no | 2–3 items in the mock |
| `weaknesses` | `text[]` | no | 2–3 items |
| `reasoning` | `text` | no | one paragraph |

Indexes: PK `(verdict_id, model_id)`; `(verdict_id, total desc)` for the leaderboard.

Note: `criteria` as `jsonb` is convenient but a `judge_scores_criteria` table (`verdict_id, model_id, criterion_id, score`) gives you per-criterion queries. The radar needs all criteria per model, so `jsonb` is simpler.

## 12. `run_source_answers`

Source: `JudgeSourceAnswer` (`data.ts:376-381`), `judgeSourceAnswers` (`data.ts:383-412`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `run_id` | `text` FK | no | PK part |
| `model_id` | `text` FK | no | PK part |
| `answer` | `text` | no | may differ from `run_responses.response` (the mock does) |
| `token_count` | `integer` | no | |
| `included` | `boolean` | no | default inclusion when opening `/judge` |

Better: derive from `run_responses` and store only `included` per (run, model). The mock keeps a separate, shorter answer text, so a separate column/table is the faithful choice.

## 13. `brochures`

Source: `BrochureDemo` (`data.ts:636-646`), `brochureDemo` (`data.ts:648-810`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `text` PK | no | **missing from the type**; needed for `GET /api/brochures/{id}` |
| `url` | `text` | no | absolute URL |
| `tone` | `brochure_tone` | no | |
| `model_id` | `text` FK | no | writer model |
| `page_title` | `text` | no | |
| `page_content` | `text` | no | full scraped text (the UI says "truncated for prompt") |
| `status` | `run_status` | yes | **missing**; stepper status is per step |
| `total_cost_usd` | `numeric(12,6)` | yes | **missing**; the panel sums call-log costs client-side |
| `created_at` | `timestamptz` | yes | **missing**; `/history` has brochure runs with timestamps |

Indexes: PK `id`; `(created_at desc)`; `(url)`.

## 14. `brochure_steps`

Source: `BrochureStep` (`data.ts:613-618`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `brochure_id` | `text` FK | no | PK part, cascade |
| `step_id` | `integer` | no | PK part; `1..3` |
| `title` | `text` | no | "Scrape page" / "Pick relevant links" / "Write brochure" |
| `detail` | `text` | no | human string with token counts |
| `status` | `brochure_step_status` | no | |

The stepper is hardcoded to 3 columns (`step-stepper.tsx:13`); more steps would overflow the grid.

## 15. `brochure_links`

Source: `BrochureLink` (`data.ts:603-609`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `text` PK | no | `lnk_about` |
| `brochure_id` | `text` FK | no | |
| `label` | `text` | no | |
| `url` | `text` | no | in the mock these are **relative** (`/about`) while the brochure URL is absolute |
| `type` | `brochure_link_type` | no | drives the badge colour map (`source-panel.tsx:19-26`) |
| `relevant` | `boolean` | no | initial checkbox state; 5 of 10 true |
| `position` | `integer` | yes | list order |

Index: `(brochure_id, position)`.

## 16. `brochure_blocks`

Source: `BrochureBlock` (`data.ts:620-624`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `bigserial` PK | no | |
| `brochure_id` | `text` FK | no | |
| `position` | `integer` | no | render order; unique per brochure |
| `kind` | `brochure_block_kind` | no | |
| `level` | `smallint` | yes | only for `heading`, 1 or 2 |
| `text` | `text` | yes | heading/paragraph/callout |
| `items` | `text[]` | yes | only for `list` |

Constraint: exactly one of `text`/`items` is set, matching `kind`. Index `(brochure_id, position)`.

## 17. `brochure_call_log`

Source: `BrochureCallLogEntry` (`data.ts:626-634`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `id` | `text` PK | no | `call_1` |
| `brochure_id` | `text` FK | no | |
| `call` | `text` | no | tool/step name: `fetch_page_content`, `select_relevant_links`, `generate_brochure` |
| `model_id` | `text` FK | no | |
| `tokens_in` | `integer` | no | |
| `tokens_out` | `integer` | no | |
| `latency_ms` | `integer` | no | summed for the footer |
| `cost_usd` | `numeric(12,6)` | no | |
| `created_at` | `timestamptz` | yes | **missing**; needed to order calls |

Index `(brochure_id, created_at)`.

## 18. `run_feedback`

No type exists. Inferred from the Helpful button (`result-card.tsx:261-280`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `run_id` | `text` FK | no | PK part |
| `model_id` | `text` FK | no | PK part |
| `helpful` | `boolean` | no | toggle |
| `created_at` | `timestamptz` | no | |

## 19. `usage_daily` (optional, unused by UI)

Source: `UsagePoint` (`data.ts:150-158`), `usageSeries` (`data.ts:160-175`).

| Column | Type | Null | Notes |
|---|---|---|---|
| `date` | `date` PK | no | one row per day |
| `runs` | `integer` | no | |
| `tokens` | `integer` | no | **thousands** in the mock (41–241); store absolute tokens and divide for display |
| `cost_usd` | `numeric(12,6)` | no | |
| `p50_latency_ms` | `integer` | no | |

No component imports this dataset, so it can wait.

## 20. Relationships

```
models 1 ──< run_responses >── 1 runs
models 1 ──< judge_scores  >── 1 judge_verdicts
runs   1 ─── 1 judge_verdicts            (optional; 0 or 1)
judge_verdicts 1 ──< judge_rubric_weights
runs   1 ──< run_source_answers
runs   1 ──< run_feedback
runs   1 ──< brochures                   (mode = Brochure; or brochures.run_id nullable)
brochures 1 ──< brochure_steps
brochures 1 ──< brochure_links
brochures 1 ──< brochure_blocks
brochures 1 ──< brochure_call_log
providers 1 ─── 1 models (by provider, not enforced in the mock)
workspace_settings (single row)
prompt_templates (standalone)
templates (standalone)
```

Judges use models too: `judge_verdicts.judge_model_id → models.id`. A model may be both an answerer and a judge.

## 21. Fields the UI shows but no type defines

| Shown field | Where shown | Missing from |
|---|---|---|
| `modelIds` on the run detail page ("system + user · {n} models") | `history/[id]/page.tsx:160` (value from the **list** item, not the detail object) | `HistoryRunDetail` (`data.ts:1119-1128`) |
| Run-level average latency stat | computed from responses, not stored | `HistoryRun` has no `latencyMs` |
| `relativeDate` on the detail page | not shown there; list shows it | `HistoryRunDetail` |
| `run.status` in the detail header | not shown; list shows status only via filtering | `HistoryRunDetail` |
| Brochure id | needed for links/API | `BrochureDemo` |
| Brochure `createdAt` | History brochure rows have it; brochure page does not show it | `BrochureDemo` |
| Brochure totals (cost, latency) | footer and call-log totals computed client-side | `BrochureDemo` |
| Provider "last checked" | note text only | `ProviderSetting` |
| Budget `$12.00` | `dashboard-view.tsx:122` | any type |
| Dashboard "4 workspaces" | `dashboard-view.tsx:107` | any type (no workspace entity exists anywhere) |
| `fastest: gemini` | `dashboard-view.tsx:131` | any type |
| Judge `runId` | implied by `rawJson.prompt_id` | `JudgeVerdict` |
| Judge active criteria / weights as sent by the config | `judge-config.tsx` local state | `JudgeVerdict` (`rubric` covers weights but not which are active) |
| `flags` per score | only inside `rawJson` | `JudgeScore` |
| `usage` (input/output/cost) for the judge | only inside `rawJson` | `JudgeVerdict` has a single `costUsd` |
| `ttftMs` | summary hint "first token" | `ModelMetrics` |
| `model.enabled` | settings provider switch | `Model` |

Every item in this table is a place where the backend must either add a field or compute the value, and the frontend type must be extended.
