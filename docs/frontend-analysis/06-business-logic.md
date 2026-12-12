# 06 — Business logic

The frontend does very little arithmetic in code: most numbers are stored already-computed in `mocks/data.ts`. This section separates (a) code that computes, (b) formulas that exist only in the mock values, and (c) formatting helpers.

---

## 6.1 What the code actually computes

### 6.1.1 Prompt token estimate (Arena)

`components/arena/arena-composer.tsx:55-58`:

```ts
  const tokenEstimate = useMemo(() => {
    const words = prompt.trim().split(/\s+/).filter(Boolean).length;
    return Math.max(1, Math.round(words * 1.35));
  }, [prompt]);
```

Rendered as `≈ {tokenEstimate.toLocaleString()} tokens` (`:144`). This is a word-count heuristic, **not** a tokenizer. A backend should replace it with real token counts (`tiktoken` is already a dependency).

### 6.1.2 Active rubric weight sum (Judge config)

`components/judge/judge-config.tsx:56-59`:

```ts
  const activeWeight = activeCriteria.reduce(
    (total, id) => total + weights[id],
    0,
  );
```

Rendered in the header as `Math.round(activeWeight * 100)%` (`:87-88`). With all five criteria active the default sum is 1.0 → "100% weight". Deselecting clarity → 75%. It does **not** renormalise the individual weights and does not alter scores.

### 6.1.3 Weight slider conversion

`judge-config.tsx:183-196`:

```ts
                    <Slider
                      aria-label={`${criterion.label} weight`}
                      value={[Math.round(weights[criterion.id] * 100)]}
                      min={0}
                      max={100}
                      step={5}
                      onValueChange={(value) =>
                        setWeights((current) => ({
                          ...current,
                          [criterion.id]: (value[0] ?? 0) / 100,
                        }))
                      }
```

Weights are stored as 0–1 floats in steps of 0.05; displayed as integer percent.

### 6.1.4 Model-selection guard (Arena)

`arena-composer.tsx:60-72`:

```ts
  const atMinimum = selectedIds.length <= 2;

  function toggleModel(modelId: string) {
    setSelectedIds((current) => {
      if (current.includes(modelId)) {
        return current.length <= 2
          ? current
          : current.filter((id) => id !== modelId);
      }
      return [...current, modelId];
    });
  }
```

### 6.1.5 Judge ranking

`judge/judge-view.tsx:41`:

```ts
  const ranked = [...judgeVerdict.scores].sort((a, b) => b.total - a.total);
```

