# 03 — Types

All type declarations in `apps/web/src`. No zod schema, no enums, no runtime validators exist. Types are erased at build time; the backend must enforce them itself.

"Used by" lists the pages/components that import or receive the type.

---

## 3.1 Models and responses (`src/mocks/data.ts`)

### `ModelProvider` — `mocks/data.ts:6`

```ts
export type ModelProvider = "openai" | "gemini" | "deepseek" | "ollama";
```

Used by: `Model`, `ModelUsage`, `ProviderSetting`, `model-badge.tsx`, `/settings` providers & pricing, `/dashboard` charts, `/` chips, `/judge`, `/brochure`.

### `Model` — `mocks/data.ts:8-18`

```ts
export type Model = {
  id: string;
  provider: ModelProvider;
  providerLabel: string;
  name: string;
  /** USD per 1M input tokens */
  pricePer1mInput: number;
  /** USD per 1M output tokens */
  pricePer1mOutput: number;
  contextWindow: number;
};
```

Used by: `/`, `/judge`, `/brochure`, `/history`, `/history/[id]`, `/dashboard`, `/settings`, `shared/model-badge.tsx`, `shared/result-card.tsx`.

### `RunStatus` — `mocks/data.ts:59`

```ts
export type RunStatus = "streaming" | "done" | "error";
```

Used by: `ModelResponse`, `HistoryRun`, `status-pill.tsx`, `results-grid.tsx`.

### `ModelMetrics` — `mocks/data.ts:61-68`

```ts
export type ModelMetrics = {
  latencyMs: number;
  tokensIn: number;
  tokensOut: number;
  /** USD for this response */
  costUsd: number;
  tokensPerSecond: number;
};
```

Used by: `ModelResponse`, `result-card.tsx` (`MetricsRow`).

### `ResponseCodeSample` — `mocks/data.ts:70-74`

```ts
export type ResponseCodeSample = {
  language: string;
  filename?: string;
  code: string;
};
```

Used by: `ModelResponse.code`.

### `ModelResponse` — `mocks/data.ts:76-84`

```ts
export type ModelResponse = {
  modelId: string;
  response: string;
  metrics: ModelMetrics;
  status: RunStatus;
  error?: string;
  /** Optional snippet rendered under the prose in a result card. */
  code?: ResponseCodeSample;
};
```

Used by: `/` results, `/history/[id]`, `results-grid.tsx`, `result-card.tsx`, `historyRunDetail`.

---

## 3.2 Arena (`src/mocks/data.ts`)

### `ArenaSummaryItem` — `mocks/data.ts:221-226`

```ts
export type ArenaSummaryItem = {
  id: "fastest" | "cheapest" | "tokens";
  label: string;
  value: string;
  hint: string;
};
```

Used by: `arena-summary.tsx`, `/`.

### `ArenaDemo` — `mocks/data.ts:228-236`

```ts
export type ArenaDemo = {
  id: string;
  prompt: string;
  systemPrompt: string;
  selectedModelIds: string[];
  winnerModelId: string;
  responses: ModelResponse[];
};
```

Used by: `/` (`arena-view.tsx`), and as the source of `historyRunDetail` (`mocks/data.ts:1130-1139`).

### `ArenaComposerProps` — `components/arena/arena-composer.tsx:29-35`

```ts
export type ArenaComposerProps = {
  models: Model[];
  templates: PromptTemplate[];
  defaultPrompt: string;
  defaultSystemPrompt: string;
  defaultModelIds: string[];
};
```

### `ResultsGridProps` — `components/arena/results-grid.tsx:10-14`

```ts
export type ResultsGridProps = {
  responses: ModelResponse[];
  models: Model[];
  winnerModelId?: string;
};
```

### `RunComparisonButtonProps` — `components/arena/run-comparison-button.tsx:6-10`

```ts
export type RunComparisonButtonProps = {
  state?: "idle" | "loading" | "disabled";
  type?: "button" | "submit";
  className?: string;
};
```

### `ResultCardProps` — `components/shared/result-card.tsx:147-152`

```ts
export type ResultCardProps = {
  response: ModelResponse;
  model: Model;
  isWinner?: boolean;
  className?: string;
};
```

