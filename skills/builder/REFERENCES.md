# Builder References

On-demand engineering defaults and production contracts for **AI Engineering**, **Observability**, and **Performance & Scalability**.

## 1. AI Engineering

### Default AI Stack
| Layer | Technology |
|---|---|
| LLM Provider | Google Gemini API (primary), Anthropic Claude (secondary) |
| Language | Python 3.11+ via `uv` (async-first) |
| Agent Framework | None (raw SDK first); add LangGraph/CrewAI only when complexity warrants |
| Vector DB | Chroma (dev) / pgvector (prod) / Pinecone (managed) |
| Embeddings | Current provider embedding model (e.g., Gemini or OpenAI embeddings) |
| Eval | Custom `uv run pytest` suite |

### Prompt Management
* Store prompts as files in `ai/prompts/`, never inline strings.
* Version with semver (`system-v1.0.md`, `system-v1.1.md`), pin exact version in prod (`dev = latest`), and log prompt version on every LLM call.
* Temperature: `0` for deterministic tasks, `0.3` to `0.7` for creative tasks, `1.0+` for brainstorming.

### RAG Defaults
| Setting | Value |
|---|---|
| Chunk size | 512 to 1024 tokens |
| Overlap | 10 to 20% |
| Top-k retrieval | 3 to 5 chunks |
| Similarity threshold | 0.7 to 0.8 cosine |
| Search strategy | Hybrid (vector + BM25) |
| Reranking | Cross-encoder when precision matters |

Always attach source metadata (`file`, `page`, `section`, `date`) to chunks and cite sources in responses.

### Agent Design Rules
* Tool names: `verb_noun` (`search_documents`, `create_ticket`).
* Tool descriptions: state WHEN to use, not just what it does.
* Max iterations: 5 to 10 loops to prevent runaway agents.
* Log every tool call (input, output, latency); require human confirmation for high-stakes actions.

### Eval Protocol (Non-Negotiable)
Every AI feature ships with an eval run via `uv run pytest`:
1. **Golden dataset**: 20 to 50 test cases (happy path, edge cases, adversarial).
2. **Run on every change**: Prompt edits, model upgrades, pipeline changes.
3. **Track metrics & regression alerts**: Alert when accuracy drops below threshold.

| Scoring Method | When to Use |
|---|---|
| Exact match | Structured output, classification |
| Contains / regex | Key info extraction |
| Semantic similarity | Open-ended generation |
| LLM-as-judge | Quality, helpfulness, safety |

### Cost & Safety Guardrails
* Track cost per request (`tokens * price`), set budget alerts and hard ceilings, cache identical requests, route simple tasks to smaller models, and prune/summarize context.
* Filter prompt injection at the input boundary, sanitize output before display, enforce per-user/session token budgets and rate limits, set 30 to 120s max agent timeout, and do not send PII externally without consent.

## 2. Observability

### Structured JSON Log Contract
Logs must be JSON in production (human-readable in dev) and include correlation IDs (`traceId`, `spanId`, `correlationId`, `userId`, `tenantId`). Log at system boundaries (inbound requests, outbound calls, state transitions), include entity context, and rate-limit repetitive errors. Never log for local debugging (use a debugger).

```json
{
  "timestamp": "2026-01-15T10:30:45.123Z",
  "level": "ERROR",
  "service": "loan-service",
  "traceId": "abc123def456",
  "spanId": "span789",
  "correlationId": "req-001",
  "userId": "usr-42",
  "tenantId": "tenant-acme",
  "message": "Failed to process disbursement",
  "error": {
    "type": "InsufficientFundsException",
    "message": "Account balance below required amount",
    "stackTrace": "..."
  },
  "context": { "loanId": "loan-123", "amount": 50000, "currency": "EUR" }
}
```

### Sensitive Data Handling
| Data Type | Action |
|---|---|
| Passwords, tokens, API keys, SSN/national IDs | Never log |
| Email addresses | Mask (`p***@example.com`) |
| Phone numbers / Bank accounts | Mask (`***-***-1234`, `****5678`) |
| Amounts, dates, entity IDs | Safe to log (business context) |