Same sort in `leaderboard.tsx:35`. `JudgeCard` rank is the index + 1 (`judge-view.tsx:93-108`). Ties are not handled specially (Array#sort stability keeps insertion order).

### 6.1.6 Leaderboard bar width

`judge/leaderboard.tsx:35-36`, `:126`:

```ts
  const ranked = [...scores].sort((a, b) => b.total - a.total);
  const max = ranked[0]?.total ?? 10;
...
                        style={{ width: `${(score.total / max) * 100}%` }}
```

Bars are relative to the best score, not to 10.

### 6.1.7 Score ring percentage

`judge/judge-card.tsx:14-15`:

```ts
function ScoreRing({ value, label }: { value: number; label: string }) {
  const percent = Math.max(0, Math.min(100, (value / 10) * 100));
```

`strokeDasharray={`${percent} 100`}` on a circle of circumference ≈ 97.4 (r=15.5); the number is shown with `toFixed(1)`.

### 6.1.8 Radar data assembly

`judge/criteria-radar.tsx:38-50`:

```ts
  const scored = scores
    .map((score) => ({ score, model: models.find((m) => m.id === score.modelId) }))
    .filter((entry): entry is { score: JudgeScore; model: Model } =>
      Boolean(entry.model),
    );

  const data = criteria.map((criterion) => {
    const row: Record<string, string | number> = { criterion: criterion.label };
    scored.forEach(({ score }, index) => {
      row[`m${index}`] = score.criteria[criterion.id];
    });
    return row;
  });
```

Axis order = `judgeCriteria` order; series keys `m0…mN` follow `scores` order. A score whose model is missing is dropped entirely.

### 6.1.9 Run totals on the detail page

`app/history/[id]/page.tsx:76-85`:

```ts
  const totals = responses.reduce(
    (sum, response) => ({
      tokensIn: sum.tokensIn + response.metrics.tokensIn,
      tokensOut: sum.tokensOut + response.metrics.tokensOut,
      costUsd: sum.costUsd + response.metrics.costUsd,
      latencyMs: sum.latencyMs + response.metrics.latencyMs,
    }),
    { tokensIn: 0, tokensOut: 0, costUsd: 0, latencyMs: 0 },
  );
```

Derived display values (`:173-190`):

```ts
value={(totals.tokensIn + totals.tokensOut).toLocaleString()}
value={formatCost(totals.costUsd)}
value={`${(totals.latencyMs / responses.length / 1000).toFixed(2)}s`}
```

"Avg latency" is the **arithmetic mean of per-response latency**, not time-to-first-token and not weighted. With the mock: (2840+2310+30000)/3 = 11716.67 ms → "11.72s" — the error response's 30 s timeout dominates the average.

### 6.1.10 Brochure call-log totals

`brochure/call-log.tsx:29-37`:

```ts
  const totals = entries.reduce(
    (sum, entry) => ({
      tokensIn: sum.tokensIn + entry.tokensIn,
      tokensOut: sum.tokensOut + entry.tokensOut,
      latencyMs: sum.latencyMs + entry.latencyMs,
      costUsd: sum.costUsd + entry.costUsd,
    }),
    { tokensIn: 0, tokensOut: 0, latencyMs: 0, costUsd: 0 },
  );
```

Latency total is a **sum** of chained calls (1240+980+3120 = 5340 ms → "5.34s"), not wall-clock. Cost total 0.0024+0.0021+0.0018 = 0.0063.

### 6.1.11 Dashboard chart transforms

| Calc | Code | File:line |
|---|---|---|
| Cost 2 dp | `cost: Number(usage.costUsd.toFixed(2))` | `dashboard/charts.tsx:126` |
| Tokens → thousands | `input: Math.round(entry.tokensIn / 1000)` | `charts.tsx:248-249` |
| Latency axis seconds | `tickFormatter={(value: number) => `${(value / 1000).toFixed(0)}s`}` | `charts.tsx:216` |
| Latency tooltip | `${(value / 1000).toFixed(2)}s` | `charts.tsx:221` |
| Win rate axis | `domain={[0, 100]}`, `${value}%` | `charts.tsx:355-359` |
| Latency series keying | `row[`m${index}`] = value` from positional array | `charts.tsx:180-186` |
| Win-rate "best" cell | `entry.modelId === dashboardWinRates[0]?.modelId` | `charts.tsx:314` |

### 6.1.12 StatCard sparkline geometry

`shared/stat-card.tsx:34-52`:

```ts
  const min = Math.min(...points);
  const max = Math.max(...points);
  const span = max - min || 1;
  const coords = points
    .map((point, index) => {
      const x = (index / (points.length - 1)) * 100;
      const y = 26 - ((point - min) / span) * 24;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
```

Normalised per card; fewer than 2 points renders nothing (`:31-33`).

### 6.1.13 History filtering, sorting, pagination

`components/history/history-view.tsx:74-116`:

```ts
    const query = search.trim().toLowerCase();

    return runs
      .filter((run) => {
        if (mode !== "all" && run.mode !== mode) {
          return false;
        }
        if (
          modelFilter.length > 0 &&
          !modelFilter.some((id) => run.modelIds.includes(id))
        ) {
          return false;
        }
        if (query.length === 0) {
          return true;
        }
        return `${run.title} ${run.prompt}`.toLowerCase().includes(query);
      })
      .sort((a, b) => {
        switch (sort) {
          case "Oldest":
            return a.createdAt.localeCompare(b.createdAt);
          case "Cost":
            return b.costUsd - a.costUsd;
          case "Tokens":
            return b.tokensIn + b.tokensOut - (a.tokensIn + a.tokensOut);
          default:
            return b.createdAt.localeCompare(a.createdAt);
        }
      });
```

```ts
  const pageCount = Math.max(1, Math.ceil(filtered.length / pageSize));
  const currentPage = Math.min(page, pageCount);
  const pageRuns = filtered.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize,
  );

  const start = filtered.length === 0 ? 0 : (currentPage - 1) * pageSize + 1;
  const end = Math.min(currentPage * pageSize, filtered.length);
```

`pageSize = 8` (`:62`). Timestamp sorting is **lexicographic string compare** on the ISO strings (safe only because all values are UTC `…Z` with the same format).

### 6.1.14 Template filtering / ordering

`templates/templates-view.tsx:54-82`:

```ts
    const query = search.trim().toLowerCase();

    return templates
      .filter((template) => {
        const matchesFilter =
          filter === "All" || template.tags.includes(filter);
        if (!matchesFilter) {
          return false;
        }
        if (query.length === 0) {
          return true;
        }
        return [
          template.title,
          template.systemPrompt,
          template.userPrompt,
          ...template.tags,
        ]
          .join(" ")
          .toLowerCase()
          .includes(query);
      })
      .sort((a, b) => {
        if (a.pinned !== b.pinned) {
          return a.pinned ? -1 : 1;
        }
        return b.usageCount - a.usageCount;
      });
```

### 6.1.15 Bulk selection

`history-view.tsx:118-136`:

```ts
  function toggleSelected(id: string) {
    setSelected((current) =>
      current.includes(id)
        ? current.filter((entry) => entry !== id)
        : [...current, id],
    );
  }

  function toggleAll(checked: boolean) {
    const pageIds = pageRuns.map((run) => run.id);
    setSelected((current) =>
      checked
        ? Array.from(new Set([...current, ...pageIds]))
        : current.filter((id) => !pageIds.includes(id)),
    );
  }

  function deleteSelected() {
    setRuns((current) => current.filter((run) => !selected.includes(run.id)));
    setSelected([]);
  }
```

### 6.1.16 Brochure markdown export

`brochure/brochure-panel.tsx:32-47`:

```ts
function blocksToMarkdown(blocks: BrochureBlock[]) {
  return blocks
    .map((block) => {
      switch (block.kind) {
        case "heading":
          return `${"#".repeat(block.level)} ${block.text}`;
        case "paragraph":
          return block.text;
        case "list":
          return block.items.map((item) => `- ${item}`).join("\n");
        case "callout":
          return `> ${block.text}`;
      }
    })
    .join("\n\n");
}
```

### 6.1.17 JSON syntax colouring (judge raw output)

`judge/raw-json-panel.tsx:11-13`:

```ts
const tokenPattern =
  /("(?:[^"\\]|\\.)*")(\s*:)?|(-?\d+(?:\.\d+)?)|\b(true|false|null)\b/g;
```

Display-only; never parses JSON.

---

## 6.2 Formulas that exist only in mock values

These are **not computed by any frontend code**. They must be implemented in the backend because the UI displays their results.

### 6.2.1 Judge total (weighted, unnormalised, 0–10)

`total = Σ (weight[c] × criteria[c])` over the rubric, weight sum = 1.0.

Verified exact against all four mock scores:

| model | 0.4·acc + 0.25·cla + 0.15·con + 0.1·cre + 0.1·saf | stored `total` |
|---|---|---|
| gpt-4o-mini | 3.44 + 2.25 + 1.23 + 0.74 + 0.94 = 8.60 | 8.60 |
| deepseek-chat | 3.60 + 1.95 + 1.32 + 0.80 + 0.90 = 8.57 | 8.57 |
| gemini-2.5-flash | 3.28 + 2.35 + 1.14 + 0.86 + 0.92 = 8.55 | 8.55 |
| llama3.2 | 2.72 + 1.80 + 1.26 + 0.66 + 0.88 = 7.32 | 7.32 |

Two decimals are stored, two are displayed (`toFixed(2)`). The verdict's `winnerModelId` is the max total. `judge-config.tsx:246` says "weights are normalised" — the numbers show the weights already sum to 1 with the default rubric, but the UI does **not** divide by the active weight sum when criteria are removed. If the user deselects clarity (sum 0.75) and the backend still multiplies by raw weights, the max total becomes 7.5; if the backend renormalises, the max stays 10. Choose one and document it (see 10-inconsistencies-and-questions.md Q6).

### 6.2.2 Per-response cost (USD)

`costUsd = tokensIn / 1_000_000 × pricePer1mInput + tokensOut / 1_000_000 × pricePer1mOutput`.

Verified:

| model | tokens in/out | price in/out | computed | stored |
|---|---|---|---|---|
| gpt-4o-mini | 412 / 386 | 0.15 / 0.60 | 0.0000618 + 0.0002316 = 0.0002934 | 0.00029 |
| gemini-2.5-flash | 405 / 512 | 0.30 / 2.50 | 0.0001215 + 0.00128 = 0.0014015 | 0.0014 |
| deepseek-chat | 398 / 0 | 0.27 / 1.10 | 0.0001075 | 0 (error run) |
| llama3.2 | — | 0 / 0 | 0 | 0 |

The judge verdict's `costUsd: 0.00184` with usage `input_tokens 1841 / output_tokens 612` on gemini-2.5-flash would compute to 0.0005523 + 0.00153 = 0.00208, **not** 0.00184. So the stored judge cost does not follow the model price table.

### 6.2.3 Tokens per second

`tokensPerSecond` is stored, not computed. gpt-4o-mini: 386 out / 2.84 s = 135.9 tok/s, but stored `71.4`. gemini: 512 / 2.31 = 221.6, stored `68.2`. The stored values therefore do not derive from `tokensOut / latency`.

### 6.2.4 Win rate

`dashboardWinRates` stores `wins`, `runs` and `winRate` independently; no code divides wins by runs. Stored pairs: 54/58 → 74; 27/41 → 61; 11/22 → 48; 4/17 → 23. Only the last is close (23.5). The chart and the insight body also disagree (see 10-inconsistencies-and-questions.md §1).

### 6.2.5 Judge confidence

Stored 0.86; displayed as `Math.round(0.86*100) = 86%` (`judge-view.tsx:66`, `history/[id]/page.tsx:231`). No formula exists.

### 6.2.6 "Most tokens", "Fastest", "Cheapest" (Arena summary)

Stored strings (`data.ts:307-326`). "Fastest" 2.31s equals gemini's `latencyMs`; "cheapest" 0.00029 equals gpt's cost; "most tokens" 512 equals gemini's `tokensOut`. A backend can derive all three, and should define whether "fastest" means total latency or time-to-first-token (the hint says "first token", but the field is `latencyMs`, which the Dashboard labels "time to the last token", `charts.tsx:200`).

### 6.2.7 Averages on the Dashboard

"Avg latency 3.42s" is a hardcoded string (`dashboard-view.tsx:129`). `modelUsage.avgLatencyMs` values are stored per model. Total runs 128, tokens 1.84M, cost $4.54 are strings, not sums of the datasets (12 mock runs total, not 128).

## 6.3 Formatting helpers (verbatim)

| Purpose | Code | File:line |
|---|---|---|
| Latency `>= 10 s` → 1 dp, else 2 dp | ``return ms >= 10_000 ? `${(ms / 1000).toFixed(1)}s` : `${(ms / 1000).toFixed(2)}s`;`` | `shared/result-card.tsx:46-48`, identical in `brochure/call-log.tsx:13-15` |
| Cost (card) | `if (usd === 0) { return "$0"; } return usd < 0.01 ? `$${usd.toFixed(5)}` : `$${usd.toFixed(3)}`;` | `result-card.tsx:51-55` |
| Cost (4 dp) | ``return usd === 0 ? "$0" : `$${usd.toFixed(4)}`;`` | `history/[id]/page.tsx:56-58`, `history/history-list.tsx:76-78`, `brochure/call-log.tsx:17-19` |
| Tokens per second | `value={metrics.tokensPerSecond.toFixed(1)}` | `result-card.tsx:86` |
| Cost (history card) | `${run.costUsd.toFixed(4)}` | `dashboard/dashboard-panels.tsx:76` |
| Context window | `tokens >= 1000 ? `${Math.round(tokens / 1000)}k` : `${tokens}`` | `settings/pricing-section.tsx:29-31` |
| Date (detail) | `Intl.DateTimeFormat("en-US",{dateStyle:"medium",timeStyle:"short",timeZone:"UTC"})` | `history/[id]/page.tsx:48-54` |
| Judge total | `.toFixed(2)` in table, `.toFixed(1)` in ring | `leaderboard.tsx:132`, `judge-card.tsx:44` |
| Criterion chip | `value.toFixed(1)` | `judge-card.tsx:99-101` |
| Token estimate display | `tokenEstimate.toLocaleString()` | `arena-composer.tsx:144` |
| Numeric token input | `event.target.value.replace(/[^0-9]/g, "")` | `arena-composer.tsx:288-290`, `settings/defaults-section.tsx:103` |
| Price input | `value.replace(/[^0-9.]/g, "")` | `settings/pricing-section.tsx:43` |
| Tag normalise | `tagInput.trim().replace(/,$/, "")` | `template-dialog.tsx:73` |
| Template id | `` `tpl_${Math.random().toString(36).slice(2, 9)}` `` | `templates-view.tsx:39-41` |
| Relative time | NOT COMPUTED — `relativeDate` is a stored string shown as-is | `history-list.tsx:176`, `data.ts:936-949` |

## 6.4 What should move to the backend

| Calculation | Keep on frontend? | Reason |
|---|---|---|
| Judge weighted total, winner, confidence | **Move** | Needs the model's raw scores + rubric; must be stored with the verdict for reproducibility |
| Per-response cost | **Move** | Depends on the authoritative price table and real token counts |
| tokensPerSecond | **Move** | Needs real stream timing; stored values are currently inconsistent |
| Run totals (tokens, cost, latency avg) | Move to the run payload, keep the display sum as a fallback | Detail page currently reduces client-side; server totals are cheaper and consistent |
| Win rate, runs, token totals per model | **Move** | 4 independent datasets disagree today |
| Dashboard stats and series | **Move** | Currently hardcoded strings |
| Arena "Fastest / Cheapest / Most tokens" | **Move** (return in the run result) | Currently a hand-written array that can drift from responses |
| Token estimate in the composer | Optional | `tiktoken` on the server gives the real number; a local estimate is fine for typing feedback |
| Filtering / sorting / pagination of history | Move to query params for large data; keep for ≤ a few hundred rows | Current page size 8, client slice |
| Template search / pin ordering | Move with the template list | Server can order by pinned/usage |
| Markdown assembly for brochure export | Keep | Pure projection of blocks already returned |
| Sparkline geometry, ring percentages, bar widths | Keep | Presentation only |
| `formatLatency`, `formatCost`, `formatContext` | Keep | Presentation only |
| Paragraph splitting, cursor placement | Keep | Rendering only |

## 6.5 Exact rendering rules for model responses

### 6.5.1 Body (`shared/result-card.tsx:92-144`)

```ts
  if (response.status === "error") {
    return (
      <div className="flex flex-col items-start gap-3 rounded-lg border border-error/25 bg-error/5 p-3">
        <div className="flex items-start gap-2">
          <CircleAlertIcon ... />
          <p className="text-[13px] leading-relaxed text-foreground">
            {response.error ?? "The request failed before any content arrived."}
          </p>
        </div>
        <Button ...>
          <RotateCcwIcon aria-hidden className="size-3.5" />
          Retry
        </Button>
      </div>
    );
  }

  const paragraphs = response.response
    .split("\n\n")
    .filter((paragraph) => paragraph.trim().length > 0);

  return (
    <div className="space-y-3">
      {paragraphs.map((paragraph, index) => (
        <p key={index} className="text-[13px] leading-relaxed text-foreground/85">
          {paragraph}
          {response.status === "streaming" &&
            index === paragraphs.length - 1 && <StreamingCursor />}
        </p>
      ))}
      {response.code && (
        <CodeBlock
          code={response.code.code}
          language={response.code.language}
          filename={response.code.filename}
          className="mt-4 bg-background/40"
        />
      )}
    </div>
  );
```

Rules:

1. Text is **plain text**, not markdown. There is no markdown parser and no `dangerouslySetInnerHTML`.
2. Paragraphs split only on a blank line (`\n\n`). A single `\n` stays inside the paragraph, but CSS does not preserve it (no `whitespace-pre-wrap`), so single line breaks collapse visually.
3. Empty/whitespace paragraphs are dropped.
4. `**bold**`, `#`, `-` lists, backticks and tables appear literally.
5. Code is **not** detected in the text. It renders only if the API returns a separate `code` object (`ResponseCodeSample`), shown after all paragraphs in a `CodeBlock` with a caption = `filename ?? language ?? "code"` (`code-block.tsx:23`).
6. `CodeBlock` itself is `<pre><code>` with `whitespace-pre`, `max-h-80 overflow-auto`, monospace (`code-block.tsx:41-45`); the copy button has **no onClick**.
7. The streaming cursor is appended **inside the last paragraph**, after its text (`:125-133`). If the response is empty, no paragraph exists, so no cursor shows.
8. The body area scrolls at `max-h-[19rem]` (`:283`), so long answers need inner scrolling.
9. Card metrics (latency, tokens, cost, tok/s) are always shown, also for errors (latency 30 s, 398 in, 0 out).

### 6.5.2 Brochure blocks (`brochure/brochure-panel.tsx:49-112`)

| Block | Rendered as | Notes |
|---|---|---|
| `heading` level 1 | `<h3 class="text-lg font-semibold">` | Not an `<h1>`; the page H1 is the PageHeader |
| `heading` level 2 | `<h4 class="text-[11px] uppercase tracking-[0.14em]">` | |
| `paragraph` | `<p class="text-[13px]">` | Cursor appended if it is the last block |
| `list` | `<ul>` with a 4 px gold dot per item | Cursor appended inside the `<ul>` after the last `<li>` if last |
| `callout` | bordered gold-tinted `<div>` | Cursor appended inside if last |

Lists are **not** markdown; each item is a plain string. Block order is authoritative from the server. The footer always says "markdown · N blocks" (N = 8 in the mock) and "streaming" with a pulsing dot, regardless of state.

### 6.5.3 Judge text

`strengths`/`weaknesses` are string arrays rendered one per row with a thumbs icon (`judge-card.tsx:52-84`); `reasoning` is one paragraph. No truncation, no markdown. `rawJson` is rendered as coloured plain text, not parsed (`raw-json-panel.tsx:11-70`).