### Local (non-exported) types

`components/arena/arena-states-preview.tsx:17-23`:

```ts
const previewStates = [
  { id: "empty", label: "Empty state" },
  { id: "loading", label: "Loading skeletons" },
] as const;

type PreviewState = (typeof previewStates)[number]["id"];
```

`components/shared/stat-card.tsx:7-22`:

```ts
export type StatDelta = {
  value: string;
  direction: "up" | "down";
  tone?: "positive" | "negative" | "neutral";
};

export type StatCardProps = {
  label: string;
  value: string;
  hint?: string;
  delta?: StatDelta;
  icon?: LucideIcon;
  /** Optional 7-point trend drawn beside the value. */
  sparkline?: number[];
  className?: string;
};
```

`components/shared/code-block.tsx:12-20`:

```ts
export type CodeBlockProps = {
  code: string;
  language?: string;
  filename?: string;
  className?: string;
  /** Optional pre-highlighted content; falls back to the plain `code` text. */
  children?: ReactNode;
};
```

---

## 3.3 Prompt templates (`src/mocks/data.ts`)

### `TemplateCategory` — `mocks/data.ts:86`

```ts
export type TemplateCategory = "Engineering" | "Data" | "Product" | "Evaluation";
```

### `PromptTemplate` — `mocks/data.ts:88-95`

```ts
export type PromptTemplate = {
  id: string;
  title: string;
  description: string;
  category: TemplateCategory;
  prompt: string;
  tags: string[];
};
```

Used by: `/` only (the "Use template" dropdown). **Different type from `LibraryTemplate`.**

---

## 3.4 Judge (`src/mocks/data.ts`)

### `JudgeCriterionId` — `mocks/data.ts:328-333`

```ts
export type JudgeCriterionId =
  | "accuracy"
  | "clarity"
  | "conciseness"
  | "creativity"
  | "safety";
```

### `JudgeCriterion` — `mocks/data.ts:335-341`

```ts
export type JudgeCriterion = {
  id: JudgeCriterionId;
  label: string;
  description: string;
  /** Share of the total score, 0–1 */
  defaultWeight: number;
};
```

### `JudgeSourceAnswer` — `mocks/data.ts:376-381`

```ts
export type JudgeSourceAnswer = {
  modelId: string;
  answer: string;
  tokenCount: number;
  included: boolean;
};
```

### `JudgeScore` — `mocks/data.ts:414-423`

```ts
export type JudgeScore = {
  modelId: string;
  /** Weighted total, 0–10 */
  total: number;
  /** Per-criterion score, 0–10 */
  criteria: Record<JudgeCriterionId, number>;
  strengths: string[];
  weaknesses: string[];
  reasoning: string;
};
```

### `JudgeRubricWeight` — `mocks/data.ts:425-429`

```ts
export type JudgeRubricWeight = {
  criterionId: JudgeCriterionId;
  label: string;
  weight: number;
};
```

### `JudgeVerdict` — `mocks/data.ts:431-442`

```ts
export type JudgeVerdict = {
  id: string;
  judgeModelId: string;
  prompt: string;
  rubric: JudgeRubricWeight[];
  scores: JudgeScore[];
  winnerModelId: string;
  confidence: number;
  durationMs: number;
  costUsd: number;
  rawJson: string;
};
```

Used by: `/judge` (`judge-view.tsx`, `judge-card.tsx`, `criteria-radar.tsx`, `leaderboard.tsx`) and `/history/[id]` (only `id`, `confidence`, `scores`, `winnerModelId`, `rawJson` indirectly).

### Judge prop types

`components/judge/judge-config.tsx:21-29`:

```ts
export type JudgeConfigProps = {
  models: Model[];
  criteria: JudgeCriterion[];
  defaultJudgeModelId: string;
  defaultSystemPrompt: string;
  defaultActiveCriteria: JudgeCriterionId[];
  running?: boolean;
  onRun?: () => void;
};
```

`components/judge/judge-card.tsx:62-68`:

```ts
export type JudgeCardProps = {
  score: JudgeScore;
  model: Model;
  rank: number;
  isWinner?: boolean;
  className?: string;
};
```