### Distributed Tracing & Metrics
* **OpenTelemetry**: Use vendor-neutral OpenTelemetry SDK; propagate W3C `traceparent`, `tracestate`, and `baggage` headers across HTTP, DB (parameterized SQL only, no raw values), queues, cache, and external API calls.
* **Metrics**: Track Google SRE **Four Golden Signals** (Latency, Traffic, Errors, Saturation), **RED** (Rate, Errors, Duration) per service, **USE** (Utilization, Saturation, Errors) per resource, and domain business metrics.

### Health Checks
| Endpoint | Purpose | Checks |
|---|---|---|
| `GET /health` | Liveness (restart container if failed) | Minimal HTTP response only; NEVER check external dependencies |
| `GET /ready` | Readiness (remove from LB if failed) | DB, cache, critical external deps (2 to 5s timeout each, cached independently) |
| `GET /health/details` | Internal diagnostics | Dependency status + deployed `version`; internal network only |

### Alerting, Error Handling & Runbooks
* **Alerting**: Alert on user symptoms and SLO burn rate (e.g., 5% error budget burned in 1h -> page P1; 10% in 6h -> ticket P2). Every alert must be actionable and link to a runbook.
* **Error Classification**: Expected (handle gracefully, no alert), Transient (retry with backoff, alert if exhausted), Permanent (fail fast, alert on new types), System (circuit breaker + fallback, alert immediately). Group alerts by root cause and track error rate (`%`), not raw count.
* **Runbook Template**: `# [Alert Name] Runbook` -> `## What this means` -> `## Likely causes` -> `## Diagnosis steps` -> `## Mitigation` (Immediate + Permanent) -> `## Escalation`.

## 3. Performance & Scalability

### Performance Golden Rules & Budgets
1. Measure before optimizing; optimize the critical path.
2. Cache aggressively and invalidate carefully; reduce redundant work and network distance.
3. Move >2s or non-critical work to async queues (`202 Accepted` + webhook/SSE).

| Metric | Web Target | API Target |
|---|---|---|
| First Contentful Paint (FCP) | < 1.8s | N/A |
| Largest Contentful Paint (LCP) | < 2.5s | N/A |
| Interaction to Next Paint (INP) | < 200ms | N/A |
| Cumulative Layout Shift (CLS) | < 0.1 | N/A |
| Total Blocking Time (TBT) | < 200ms | N/A |
| Page weight / JS bundle | < 1.5MB total / < 300KB gzipped | N/A |
| API latency (p50 / p95 / p99) | N/A | < 100ms / < 500ms / < 1s |

### Caching, Database & API Contracts
* **Caching**: Choose Cache-aside, Read-through, Write-through, Write-behind, or Refresh-ahead; invalidate via TTL, events, version keys (`user:42:v3`), or tags. Guard against stampedes (jitter + lock), unbounded growth (max size + LRU), and caching 5xx errors; track hit rate.
* **Database**: Eliminate N+1 queries (JOIN, batch `IN`, DataLoader). Paginate every list query (prefer cursor/keyset over high-offset). Order composite indexes by selectivity (equality before range) and pool connections (`max < db max_connections * 80%`).
* **API & Network**: Compress payloads (gzip/brotli), support ETags (`304`), use HTTP/2-3 multiplexing + connection reuse, set explicit image `width`/`height` for CLS, and preload critical assets with `103 Early Hints` or `<link rel="preload">` (never HTTP/2 Server Push).

### Profiling & Load Testing
* **Sequence**: Reproduce -> Measure baseline -> Profile -> Fix top Pareto bottleneck -> Verify -> Monitor.
* **Load Tests** (k6, Artillery, Gatling): Run Smoke, Load, Stress, Soak (4 to 24h), and Spike tests against realistic data with warm caches; evaluate `p50`/`p95`/`p99`, never averages.

### Horizontal Scaling & Backpressure
* **Horizontal Scaling Readiness**: Keep app stateless (external sessions in Redis/DB, uploads in S3/Blob storage), externalize config, pool DB connections with limits, offload background jobs to distributed queues, expose `/health` + `/ready`, and handle graceful shutdown for in-flight requests.
* **Backpressure & Circuit Breaker**: Under overload -> Queue -> Shed load (`429`) -> Degrade gracefully -> Trip circuit breaker (`Closed` -> `Open` fast-fail -> `Half-Open` single probe).