`components/judge/leaderboard.tsx:21-26`:

```ts
export type LeaderboardProps = {
  scores: JudgeScore[];
  models: Model[];
  winnerModelId: string;
  className?: string;
};
```

`components/judge/criteria-radar.tsx:24-29`:

```ts
export type CriteriaRadarProps = {
  scores: JudgeScore[];
  models: Model[];
  criteria: JudgeCriterion[];
  className?: string;
};
```

`components/judge/raw-json-panel.tsx:71-76`:

```ts
export type RawJsonPanelProps = {
  rawJson: string;
  filename?: string;
  className?: string;
};
```

`components/judge/source-answers.tsx:16-20`:

```ts
export type SourceAnswersProps = {
  answers: JudgeSourceAnswer[];
  models: Model[];
  className?: string;
};
```

`components/judge/run-judge-button.tsx:6-12`:

```ts
export type RunJudgeButtonProps = {
  state?: "idle" | "loading" | "disabled";
  type?: "button" | "submit";
  onClick?: () => void;
  className?: string;
};
```

---

## 3.5 Brochure (`src/mocks/data.ts`)

### `BrochureTone` — `mocks/data.ts:593`

```ts
export type BrochureTone = "Professional" | "Humorous";
```

### `BrochureLinkType` — `mocks/data.ts:595-601`

```ts
export type BrochureLinkType =
  | "About"
  | "Careers"
  | "Pricing"
  | "Product"
  | "Blog"
  | "Docs";
```

### `BrochureLink` — `mocks/data.ts:603-609`

```ts
export type BrochureLink = {
  id: string;
  label: string;
  url: string;
  type: BrochureLinkType;
  relevant: boolean;
};
```

### `BrochureStepStatus` — `mocks/data.ts:611`

```ts
export type BrochureStepStatus = "done" | "active" | "pending";
```

### `BrochureStep` — `mocks/data.ts:613-618`

```ts
export type BrochureStep = {
  id: number;
  title: string;
  detail: string;
  status: BrochureStepStatus;
};
```

### `BrochureBlock` — `mocks/data.ts:620-624`

```ts
export type BrochureBlock =
  | { kind: "heading"; level: 1 | 2; text: string }
  | { kind: "paragraph"; text: string }
  | { kind: "list"; items: string[] }
  | { kind: "callout"; text: string };
```

### `BrochureCallLogEntry` — `mocks/data.ts:626-634`

```ts
export type BrochureCallLogEntry = {
  id: string;
  call: string;
  modelId: string;
  tokensIn: number;
  tokensOut: number;
  latencyMs: number;
  costUsd: number;
};
```

### `BrochureDemo` — `mocks/data.ts:636-646`

```ts
export type BrochureDemo = {
  url: string;
  tone: BrochureTone;
  modelId: string;
  pageTitle: string;
  pageContent: string;
  links: BrochureLink[];
  steps: BrochureStep[];
  blocks: BrochureBlock[];
  callLog: BrochureCallLogEntry[];
};
```

Used by: `/brochure` (`brochure-view.tsx`, `brochure-panel.tsx`, `source-panel.tsx`, `step-stepper.tsx`, `call-log.tsx`).

Prop types: `BrochureUrlBarProps` (`brochure-url-bar.tsx:19-24`), `BrochurePanelProps` (`brochure-panel.tsx:116-121`), `SourcePanelProps` (`source-panel.tsx:29-32`), `CallLogProps` (`call-log.tsx:21-25`), `StepStepper` takes `{steps: BrochureStep[]}` inline.

---

## 3.6 Template library (`src/mocks/data.ts`)

### `TemplateFilterTag` — `mocks/data.ts:812-817`

```ts
export type TemplateFilterTag =
  | "Summarization"
  | "Coding"
  | "Writing"
  | "Analysis"
  | "Translation";
```

### `LibraryTemplate` — `mocks/data.ts:819-829`

```ts
export type LibraryTemplate = {
  id: string;
  title: string;
  tags: string[];
  systemPrompt: string;
  userPrompt: string;
  /** Human-readable relative time, e.g. "2 days ago" */
  lastUsed: string;
  usageCount: number;
  pinned: boolean;
};
```

Used by: `/templates` (`templates-view.tsx`, `template-card.tsx`, `template-dialog.tsx`).

### `TemplateDraft` — `components/templates/template-dialog.tsx:16-21`

```ts
export type TemplateDraft = {
  title: string;
  tags: string[];
  systemPrompt: string;
  userPrompt: string;
};
```

### `DeleteTemplateDialogProps` — `components/templates/delete-template-dialog.tsx:11-16`

```ts
export type DeleteTemplateDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  title?: string;
  onConfirm: () => void;
};
```

### `TemplateCardProps` — `components/templates/template-card.tsx:86-93`

```ts
export type TemplateCardProps = {
  template: LibraryTemplate;
  view?: "grid" | "list";
  onTogglePin: () => void;
  onEdit: () => void;
  onDuplicate: () => void;
  onDelete: () => void;
};
```

---

## 3.7 History (`src/mocks/data.ts`)

### `HistoryMode` — `mocks/data.ts:934`

```ts
export type HistoryMode = "Compare" | "Judge" | "Brochure";
```

### `HistoryRun` — `mocks/data.ts:936-949`

```ts
export type HistoryRun = {
  id: string;
  title: string;
  prompt: string;
  mode: HistoryMode;
  modelIds: string[];
  winnerModelId?: string;
  tokensIn: number;
  tokensOut: number;
  costUsd: number;
  createdAt: string;
  relativeDate: string;
  status: RunStatus;
};
```

### `HistoryRunDetail` — `mocks/data.ts:1119-1128`

```ts
export type HistoryRunDetail = {
  id: string;
  title: string;
  prompt: string;
  systemPrompt: string;
  mode: HistoryMode;
  createdAt: string;
  winnerModelId: string;
  responses: ModelResponse[];
};
```

Used by: `/history`, `/history/[id]`, `/dashboard` (recent runs).

`HistoryListProps` — `components/history/history-list.tsx:81-87`:

```ts
export type HistoryListProps = {
  runs: HistoryRun[];
  models: Model[];
  selected: string[];
  onToggle: (id: string) => void;
  onToggleAll: (checked: boolean) => void;
};
```

Local `SortOption` — `history-view.tsx:49-50`:

```ts
const sortOptions = ["Newest", "Oldest", "Cost", "Tokens"] as const;
type SortOption = (typeof sortOptions)[number];
```

---

## 3.8 Dashboard (`src/mocks/data.ts`)

### `DashboardRange` — `mocks/data.ts:1141`

```ts
export type DashboardRange = "7d" | "30d" | "90d";
```

### `DashboardSparkline` — `mocks/data.ts:1143-1148`

```ts
export type DashboardSparkline = {
  runs: number[];
  tokens: number[];
  cost: number[];
  latency: number[];
};
```

### `DashboardLatencyPoint` — `mocks/data.ts:1157-1162`

```ts
export type DashboardLatencyPoint = {
  /** Short label for the x axis */
  label: string;
  /** Latency per model, in the order of `models` */
  values: number[];
};
```

### `DashboardModelTokens` — `mocks/data.ts:1175-1179`

```ts
export type DashboardModelTokens = {
  modelId: string;
  tokensIn: number;
  tokensOut: number;
};
```

### `DashboardWinRate` — `mocks/data.ts:1188-1194`

```ts
export type DashboardWinRate = {
  modelId: string;
  wins: number;
  runs: number;
  /** 0–100 */
  winRate: number;
};
```

### `DashboardInsight` — `mocks/data.ts:1203-1208`

```ts
export type DashboardInsight = {
  cheapestModelId: string;
  fastestModelId: string;
  title: string;
  body: string;
};
```

---

## 3.9 Usage analytics (`src/mocks/data.ts`)

### `UsagePoint` — `mocks/data.ts:150-158`

```ts
export type UsagePoint = {
  /** ISO date, one point per day */
  date: string;
  runs: number;
  /** Thousands of tokens */
  tokens: number;
  costUsd: number;
  p50LatencyMs: number;
};
```

**`usageSeries` is never imported by any component** (unused dataset).

### `ModelUsage` — `mocks/data.ts:177-184`

```ts
export type ModelUsage = {
  modelId: string;
  provider: ModelProvider;
  runs: number;
  tokens: number;
  avgLatencyMs: number;
  costUsd: number;
};
```

Used by: `/dashboard` cost chart and insight card.

---

## 3.10 Settings (`src/mocks/data.ts`)

### `ProviderStatus` — `mocks/data.ts:1217`

```ts
export type ProviderStatus = "connected" | "not_configured" | "unreachable";
```

### `ProviderSetting` — `mocks/data.ts:1219-1229`

```ts
export type ProviderSetting = {
  provider: ModelProvider;
  label: string;
  enabled: boolean;
  baseUrl: string;
  /** Masked for display; Ollama needs no key. */
  apiKeyMasked: string | null;
  modelName: string;
  status: ProviderStatus;
  note?: string;
};
```

### `SettingsDefaults` — `mocks/data.ts:1274-1279`

```ts
export type SettingsDefaults = {
  systemPrompt: string;
  temperature: number;
  maxTokens: string;
  modelIds: string[];
};
```

Local `PriceRow` — `settings/pricing-section.tsx:17-21`:

```ts
type PriceRow = {
  id: string;
  input: string;
  output: string;
};
```

---

## 3.11 Layout and shared types

`components/layout/nav-items.ts:10-14`:

```ts
export type NavItem = {
  href: string;
  label: string;
  icon: LucideIcon;
};
```

`components/shared/empty-state.tsx:6-12`:

```ts
export type EmptyStateProps = {
  icon: LucideIcon;
  title: string;
  description: string;
  action?: ReactNode;
  className?: string;
};
```

`components/shared/metric-pill.tsx:5-11`:

```ts
export type MetricPillProps = {
  icon: LucideIcon;
  value: string | number;
  label?: string;
  tone?: "default" | "success" | "error" | "warning";
  className?: string;
};
```

`components/shared/model-badge.tsx:19-24`:

```ts
export type ModelBadgeProps = {
  provider: ModelProvider;
  name?: string;
  showProvider?: boolean;
  className?: string;
};
```

`components/shared/page-header.tsx:5-9`:

```ts
export type PageHeaderProps = {
  title: string;
  description?: string;
  actions?: ReactNode;
};
```

`components/shared/status-pill.tsx:20-23`:

```ts
export type StatusPillProps = {
  status: RunStatus;
  className?: string;
};
```

`components/shared/ui-states-section.tsx:15-26`:

```ts
export type UiStateOption = {
  id: string;
  label: string;
  content: ReactNode;
};

export type UiStatesSectionProps = {
  options: UiStateOption[];
  footer?: ReactNode;
  className?: string;
};
```

`components/settings/save-bar.tsx:5-9`:

```ts
export type SaveBarProps = {
  dirty: boolean;
  onDiscard: () => void;
  onSave: () => void;
};
```

`components/dashboard/charts.tsx:22-26`:

```ts
type TooltipItem = {
  name?: string | number;
  value?: string | number;
  color?: string;
};
```

`components/shared/page-skeleton.tsx:4`:

```ts
type SkeletonBlock = "stats" | "cards" | "charts" | "table" | "panel";
```

---

## 3.12 Types the UI needs but no type defines

| Missing type | Where the need appears |
|---|---|
| Run list item without `relativeDate` (server would compute it) | `HistoryList` prints `relativeDate` verbatim (`history-list.tsx:176`) |
| Stream/SSE event payloads | nowhere — no streaming client exists |
| `RunDetail` with per-model `systemPrompt`/`prompt` duplicated | detail fetches one shared `systemPrompt` + `prompt` (`history/[id]/page.tsx:160-176`) |
| Settings payload grouping providers/defaults/pricing | `/settings` edits five independent local states and has no combined shape |
| `Template` with `updatedAt` timestamp | only human string `lastUsed` exists (`data.ts:819-829`) |
| `DashboardStats` totals object | four stats are hardcoded strings, not a typed object (`dashboard-view.tsx:100-139`) |
