# HAVA — Havells Autonomous Voice Analytics

## Enterprise Multi-Agent Customer Voice Intelligence Platform
### Software Design Document (SDD) & Architecture Decision Record (ADR) Package

---

| Field | Value |
|---|---|
| **Project Name** | HAVA — Havells Autonomous Voice Analytics |
| **Document Type** | Software Design Document / Architecture Decision Record |
| **Version** | 1.0.0 |
| **Status** | Design Review Draft |
| **Authors** | Abhas — Principal AI Engineer / Solutions Architect |
| **Date** | July 15, 2026 |
| **Classification** | Internal — Engineering Design Review |

### Technology Stack Summary

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TailwindCSS, shadcn/ui, Framer Motion, Recharts |
| API Gateway | FastAPI (async) |
| LLM Runtime | Local Ollama — Qwen2.5 |
| Embeddings | BAAI/bge-m3 |
| Vector Database | Qdrant |
| Knowledge Graph | Neo4j |
| Metadata Store | PostgreSQL |
| Analytics Engine | DuckDB |
| Cache / Queue | Redis |
| Agent Orchestration | LangGraph |
| Agent Communication | A2A Protocol (Agent2Agent) |
| Tool Access Layer | Model Context Protocol (MCP) |
| Observability | LangSmith, OpenTelemetry |
| Deployment | Docker Compose (Kubernetes-ready) |

### Repository Structure (Top Level)

```
hava/
├── frontend/                  # Next.js enterprise dashboard
├── backend/
│   ├── gateway/                # FastAPI Gateway
│   ├── orchestrator/           # Orchestrator Agent + planner
│   ├── agents/                 # 12 independent agent services
│   │   ├── ingestion/
│   │   ├── cleaning/
│   │   ├── product_resolution/
│   │   ├── aspect_discovery/
│   │   ├── sentiment/
│   │   ├── evidence_extraction/
│   │   ├── trend_intelligence/
│   │   ├── root_cause/
│   │   ├── recommendation/
│   │   ├── verification/
│   │   ├── report_generation/
│   │   └── conversation/
│   ├── agent_cards/             # Static + dynamic Agent Card registry
│   ├── a2a/                     # A2A protocol library (client + server)
│   ├── mcp_servers/             # 10 MCP tool servers
│   ├── memory/                  # Short/long-term/semantic/knowledge memory
│   ├── prompts/                 # Versioned prompt templates per agent
│   ├── database/                # Repositories, migrations, ORM models
│   ├── evaluation/               # Eval harness (faithfulness, retrieval, etc.)
│   └── common/                   # Shared schemas, config, logging, DI container
├── deployment/
│   ├── docker-compose.yml
│   ├── docker-compose.prod.yml
│   └── k8s/                      # Kustomize manifests (future)
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
└── docs/
    ├── diagrams/
    └── adr/
```

### Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1.0 | 2026-06-02 | Abhas | Initial architecture draft |
| 0.5.0 | 2026-06-20 | Abhas | Added A2A + MCP layering, agent persona spec |
| 1.0.0 | 2026-07-15 | Abhas | Design-review baseline; full SDD package |

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Requirements](#2-requirements)
3. [System Architecture](#3-system-architecture)
4. [Data Flow](#4-data-flow)
5. [A2A Protocol Architecture](#5-a2a-protocol-architecture)
6. [Orchestrator Agent](#6-orchestrator-agent)
7. [Agent Documentation](#7-agent-documentation)
8. [Agent Cards](#8-agent-cards)
9. [Model Context Protocol (MCP) Layer](#9-model-context-protocol-mcp-layer)
10. [Database Design](#10-database-design)
11. [Vector Search & Retrieval](#11-vector-search--retrieval)
12. [Knowledge Graph](#12-knowledge-graph)
13. [Memory Architecture](#13-memory-architecture)
14. [Grounding & Anti-Hallucination Pipeline](#14-grounding--anti-hallucination-pipeline)
15. [Dataset](#15-dataset)
16. [Pipelines](#16-pipelines)
17. [API Documentation](#17-api-documentation)
18. [Frontend](#18-frontend)
19. [Security](#19-security)
20. [Observability](#20-observability)
21. [Evaluation Framework](#21-evaluation-framework)
22. [Deployment](#22-deployment)
23. [Project Structure](#23-project-structure)
24. [Design Decisions (ADRs)](#24-design-decisions-adrs)
25. [Future Improvements](#25-future-improvements)
26. [Risks & Mitigations](#26-risks--mitigations)
27. [Appendix](#27-appendix)

---

## 1. Executive Summary

### 1.1 Problem Statement

Havells manufactures a wide catalog of consumer appliances — ceiling fans, water heaters, air purifiers, mixer grinders, lighting products — and receives thousands of customer reviews daily across e-commerce marketplaces, its own website, and service channels. Today this feedback is scattered, unstructured, and manually triaged. Product Managers cannot answer basic questions ("Why are fan returns increasing in the South zone?", "Is the new heater's thermal-cutoff complaint growing month over month?") without weeks of manual review reading, and any answer they do get carries no evidence trail back to the original customer.

### 1.2 Business Need

Traditional analytics dashboards report aggregate star ratings; they do not explain **why** a rating dropped, **which specific defect** is driving it, or **whether it is a manufacturing, packaging, or usage-education problem**. Havells needs a system that continuously listens to its voice-of-customer channels and converts unstructured text into causally-grounded, evidence-backed product intelligence, on demand, in natural language.

### 1.3 Why Traditional Sentiment Analysis Is Insufficient

A single sentiment score per review collapses multiple, sometimes contradictory, opinions into one number ("great fan, but the remote stopped working in a month" is not a single sentiment). It cannot:

- Attribute sentiment to a specific **aspect** (motor noise vs. remote vs. delivery vs. packaging).
- Track how an aspect's sentiment **evolves over time** as a manufacturing batch or firmware version changes.
- Trace a conclusion **back to source reviews** — a hard requirement for any claim a PM will act on.
- Discover **emerging** complaint themes that were never anticipated in a fixed label taxonomy.

### 1.4 Why an Agentic Architecture Is Needed

The workload spans data engineering, NLP, statistics, causal reasoning, and natural-language interaction — each with different failure modes, latency profiles, and scaling needs. A single monolithic LLM pipeline conflates these concerns, is impossible to independently scale or redeploy, and offers no clean seam for verification. HAVA instead decomposes the problem into **twelve specialist agents**, each with a narrow persona and responsibility, coordinated by a planning **Orchestrator** over the **A2A protocol**, with all external state access mediated through **MCP tools**, and a dedicated **Verification Agent** as the last line of defense against hallucination. This mirrors how a real analytics organization is staffed — a data engineer, an NLP specialist, a quality engineer, a BI analyst, a compliance officer — rather than one generalist.

### 1.5 Goals

- Continuously ingest multi-source review data without ever modifying downstream agents when a new source is added.
- Discover complaint aspects **dynamically** via embeddings/clustering rather than a fixed label set.
- Produce every analytical claim with a citation to specific review IDs and quotes.
- Guarantee "Insufficient evidence available." as the explicit fallback whenever grounding fails, rather than a fabricated answer.
- Give PMs a conversational copilot backed entirely by the agent network, never by an ungrounded direct LLM answer.

### 1.6 Objectives

| Objective | Success Criterion |
|---|---|
| Zero-hallucination responses | 100% of factual claims carry ≥1 verified review citation; Verification Agent rejects the rest |
| Source-agnostic ingestion | Adding a new source (e.g., Flipkart) requires zero changes to Cleaning → Verification agents |
| Dynamic aspect discovery | New aspects (e.g., a firmware complaint) surface without a code change or label re-training |
| Sub-5s PM Copilot median latency | For cached / previously-computed aggregates |
| Full workflow traceability | Every response replayable end-to-end via Workflow ID / Trace ID |

### 1.7 Expected Business Impact

Faster root-cause identification for quality issues (days instead of weeks), an auditable evidence trail for every product decision, early detection of emerging defects before they become large-scale returns, and a self-service natural-language interface that removes PM dependency on data teams for routine questions.

---

## 2. Requirements

### 2.1 Functional Requirements

| ID | Requirement | Owning Agent(s) |
|---|---|---|
| FR-01 | Ingest reviews from heterogeneous sources (files, APIs, transcripts) into a normalized schema | Review Ingestion |
| FR-02 | Clean, deduplicate, spam-filter, and language-normalize raw review text without altering original text in storage | Review Cleaning |
| FR-03 | Resolve free-text product mentions to a canonical Havells-style product/SKU ontology | Product Resolution |
| FR-04 | Discover complaint aspects from embeddings/clustering, with no predefined label set | Aspect Discovery |
| FR-05 | Produce aspect-level sentiment with a confidence score | Sentiment Analysis |
| FR-06 | Extract exact supporting review IDs/sentences for every claim | Evidence Extraction |
| FR-07 | Detect trend growth, decline, seasonality, and spikes per aspect/product/time window | Trend Intelligence |
| FR-08 | Cluster complaints into candidate root causes, grounded only in evidence | Root Cause Analysis |
| FR-09 | Generate engineering/PM recommendations referencing evidence | Recommendation |
| FR-10 | Verify every outbound claim against evidence; reject unsupported claims | Verification |
| FR-11 | Generate executive summaries, product reports, and charts | Report Generation |
| FR-12 | Provide a natural-language PM Copilot that always routes through the Orchestrator | Conversation |
| FR-13 | Expose full agent monitoring, Agent Cards, and workflow trace in the UI | Gateway / Frontend |

### 2.2 Non-Functional Requirements

| Category | Requirement |
|---|---|
| **Availability** | Each agent independently deployable and restartable; Orchestrator degrades gracefully (partial answer + explicit gap) if an agent is unavailable |
| **Scalability** | Stateless agent processes horizontally scalable behind the A2A router; DuckDB/Qdrant/Neo4j scale independently of agent compute |
| **Reliability** | At-least-once task delivery over A2A with idempotent task IDs; Orchestrator retry with exponential backoff |
| **Latency** | P50 < 2s for cached aggregate queries; P95 < 15s for novel multi-agent PM Copilot queries |
| **Security** | Every MCP tool call authenticated and scoped; no agent has direct DB credentials |
| **Maintainability** | SOLID + Repository Pattern + DI so a database or LLM backend can be swapped per-agent without touching others |
| **Observability** | Every A2A message and MCP call traced end-to-end (LangSmith + OpenTelemetry) with a single Trace ID |
| **Extensibility** | New agents register themselves via an Agent Card; Orchestrator discovers them with zero hardcoding |
| **Fault Tolerance** | Circuit breakers on MCP tool calls; Verification Agent is the compulsory last hop, so a failure anywhere upstream cannot produce an ungrounded answer |

---

## 3. System Architecture

### 3.1 High-Level Architecture

```mermaid
flowchart TB
    UI["User Interface\n(Next.js Enterprise Dashboard)"]
    GW["FastAPI Gateway\n(AuthN, Rate Limiting, Request Validation)"]
    ORCH["Orchestrator Agent\n(Planner · Router · State Manager)"]
    A2A["A2A Communication Layer"]

    subgraph AGENTS["Independent AI Agents (12)"]
        direction LR
        ING["Ingestion"]
        CLN["Cleaning"]
        PRD["Product Resolution"]
        ASP["Aspect Discovery"]
        SEN["Sentiment"]
        EVD["Evidence Extraction"]
        TRD["Trend Intelligence"]
        RCA["Root Cause"]
        REC["Recommendation"]
        VER["Verification"]
        RPT["Report Generation"]
        CONV["Conversation"]
    end

    MCP["MCP Tool Layer\n(10 Tool Servers)"]

    subgraph DB["Data Plane"]
        direction LR
        PG[(PostgreSQL)]
        NEO[(Neo4j)]
        QDR[(Qdrant)]
        DUCK[(DuckDB)]
        RED[(Redis)]
    end

    UI --> GW --> ORCH --> A2A --> AGENTS
    AGENTS --> MCP --> DB
    VER --> ORCH
    ORCH --> GW --> UI
```

### 3.2 C4 Context Diagram

```mermaid
C4Context
    title HAVA — System Context
    Person(pm, "Product Manager", "Asks questions about product quality and trends")
    Person(admin, "Data/Platform Admin", "Configures ingestion sources, monitors agents")
    System(hava, "HAVA Platform", "Multi-agent customer voice intelligence system")
    System_Ext(amazon, "Amazon Reviews 2023 Dataset", "McAuley Lab — simulated source")
    System_Ext(future, "Future Sources", "Havells site, Flipkart, Croma, Reliance Digital, Warranty, Call Center, Email")
    System_Ext(ollama, "Local Ollama Runtime", "Qwen2.5 inference")
    System_Ext(observ, "LangSmith / OTel Collector", "Tracing & evaluation")

    Rel(pm, hava, "Asks questions / views dashboards", "HTTPS")
    Rel(admin, hava, "Configures sources / monitors agents", "HTTPS")
    Rel(hava, amazon, "Ingests review batches", "File/HF Datasets")
    Rel(future, hava, "Will feed reviews via adapters", "REST/Webhook (future)")
    Rel(hava, ollama, "LLM inference requests", "HTTP")
    Rel(hava, observ, "Emits traces & spans", "OTLP")
```

### 3.3 C4 Container Diagram

```mermaid
C4Container
    title HAVA — Container Diagram
    Person(pm, "Product Manager")

    Container(web, "Web Dashboard", "Next.js / React / TailwindCSS", "Enterprise UI: PM Copilot, Trends, Knowledge Graph, Agent Monitoring")
    Container(gw, "API Gateway", "FastAPI", "AuthN, validation, request routing to Orchestrator")
    Container(orch, "Orchestrator", "LangGraph + Python", "Plans workflows, discovers agents, tracks execution state")
    Container(a2a, "A2A Layer", "gRPC/HTTP + JSON Envelope", "Agent-to-agent task routing and messaging")

    Container_Boundary(agents, "Agent Fleet (12 services)") {
        Container(ing, "Ingestion Agent", "FastAPI microservice")
        Container(clean, "Cleaning Agent", "FastAPI microservice")
        Container(aspect, "Aspect Discovery Agent", "FastAPI microservice")
        Container(sent, "Sentiment Agent", "FastAPI microservice")
        Container(evid, "Evidence Agent", "FastAPI microservice")
        Container(trend, "Trend Agent", "FastAPI microservice")
        Container(rca, "Root Cause Agent", "FastAPI microservice")
        Container(rec, "Recommendation Agent", "FastAPI microservice")
        Container(ver, "Verification Agent", "FastAPI microservice")
        Container(rpt, "Report Agent", "FastAPI microservice")
        Container(conv, "Conversation Agent", "FastAPI microservice")
        Container(prod, "Product Resolution Agent", "FastAPI microservice")
    }

    Container(mcp, "MCP Tool Servers", "Python MCP SDK", "10 scoped tool servers mediating all data access")
    ContainerDb(pg, "PostgreSQL", "Metadata store")
    ContainerDb(neo, "Neo4j", "Knowledge graph")
    ContainerDb(qdr, "Qdrant", "Vector store")
    ContainerDb(duck, "DuckDB", "Analytics engine")
    ContainerDb(red, "Redis", "Cache / short-term memory")
    Container(llm, "Ollama (Qwen2.5)", "Local LLM runtime")

    Rel(pm, web, "Uses", "HTTPS")
    Rel(web, gw, "Calls", "REST/JSON")
    Rel(gw, orch, "Delegates", "internal call")
    Rel(orch, a2a, "Routes tasks via")
    Rel(a2a, agents, "Delivers A2A messages to")
    Rel(agents, mcp, "Invoke tools via MCP", "stdio/HTTP")
    Rel(mcp, pg, "Reads/writes")
    Rel(mcp, neo, "Reads/writes")
    Rel(mcp, qdr, "Reads/writes")
    Rel(mcp, duck, "Reads/writes")
    Rel(mcp, red, "Reads/writes")
    Rel(agents, llm, "Inference calls")
```

### 3.4 C4 Component Diagram — Orchestrator

```mermaid
C4Component
    title Orchestrator — Component View
    Container_Boundary(orch, "Orchestrator Agent") {
        Component(planner, "Task Planner", "LangGraph Graph", "Decomposes PM/system requests into a DAG of agent tasks")
        Component(discovery, "Agent Discovery", "Agent Card Registry Client", "Resolves capability -> agent endpoint at runtime")
        Component(router, "A2A Router", "A2A Client", "Dispatches tasks, tracks Workflow/Trace IDs")
        Component(state, "Execution State Store", "Redis-backed", "Tracks in-flight workflow DAG state")
        Component(merger, "Result Merger", "Python", "Combines multi-agent outputs into a unified payload")
        Component(retry, "Retry/Failure Handler", "Backoff + Circuit Breaker", "Handles agent timeouts/errors")
        Component(memctl, "Memory Controller", "Short/Long-term Memory Client", "Reads/writes execution + conversation memory")
    }
    Rel(planner, discovery, "Queries capabilities")
    Rel(planner, router, "Emits task DAG to")
    Rel(router, state, "Updates")
    Rel(router, retry, "On failure, delegates to")
    Rel(router, merger, "Streams results to")
    Rel(merger, memctl, "Persists outcomes to")
```

### 3.5 Deployment Diagram

```mermaid
flowchart TB
    subgraph Host["Docker Compose Host"]
        subgraph FE["frontend network"]
            web[web: Next.js]
        end
        subgraph BE["backend network"]
            gw[gateway: FastAPI]
            orch[orchestrator]
            a2a_bus[a2a-router]
            ing[agent-ingestion]
            clean[agent-cleaning]
            prod[agent-product-resolution]
            aspect[agent-aspect-discovery]
            sent[agent-sentiment]
            evid[agent-evidence]
            trend[agent-trend]
            rca[agent-root-cause]
            rec[agent-recommendation]
            ver[agent-verification]
            rpt[agent-report]
            conv[agent-conversation]
            mcp1[mcp-postgres]
            mcp2[mcp-neo4j]
            mcp3[mcp-qdrant]
            mcp4[mcp-duckdb]
            mcp5[mcp-redis]
            mcp6[mcp-filesystem]
            mcp7[mcp-dataset-loader]
            mcp8[mcp-review-search]
            mcp9[mcp-embedding]
            mcp10[mcp-visualization]
        end
        subgraph DATA["data network"]
            pg[(postgres:5432)]
            neo[(neo4j:7687)]
            qdr[(qdrant:6333)]
            duck[(duckdb file-mount)]
            red[(redis:6379)]
            ollama[(ollama:11434)]
        end
        subgraph OBS["observability network"]
            otel[otel-collector]
            langsmith[langsmith-proxy]
        end
    end
    web -->|:3000| gw
    gw -->|:8000| orch
    orch --> a2a_bus --> ing & clean & prod & aspect & sent & evid & trend & rca & rec & ver & rpt & conv
    ing & clean & prod & aspect & sent & evid & trend & rca & rec & ver & rpt & conv --> mcp1 & mcp2 & mcp3 & mcp4 & mcp5 & mcp6 & mcp7 & mcp8 & mcp9 & mcp10
    mcp1 --> pg
    mcp2 --> neo
    mcp3 --> qdr
    mcp4 --> duck
    mcp5 --> red
    mcp9 --> ollama
    orch & ing & clean & aspect & sent & evid & trend & rca & rec & ver & rpt & conv -.traces.-> otel --> langsmith
```

---

## 4. Data Flow

### 4.1 End-to-End Pipeline

```mermaid
flowchart LR
    A["Amazon Reviews 2023\n(McAuley Lab)"] --> B["Review Ingestion Agent\n(normalize to canonical schema)"]
    B --> C["Review Cleaning Agent\n(dedupe, spam-filter, normalize)"]
    C --> D["Embedding Generation\n(bge-m3 via MCP)"]
    D --> E["Aspect Discovery Agent\n(clustering over embeddings)"]
    E --> F["Sentiment Analysis Agent\n(aspect-level sentiment)"]
    F --> G["Evidence Extraction Agent\n(review IDs + quotes + score)"]
    G --> H["Knowledge Graph\n(Neo4j: Product-Aspect-Review-Sentiment)"]
    G --> I["Qdrant\n(chunk-level vectors)"]
    G --> J["DuckDB\n(aggregated analytics facts)"]
    H --> K["PostgreSQL\n(canonical metadata + IDs)"]
    I --> K
    J --> K
    K --> L["Orchestrator"]
    L --> M["Relevant Agents\n(Trend / Root Cause / Recommendation / Report)"]
    M --> N["Verification Agent"]
    N --> O["Grounded Response\n(with citations, or 'Insufficient evidence available.')"]
```

Each stage writes its output to PostgreSQL as the system of record for IDs, while the analytical payload lands in the store best suited to its access pattern (Qdrant for semantic similarity, Neo4j for relationship traversal, DuckDB for OLAP aggregation). No agent downstream of Cleaning reads raw source-specific fields — everything is expressed in the canonical `NormalizedReview` schema, which is what allows new sources (Flipkart, Croma, warranty claims, call transcripts) to be added purely as new Ingestion Agent adapters.

### 4.2 Canonical Review Schema

```mermaid
classDiagram
    class NormalizedReview {
        +str review_id
        +str source
        +str product_sku
        +str raw_text
        +str cleaned_text
        +int rating
        +datetime review_timestamp
        +bool verified_purchase
        +int helpful_votes
        +str language
        +dict source_metadata
    }
    class Product {
        +str sku
        +str canonical_name
        +str category
        +list~str~ aliases
    }
    class Aspect {
        +str aspect_id
        +str label
        +str description
        +datetime discovered_at
        +float cluster_centroid_ref
    }
    class SentimentRecord {
        +str review_id
        +str aspect_id
        +str sentiment
        +float confidence
    }
    class Evidence {
        +str evidence_id
        +str claim_id
        +list~str~ review_ids
        +list~str~ supporting_quotes
        +float evidence_score
    }
    NormalizedReview "1" --> "1" Product
    NormalizedReview "1" --> "*" SentimentRecord
    SentimentRecord "*" --> "1" Aspect
    Evidence "*" --> "*" NormalizedReview
```

---

## 5. A2A Protocol Architecture

### 5.1 Why A2A

Direct Python function calls between agents would collapse the system back into a monolith: any agent's crash, version change, or slow model call would directly propagate into the caller, and independent deployability would be lost. A2A gives HAVA:

- **Process/language isolation** — every agent is a separately deployable service reachable only through its A2A endpoint.
- **Uniform envelope** — Workflow ID, Trace ID, Task, Sender, Receiver, Context, Payload, Confidence, and Timestamp are present on every message, giving the Orchestrator (and OpenTelemetry) a consistent unit to retry, trace, and audit.
- **Capability-based discovery** — the Orchestrator picks agents by capability declared in their Agent Card, not by a hardcoded call graph, so new agents can be added without touching the planner.

### 5.2 A2A Message Envelope

```json
{
  "workflow_id": "wf_8f2a1c",
  "trace_id": "tr_51e9b7",
  "task": "extract_aspect_sentiment",
  "sender": "orchestrator",
  "receiver": "agent.sentiment_analysis",
  "context": {
    "product_sku": "HAV-CF-2201",
    "time_window": "2026-04-01/2026-07-01",
    "previous_outputs": ["agent.aspect_discovery:asp_run_2291"]
  },
  "payload": {
    "review_ids": ["r_10234", "r_10235", "r_10240"]
  },
  "confidence": null,
  "timestamp": "2026-07-15T09:12:44Z"
}
```

### 5.3 A2A Sequence Diagram — PM Copilot Query

```mermaid
sequenceDiagram
    autonumber
    participant PM as Product Manager
    participant UI as Web Dashboard
    participant GW as FastAPI Gateway
    participant ORCH as Orchestrator
    participant CONV as Conversation Agent
    participant ASP as Aspect Discovery
    participant SEN as Sentiment
    participant EVD as Evidence Extraction
    participant TRD as Trend Intelligence
    participant VER as Verification Agent

    PM->>UI: "Why are ceiling fan noise complaints rising?"
    UI->>GW: POST /api/v1/copilot/query
    GW->>ORCH: forward request (trace_id issued)
    ORCH->>CONV: A2A task: interpret_query
    CONV-->>ORCH: intent = trend_explanation(aspect="motor_noise", product="ceiling_fan")
    ORCH->>ASP: A2A task: resolve_aspect
    ASP-->>ORCH: aspect_id=asp_014 (confidence 0.91)
    ORCH->>TRD: A2A task: compute_trend(aspect_id, window)
    TRD-->>ORCH: trend=growing, slope=+18%/mo
    ORCH->>SEN: A2A task: get_sentiment_breakdown
    SEN-->>ORCH: negative=74%, neutral=12%, positive=14%
    ORCH->>EVD: A2A task: extract_evidence(aspect_id, top_k=8)
    EVD-->>ORCH: review_ids + quotes + evidence_score
    ORCH->>VER: A2A task: verify_response(draft, evidence)
    alt evidence sufficient
        VER-->>ORCH: verified=true, citations attached
        ORCH-->>GW: grounded answer + citations
    else evidence insufficient
        VER-->>ORCH: verified=false, reason
        ORCH-->>GW: "Insufficient evidence available."
    end
    GW-->>UI: response
    UI-->>PM: rendered answer with evidence panel
```

### 5.4 Task Routing, Retries, and Timeouts

- **Routing:** the Planner emits a task DAG; each node names a *capability* (e.g., `compute_trend`), and the A2A Router resolves it to a concrete agent endpoint via the Agent Card registry (supports multiple agents offering the same capability for load balancing).
- **Timeouts:** each task carries a per-capability default timeout (configurable in `.env`); Sentiment/Aspect Discovery default to 10s, Report Generation to 30s.
- **Retries:** exponential backoff (base 500ms, factor 2, max 3 attempts) on transient failures (timeout, 5xx); non-idempotent tasks are guarded by a task-level idempotency key derived from `workflow_id + task + payload_hash`.
- **Failure handling:** after retries are exhausted, the Orchestrator marks the DAG node `failed`, continues with any independent branches, and the Verification Agent downgrades the final answer's confidence or returns "Insufficient evidence available." if the failed node was load-bearing for the claim.

### 5.5 A2A Communication Diagram

```mermaid
flowchart TB
    ORCH((Orchestrator))
    ORCH <-->|A2A| ING(Ingestion)
    ORCH <-->|A2A| CLN(Cleaning)
    ORCH <-->|A2A| PRD(Product Resolution)
    ORCH <-->|A2A| ASP(Aspect Discovery)
    ORCH <-->|A2A| SEN(Sentiment)
    ORCH <-->|A2A| EVD(Evidence Extraction)
    ORCH <-->|A2A| TRD(Trend Intelligence)
    ORCH <-->|A2A| RCA(Root Cause)
    ORCH <-->|A2A| REC(Recommendation)
    ORCH <-->|A2A| VER(Verification)
    ORCH <-->|A2A| RPT(Report Generation)
    ORCH <-->|A2A| CONV(Conversation)
    VER -.final gate.-> ORCH
```

---

## 6. Orchestrator Agent

### 6.1 Responsibilities

Receive requests, discover agents dynamically via Agent Cards, decompose the request into a task DAG, route tasks over A2A, track execution state, merge outputs, retry failures, and hand the assembled draft to the Verification Agent before returning a response. The Orchestrator never hardcodes "run Trend then Root Cause then Recommendation" — that sequence is derived at runtime from declared capabilities and data dependencies between task outputs/inputs.

### 6.2 Orchestrator State Machine

```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> Planning: parse intent
    Planning --> AgentDiscovery: resolve capabilities via Agent Cards
    AgentDiscovery --> Dispatching: build task DAG
    Dispatching --> AwaitingResults: send A2A tasks
    AwaitingResults --> Retrying: task failed (retryable)
    Retrying --> AwaitingResults: resend
    AwaitingResults --> Merging: all required nodes complete
    Retrying --> PartialFailure: retries exhausted
    PartialFailure --> Merging: continue with available nodes
    Merging --> Verifying: send draft to Verification Agent
    Verifying --> Grounded: evidence sufficient
    Verifying --> Insufficient: evidence insufficient
    Grounded --> [*]
    Insufficient --> [*]
```

### 6.3 Dynamic Agent Discovery

On startup, and on a periodic refresh interval, the Orchestrator queries the Agent Card Registry (backed by PostgreSQL, populated by each agent's self-registration on boot) and builds an in-memory `capability -> [endpoints]` map. Planning never references an agent by name — only by the capability strings declared in Section 8.

### 6.4 Memory Management

The Orchestrator's Memory Controller persists: (a) the task DAG and per-node status to Redis for the lifetime of the workflow (short-term/execution memory), and (b) the finalized, verified response plus its evidence set to PostgreSQL/Neo4j for reuse as long-term/semantic memory in future related queries (see Section 13).

---

## 7. Agent Documentation

> Every agent below follows the same fixed template: **Persona, Goal, Responsibilities, Knowledge, Context, Memory, Tools, Reasoning/Prompt Strategy, Input/Output Schema, Agent Card summary, Failure Scenarios, Optimization, Evaluation.** Full Agent Card JSON is in Section 8.

### 7.1 Review Ingestion Agent

- **Persona:** Senior Data Engineer.
- **Goal:** Import review datasets from any configured source into the canonical `NormalizedReview` schema without loss of original text.
- **Responsibilities:** Source adapter selection, schema mapping, batch/stream ingestion, checkpointing, deduplication key assignment (`review_id` hash of source + native ID).
- **Knowledge:** CSV/JSON/Parquet parsing, Amazon Reviews 2023 schema, Flipkart-style schema (future), HF Datasets API.
- **Context received:** ingestion job config, source credentials reference, time window/backfill range.
- **Memory:** `ImportedDatasets` ledger (source, batch id, row count, checksum) in PostgreSQL — prevents re-ingesting the same batch.
- **Tools:** Filesystem MCP, Dataset Loader MCP.
- **Reasoning strategy:** deterministic (no LLM call) — this agent is a data-engineering component, not a reasoning agent; it only uses rules/schema mapping.
- **Input schema:** `{source, path_or_uri, category_filter, since_timestamp}`
- **Output schema:** `{batch_id, rows_ingested, rows_skipped_duplicate, schema_version}`
- **Failure scenarios:** malformed row → quarantine row + continue; source unreachable → mark batch `failed`, notify Orchestrator with retryable=true.
- **Optimization:** streaming/chunked reads to bound memory; parallel category shards.
- **Evaluation:** ingestion completeness (rows expected vs. ingested), duplicate rate, schema-mapping error rate.

### 7.2 Review Cleaning Agent

- **Persona:** NLP Preprocessing Specialist.
- **Goal:** Produce a clean, normalized text field for embedding/analysis while preserving `raw_text` verbatim in storage.
- **Responsibilities:** language detection, spam/bot filtering, HTML/emoji normalization, typo correction, boilerplate stripping.
- **Knowledge:** language ID models, spam heuristics + classifier, emoji-to-sentiment mapping tables, typo-correction lexicon.
- **Memory:** `CleaningRules` (versioned rule set + spam classifier threshold) in PostgreSQL.
- **Tools:** Cleaning MCP (wraps langdetect, spam classifier, normalizer).
- **Reasoning strategy:** hybrid — rule-based normalization + lightweight classifier; LLM used only for ambiguous spam/genuine borderline cases, with the decision logged.
- **Input schema:** `{review_id, raw_text}`
- **Output schema:** `{review_id, cleaned_text, language, is_spam, spam_confidence}`
- **Failure scenarios:** language detector low-confidence → tag `language=unknown`, still process (never drop silently).
- **Optimization:** batched inference for spam classifier; cache language detection per near-duplicate text hash.
- **Evaluation:** spam precision/recall against a labeled holdout, language-detection accuracy.

### 7.3 Product Resolution Agent

- **Persona:** Product Catalog Specialist.
- **Goal:** Resolve free-text product mentions/aliases to a canonical SKU in the Havells-style product ontology.
- **Responsibilities:** alias matching, fuzzy/semantic SKU resolution, ontology maintenance.
- **Memory:** `ProductOntology` graph (also mirrored into Neo4j as `Product` nodes).
- **Tools:** Product Metadata MCP, Embedding Generation MCP (for semantic alias matching).
- **Reasoning strategy:** embedding similarity search over the ontology + confidence threshold; below threshold, flagged for human-in-the-loop review rather than guessed.
- **Input schema:** `{review_id, product_metadata_raw}`
- **Output schema:** `{review_id, product_sku, resolution_confidence, resolution_method}`
- **Failure scenarios:** no match above threshold → `product_sku=UNRESOLVED`, routed to a review queue, never silently assigned.
- **Evaluation:** resolution accuracy against a labeled sample, unresolved rate over time.

### 7.4 Aspect Discovery Agent

- **Persona:** Voice of Customer Research Specialist.
- **Goal:** Discover complaint/praise aspects dynamically from the embedding space — no predefined label list.
- **Responsibilities:** run semantic clustering (BERTopic-style: UMAP dimensionality reduction + HDBSCAN clustering over bge-m3 embeddings) per product category and time window; name clusters via LLM summarization of top representative sentences; merge/split clusters as new data arrives (topic drift handling).
- **Knowledge:** topic modeling theory, semantic clustering, BERTopic concepts, embedding geometry.
- **Memory:** `AspectOntology` — living registry of discovered aspects with centroid references, first-seen timestamp, and merge history.
- **Tools:** Embedding Generation MCP, Qdrant MCP, Statistics MCP.
- **Reasoning strategy:** unsupervised clustering (deterministic given embeddings) + LLM used strictly for **labeling** an already-formed cluster from its evidence sentences, never for inventing aspects unsupported by clustering output.
- **Input schema:** `{product_sku, time_window, review_ids[]}`
- **Output schema:** `{aspect_id, label, description, member_review_ids[], cluster_quality_score}`
- **Failure scenarios:** cluster too small/noisy (below min-cluster-size) → discarded, not forced into an existing aspect.
- **Optimization:** incremental clustering (only re-cluster new reviews against existing centroids where similarity is high; full re-cluster on a schedule).
- **Evaluation:** Aspect Precision/Recall/F1 against a human-labeled sample, cluster stability across re-runs.

### 7.5 Sentiment Analysis Agent

- **Persona:** Customer Experience Analyst.
- **Goal:** Aspect-level sentiment classification with confidence, not review-level.
- **Responsibilities:** for each `(review_id, aspect_id)` pair, extract the relevant span and classify sentiment.
- **Memory:** none persistent beyond the run (stateless classifier agent); reads Aspect Ontology as context.
- **Tools:** Review Search MCP, Statistics MCP.
- **Reasoning strategy:** LLM few-shot classification constrained to `{positive, negative, neutral, mixed}` with a required confidence score; low-confidence outputs are still emitted (never silently dropped) so downstream Verification can weigh them appropriately.
- **Output schema:** `{review_id, aspect_id, sentiment, confidence}`
- **Evaluation:** Sentiment Accuracy against labeled holdout, calibration (confidence vs. actual correctness).

### 7.6 Evidence Extraction Agent

- **Persona:** Evidence Mining Specialist.
- **Goal:** For any claim, produce the exact review IDs and supporting sentences that justify it.
- **Responsibilities:** span extraction, quote selection (most representative, shortest sufficient span), evidence scoring (based on retrieval similarity + sentiment confidence + helpful-vote weighting).
- **Tools:** Qdrant MCP (semantic retrieval), Review Search MCP, PostgreSQL MCP.
- **Reasoning strategy:** retrieval-first — never generates a quote; only selects verbatim spans from stored `raw_text`/`cleaned_text`.
- **Output schema:** `{claim_id, review_ids[], supporting_quotes[], evidence_score}`
- **Failure scenarios:** fewer than the minimum evidence threshold (configurable, default 3 independent reviews) → returns `evidence_sufficient=false`.
- **Evaluation:** Evidence Recall, Citation Precision, Retrieval Recall@K, MRR.

### 7.7 Trend Intelligence Agent

- **Persona:** Business Intelligence Analyst.
- **Goal:** Detect complaint growth/decline, emerging trends, seasonality, and spikes.
- **Responsibilities:** time-series aggregation per aspect/product, changepoint/spike detection, seasonal decomposition.
- **Memory:** `HistoricalTrends` (rolling aggregates) in DuckDB.
- **Tools:** DuckDB MCP, Statistics MCP, Visualization MCP.
- **Reasoning strategy:** purely statistical (STL decomposition, CUSUM/z-score spike detection) — no LLM in the numeric computation path; LLM only used afterward to phrase the statistical result in natural language, with the numbers passed through unmodified.
- **Output schema:** `{aspect_id, product_sku, trend_direction, slope, spike_detected, spike_window, seasonality_component}`
- **Evaluation:** backtested spike-detection precision/recall against known historical events.

### 7.8 Root Cause Analysis Agent

- **Persona:** Manufacturing Quality Engineer.
- **Goal:** Cluster complaints and propose probable root causes, strictly from evidence, never hallucinated.
- **Responsibilities:** co-occurrence analysis across aspects (e.g., "motor noise" + "vibration" + "recent batch code"), causal-hypothesis generation constrained to patterns actually observed in the evidence set.
- **Tools:** Neo4j MCP (graph traversal for co-occurring aspects/products/time), Statistics MCP.
- **Reasoning strategy:** graph pattern-mining first (frequent co-occurring aspect subgraphs) → LLM proposes a plain-language root-cause hypothesis labeled explicitly as a *hypothesis* with its supporting co-occurrence statistics attached; the agent is prohibited by prompt constraint from asserting a root cause with no statistical co-occurrence support.
- **Output schema:** `{root_cause_id, hypothesis, supporting_aspect_ids[], co_occurrence_score, evidence_ids[]}`
- **Evaluation:** human-reviewed root-cause plausibility rate, hallucination rate (claims lacking co-occurrence support — target 0%).

### 7.9 Recommendation Agent

- **Persona:** Senior Product Manager.
- **Goal:** Generate engineering/PM recommendations that reference specific evidence.
- **Tools:** Review Search MCP, PostgreSQL MCP.
- **Reasoning strategy:** each recommendation must be templated as `Because <evidence citation>, consider <action>` — the prompt template structurally forces the citation before the recommendation clause.
- **Output schema:** `{recommendation_id, action, rationale, cited_evidence_ids[], priority}`
- **Evaluation:** citation coverage (100% required), PM-rated usefulness (offline survey).

### 7.10 Verification Agent

- **Persona:** Compliance Officer.
- **Goal:** Verify every statement in a draft response before it leaves the system.
- **Responsibilities:** for every claim sentence in the draft, confirm it maps to at least one Evidence record with review IDs; compute an overall confidence; reject (and trigger regeneration or fallback) any claim lacking evidence.
- **Reasoning strategy:** deterministic claim-to-evidence matching (string/semantic alignment between claim and cited evidence) — this is the one agent explicitly forbidden from "smoothing over" a gap; on any unsupported claim the whole response is downgraded to "Insufficient evidence available." for that portion.
- **Output schema:** `{verified: bool, verified_claims[], rejected_claims[], overall_confidence}`
- **Evaluation:** Faithfulness, Hallucination Rate, Grounding Accuracy — this agent's own recall/precision on catching unsupported claims is independently evaluated against an adversarial test set of intentionally ungrounded drafts.

### 7.11 Report Generation Agent

- **Persona:** Executive Business Analyst.
- **Goal:** Produce executive summaries, product reports, and chart specifications from verified outputs only.
- **Tools:** Visualization MCP, PostgreSQL MCP.
- **Reasoning strategy:** template-driven composition over already-verified claims; never introduces new claims.
- **Output schema:** `{report_id, sections[], chart_specs[], source_claim_ids[]}`

### 7.12 Conversation Agent

- **Persona:** AI Product Analyst.
- **Goal:** Interpret PM natural-language questions into structured intents, and relay the Orchestrator's grounded answer back conversationally.
- **Constraint:** **never answers directly** — every question is forwarded to the Orchestrator as an A2A task; the Conversation Agent only does intent parsing (in) and response phrasing (out) around content the Orchestrator/Verification Agent already produced.
- **Output schema:** `{intent, entities, resolved_capabilities_needed[]}` (request) / `{natural_language_answer, citations[]}` (response phrasing)

---

## 8. Agent Cards

### 8.1 Purpose

An Agent Card is a self-describing manifest each agent publishes so the Orchestrator can discover it and route work to it without hardcoded knowledge of its existence. It is the single source of truth for what an agent can do, what it needs, and where to reach it.

### 8.2 Schema

```json
{
  "name": "string",
  "version": "semver",
  "description": "string",
  "persona": "string",
  "capabilities": ["string"],
  "knowledge": ["string"],
  "memory": ["string"],
  "context_requirements": ["string"],
  "supported_tasks": ["string"],
  "tools": ["mcp_server_name"],
  "dependencies": ["agent_name"],
  "input_schema": "$ref json-schema",
  "output_schema": "$ref json-schema",
  "a2a_endpoint": "url",
  "health_endpoint": "url",
  "metrics_endpoint": "url"
}
```

### 8.3 Example — Sentiment Analysis Agent Card

```json
{
  "name": "agent.sentiment_analysis",
  "version": "1.2.0",
  "description": "Aspect-level sentiment classification with confidence scoring.",
  "persona": "Customer Experience Analyst",
  "capabilities": ["classify_aspect_sentiment", "get_sentiment_breakdown"],
  "knowledge": ["aspect_ontology_v3"],
  "memory": ["none-persistent"],
  "context_requirements": ["aspect_id", "review_ids"],
  "supported_tasks": ["classify_aspect_sentiment"],
  "tools": ["mcp.review_search", "mcp.statistics"],
  "dependencies": ["agent.aspect_discovery"],
  "input_schema": "schemas/sentiment_input.json",
  "output_schema": "schemas/sentiment_output.json",
  "a2a_endpoint": "http://agent-sentiment:9006/a2a",
  "health_endpoint": "http://agent-sentiment:9006/health",
  "metrics_endpoint": "http://agent-sentiment:9006/metrics"
}
```

### 8.4 Discovery, Lifecycle, and Versioning

- **Discovery:** on boot, each agent `PUT`s its Agent Card to the registry service (backed by PostgreSQL); the Orchestrator polls/subscribes for changes.
- **Lifecycle:** `registering -> healthy -> degraded (health check failing) -> deregistered (TTL expiry with no heartbeat)`.
- **Versioning:** Agent Cards are semver'd; the Orchestrator can pin a capability to a version range for staged rollout, and multiple versions of the same agent may run concurrently during migration.

---

## 9. Model Context Protocol (MCP) Layer

### 9.1 What and Why

MCP is the single mediation layer between agents and every external capability — databases, filesystem, embeddings, statistics, visualization. No agent holds a database credential or a raw SQL/Cypher connection. This gives HAVA: a single place to enforce access scope per agent, a single place to log every state-changing or state-reading operation, and the ability to swap an underlying database (e.g., DuckDB → ClickHouse) by changing one MCP server's implementation with zero change to any agent.

### 9.2 MCP Servers

| Server | Wraps | Used By |
|---|---|---|
| Filesystem MCP | Local dataset files, checkpoints | Ingestion |
| Dataset Loader MCP | HF Datasets API / Amazon Reviews 2023 | Ingestion |
| Review Search MCP | Full-text + metadata search over PostgreSQL | Sentiment, Evidence, Recommendation |
| Embedding Generation MCP | bge-m3 inference | Cleaning (dedupe), Aspect Discovery, Product Resolution |
| PostgreSQL MCP | Canonical metadata CRUD | most agents |
| Neo4j MCP | Cypher queries, graph writes | Root Cause, Product Resolution, Knowledge Graph pages |
| Qdrant MCP | Vector upsert/search | Aspect Discovery, Evidence Extraction |
| DuckDB MCP | OLAP aggregation queries | Trend Intelligence |
| Redis MCP | Cache get/set, short-term memory | Orchestrator, Conversation |
| Statistics MCP | STL decomposition, spike detection, co-occurrence stats | Trend, Root Cause |
| Visualization MCP | Chart spec generation (Recharts-compatible JSON) | Report Generation |
| Product Metadata MCP | Product ontology reads/writes | Product Resolution |

### 9.3 MCP Architecture Diagram

```mermaid
flowchart TB
    subgraph Agents
        A1[Aspect Discovery]
        A2[Evidence Extraction]
        A3[Trend Intelligence]
        A4[Root Cause]
    end
    subgraph MCPLayer["MCP Tool Layer"]
        M1[mcp.embedding]
        M2[mcp.qdrant]
        M3[mcp.duckdb]
        M4[mcp.neo4j]
        M5[mcp.statistics]
        M6[mcp.postgres]
    end
    subgraph Stores
        Q[(Qdrant)]
        D[(DuckDB)]
        N[(Neo4j)]
        P[(PostgreSQL)]
        O[(Ollama)]
    end
    A1 --> M1 --> O
    A1 --> M2 --> Q
    A2 --> M2
    A2 --> M6 --> P
    A3 --> M3 --> D
    A3 --> M5
    A4 --> M4 --> N
    A4 --> M5
```

### 9.4 How Agents Use Tools

Each agent's LangGraph node declares the MCP tools it is permitted to call (allow-listed in its Agent Card `tools` field). MCP calls are synchronous request/response over stdio (local) or HTTP (containerized), each stamped with the originating `trace_id` so a single DB query in a slow trend report can be pinpointed in OpenTelemetry.

---

## 10. Database Design

### 10.1 PostgreSQL — Canonical Metadata

**Purpose:** system of record for reviews, products, agent cards, workflow ledgers, evidence records — anything requiring transactional integrity and relational joins.

```mermaid
erDiagram
    REVIEW ||--o{ SENTIMENT_RECORD : has
    REVIEW }o--|| PRODUCT : about
    PRODUCT ||--o{ ASPECT_MENTION : "mentioned in"
    ASPECT ||--o{ SENTIMENT_RECORD : scores
    ASPECT ||--o{ EVIDENCE : "supports claims about"
    EVIDENCE }o--o{ REVIEW : cites
    WORKFLOW ||--o{ TASK_EXECUTION : contains
    AGENT_CARD ||--o{ TASK_EXECUTION : "executed by"

    REVIEW {
        string review_id PK
        string source
        string product_sku FK
        text raw_text
        text cleaned_text
        int rating
        timestamp review_timestamp
        bool verified_purchase
        int helpful_votes
        string language
    }
    PRODUCT {
        string sku PK
        string canonical_name
        string category
    }
    ASPECT {
        string aspect_id PK
        string label
        text description
        timestamp discovered_at
    }
    SENTIMENT_RECORD {
        string review_id FK
        string aspect_id FK
        string sentiment
        float confidence
    }
    EVIDENCE {
        string evidence_id PK
        string claim_id
        float evidence_score
    }
    WORKFLOW {
        string workflow_id PK
        string trace_id
        string status
        timestamp created_at
    }
    TASK_EXECUTION {
        string task_id PK
        string workflow_id FK
        string agent_name
        string status
        int retry_count
    }
    AGENT_CARD {
        string name PK
        string version
        string a2a_endpoint
        string status
    }
```

**Indexes:** B-tree on `review.product_sku`, `review.review_timestamp`; GIN index on `review.cleaned_text` for full-text search fallback; composite index on `sentiment_record(aspect_id, review_id)`.

**Scaling:** read replicas for the Review Search MCP's read-heavy workload; partitioning `review` by `review_timestamp` (monthly) for retention/archival.

### 10.2 Neo4j — Knowledge Graph

Purpose, schema, and Cypher examples are covered in Section 12.

### 10.3 Qdrant — Vector Store

**Purpose:** chunk-level semantic vectors of cleaned review text (and aspect cluster centroids) for similarity search feeding Aspect Discovery, Evidence Extraction, and the PM Copilot's retrieval-augmented answers.

**Schema (collection `review_chunks`):** payload = `{review_id, product_sku, aspect_id (nullable pre-discovery), chunk_index, cleaned_text, rating, review_timestamp}`; vector = 1024-dim bge-m3 embedding; distance = cosine.

**Scaling:** sharded by product category collection (`review_chunks_fans`, `review_chunks_heaters`, ...) to bound per-collection size and allow independent reindexing.

### 10.4 DuckDB — Analytics Engine

**Purpose:** fast OLAP aggregation over the review/sentiment fact table for Trend Intelligence — time-bucketed counts, rolling averages, changepoint inputs — without loading PostgreSQL's OLTP path.

**Schema:** a denormalized `fact_sentiment_daily(product_sku, aspect_id, date, sentiment, review_count, avg_confidence)` table, refreshed incrementally from PostgreSQL via a scheduled MCP job.

**Scaling:** DuckDB operates over Parquet files on shared storage; horizontal scale is achieved by partitioning Parquet by product category and year.

### 10.5 Redis — Cache & Short-Term Memory

**Purpose:** Orchestrator execution-state store (per-workflow DAG status), Conversation Agent's session context, and a query-result cache keyed by `(intent_hash, time_window)` to hit the sub-2s P50 latency target on repeated PM questions.

**Scaling:** Redis Cluster with key-slot sharding by `workflow_id` prefix; TTL-based eviction for execution state (24h) vs. longer TTL for the result cache (1h, configurable).

---

## 11. Vector Search & Retrieval

### 11.1 Embeddings

All semantic operations use **BAAI/bge-m3**, chosen for strong multilingual, multi-granularity (dense + sparse + ColBERT-style) retrieval quality, run locally to avoid sending review text to an external API.

### 11.2 Chunking Strategy

Reviews are chunked at the sentence-group level (2–3 sentences per chunk, sliding with 1-sentence overlap) rather than whole-review, because a single review frequently discusses multiple unrelated aspects — whole-review embedding would blur the vector and hurt aspect-level retrieval precision.

### 11.3 Similarity Search, Ranking, Retrieval

Qdrant cosine similarity retrieval returns a candidate set, which is then re-ranked by a weighted score combining: semantic similarity, `helpful_votes` (log-scaled), `verified_purchase` boost, and recency decay — so the Evidence Extraction Agent surfaces credible, current, representative quotes rather than merely the closest vector.

### 11.4 Retrieval → Grounding

Every retrieved chunk carries its `review_id` forward through Evidence Extraction into the final citation — retrieval output is never paraphrased away from its source ID, which is what makes Section 14's grounding guarantee enforceable.

---

## 12. Knowledge Graph

### 12.1 Ontology

**Nodes:** `Product`, `Aspect`, `Review`, `RootCause`, `TimeWindow`, `Source`.
**Edges:** `(Review)-[:ABOUT]->(Product)`, `(Review)-[:MENTIONS {sentiment, confidence}]->(Aspect)`, `(Aspect)-[:CO_OCCURS_WITH {score}]->(Aspect)`, `(RootCause)-[:EXPLAINS]->(Aspect)`, `(RootCause)-[:SUPPORTED_BY]->(Review)`, `(Review)-[:FROM]->(Source)`.

### 12.2 Knowledge Graph Diagram

```mermaid
graph LR
    P1((Product: Ceiling Fan HAV-CF-2201))
    A1((Aspect: Motor Noise))
    A2((Aspect: Remote Pairing))
    RC1((RootCause: Bearing batch defect))
    R1[Review r_10234]
    R2[Review r_10240]
    R3[Review r_10291]

    R1 -->|ABOUT| P1
    R2 -->|ABOUT| P1
    R3 -->|ABOUT| P1
    R1 -->|MENTIONS negative 0.88| A1
    R2 -->|MENTIONS negative 0.91| A1
    R3 -->|MENTIONS neutral 0.55| A2
    A1 -->|CO_OCCURS_WITH 0.74| A2
    RC1 -->|EXPLAINS| A1
    RC1 -->|SUPPORTED_BY| R1
    RC1 -->|SUPPORTED_BY| R2
```

### 12.3 Cypher Examples

```cypher
// Aspects co-occurring with "Motor Noise" above a confidence threshold
MATCH (a:Aspect {label: "Motor Noise"})-[c:CO_OCCURS_WITH]->(b:Aspect)
WHERE c.score > 0.6
RETURN b.label, c.score ORDER BY c.score DESC;

// All reviews supporting a given root cause hypothesis
MATCH (rc:RootCause {id: $root_cause_id})-[:SUPPORTED_BY]->(r:Review)
RETURN r.review_id, r.cleaned_text, r.rating;

// Fastest-growing aspect for a product in the last 90 days
MATCH (r:Review)-[m:MENTIONS]->(a:Aspect)-[:OF_PRODUCT]->(p:Product {sku: $sku})
WHERE r.review_timestamp > datetime() - duration('P90D')
RETURN a.label, count(r) AS mentions, avg(m.confidence) AS avg_confidence
ORDER BY mentions DESC LIMIT 5;
```

### 12.4 Reasoning & Traversal

The Root Cause Agent traverses `CO_OCCURS_WITH` subgraphs to find aspect clusters that move together over time (a proxy for a shared physical cause), and the Recommendation Agent traverses `EXPLAINS`/`SUPPORTED_BY` to ensure every recommendation is anchored to a graph-verifiable evidence chain, not a free-floating LLM assertion.

---

## 13. Memory Architecture

### 13.1 Memory Types

| Type | Store | Scope | Example |
|---|---|---|---|
| Short-Term | Redis | Current workflow / conversation turn | Task DAG execution state, chat turn context |
| Long-Term | PostgreSQL | Cross-session | Historical insights, complaint trend history, aspect evolution log |
| Semantic | Qdrant | Cross-session | Chunk embeddings for retrieval-augmented answers |
| Knowledge | Neo4j | Cross-session | Product/Aspect/RootCause relationship graph |
| Execution | Redis + PostgreSQL (archived) | Per workflow, archived after completion | Full A2A message trace for replay/audit |

### 13.2 Memory Lifecycle

```mermaid
flowchart LR
    subgraph Write
        W1[Agent completes task] --> W2["Write result to Execution Memory (Redis)"]
        W2 --> W3{Workflow complete?}
        W3 -->|yes| W4["Archive to Long-Term Memory (Postgres)"]
        W4 --> W5["Update Semantic Memory (Qdrant upsert)"]
        W5 --> W6["Update Knowledge Memory (Neo4j merge)"]
    end
    subgraph Read
        R1[New request] --> R2["Check Short-Term (session context)"]
        R2 --> R3["Check Semantic (vector recall of similar past queries)"]
        R3 --> R4["Check Knowledge Graph (related entities)"]
        R4 --> R5["Check Long-Term (prior verified answers)"]
        R5 --> R6[Assemble Context for Orchestrator Planning]
    end
    W6 -.feeds.-> R3
```

Memories are updated only with **verified** output (post-Verification Agent) — this prevents an unverified hallucination from ever being written into long-term/semantic memory and later resurfacing as false context for a future query.

---

## 14. Grounding & Anti-Hallucination Pipeline

### 14.1 Pipeline Stages

```mermaid
flowchart LR
    D[Draft Response\nfrom Recommendation/Trend/RootCause Agents] --> E1[Evidence Retrieval\nEvidence Extraction Agent]
    E1 --> E2[Evidence Verification\nVerification Agent: claim-to-evidence alignment]
    E2 --> E3{Every claim\nhas evidence?}
    E3 -->|Yes| C1[Citation Generation\nreview_ids + quotes attached]
    C1 --> C2[Confidence Calculation\nweighted by evidence_score + sentiment_confidence]
    C2 --> R1[Grounded Response Returned]
    E3 -->|No, partially| C3[Strip unsupported claims]
    C3 --> C4{Any claim remains?}
    C4 -->|Yes| C1
    C4 -->|No| R2["Insufficient evidence available."]
```

### 14.2 Confidence Calculation

`overall_confidence = mean(evidence_score_i * sentiment_confidence_i)` across all cited claims, discounted by a coverage penalty if the number of independent supporting reviews is below the configured minimum (default 3). Confidence is surfaced in the UI evidence panel alongside every claim.

### 14.3 Hallucination Prevention Controls

- Evidence Extraction never generates text — it only selects verbatim spans from stored `raw_text`/`cleaned_text`.
- Numeric trend/statistics are computed deterministically (Section 7.7) and passed through the LLM phrasing step unmodified — the LLM is prompted to *never alter numbers*, and a post-generation regex/number-match check against the source statistics rejects any mismatch.
- The Verification Agent is a compulsory hop for every response leaving the Orchestrator — there is no code path that returns an agent draft directly to the Gateway.
- Below the minimum-evidence threshold, the system returns the literal string `"Insufficient evidence available."` rather than a hedged guess.

---

## 15. Dataset

### 15.1 Why Amazon Reviews 2023

The [Amazon Reviews 2023 dataset](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023) (McAuley Lab, [reference site](https://amazon-reviews-2023.github.io/)) provides large-scale, real, verified-purchase-flagged review text with timestamps and helpful-vote counts spanning appliance-adjacent categories (Home & Kitchen, Tools & Home Improvement), making it a realistic stand-in for Havells' own review volume and structure while the platform is built and evaluated ahead of a live Havells/Flipkart/Croma integration.

### 15.2 Structure & Fields Used

`review_id`, `text`, `rating`, `timestamp`, `verified_purchase`, `helpful_vote`, `parent_asin`/product metadata (title, category, brand-equivalent).

### 15.3 Preprocessing & Normalization

Only **product metadata** is normalized into Havells-style categories (e.g., a generic "electric fan" listing mapped to a synthetic `HAV-CF-####` SKU under category `Ceiling Fans`) purely for demonstration; **review text is never modified**, satisfying the "no fabricated evidence" requirement — every citation traces to unaltered original text.

### 15.4 Mapping to Havells

| Amazon Category | Simulated Havells Category |
|---|---|
| Home & Kitchen > Fans | Ceiling Fans / Pedestal Fans |
| Home & Kitchen > Water Heaters | Water Heaters |
| Home & Kitchen > Air Purifiers | Air Purifiers |
| Home & Kitchen > Small Appliances | Mixer Grinders |
| Tools & Home Improvement > Lighting | Lighting Products |

### 15.5 Limitations & Future Extensions

Amazon review demographics/phrasing differ from the Indian market; category mapping is a coarse simulation, not a real Havells catalog; the Ingestion Agent's adapter pattern (Section 4, Section 7.1) is precisely what allows swapping this dataset for live Havells/Flipkart/Croma/Reliance Digital/warranty/call-center/email sources without any change below the Cleaning Agent.

---

## 16. Pipelines

| Pipeline | Trigger | Key Stages |
|---|---|---|
| Review Ingestion | Scheduled batch / on-demand | Source read → schema map → dedupe key → PostgreSQL write |
| Embedding | Post-cleaning | Chunk → bge-m3 embed → Qdrant upsert |
| Analytics (DuckDB refresh) | Scheduled (hourly) | PostgreSQL fact extraction → Parquet write → DuckDB view refresh |
| Knowledge Graph | Post-evidence-extraction | Entity/relationship diffing → Neo4j MERGE |
| Agent (A2A workflow) | PM query / scheduled report | Plan → dispatch → merge → verify (Section 5–6) |
| Evaluation | Nightly / pre-release | Run eval harness (Section 21) against golden set |
| Deployment | Git tag / manual | Build → test → compose up (Section 22) |
| CI/CD | On PR merge | Lint → type-check → unit test → integration test → build images → push registry |

```mermaid
flowchart TB
    subgraph CICD["CI/CD Pipeline"]
        c1[PR merged] --> c2[Lint + mypy]
        c2 --> c3[Unit tests]
        c3 --> c4[Integration tests\nagainst docker-compose test stack]
        c4 --> c5[Build agent images]
        c5 --> c6[Push to registry]
        c6 --> c7[Deploy to staging]
        c7 --> c8[Run evaluation harness]
        c8 --> c9{Metrics within threshold?}
        c9 -->|yes| c10[Promote to production]
        c9 -->|no| c11[Block release]
    end
```

---

## 17. API Documentation

### 17.1 Gateway Endpoints (representative)

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/api/v1/copilot/query` | Submit a PM natural-language question | Bearer JWT |
| GET | `/api/v1/products/{sku}/summary` | Verified summary for a product | Bearer JWT |
| GET | `/api/v1/trends?product_sku=&aspect_id=&window=` | Trend series | Bearer JWT |
| GET | `/api/v1/knowledge-graph/{product_sku}` | Graph slice for visualization | Bearer JWT |
| GET | `/api/v1/reports/{report_id}` | Fetch generated report | Bearer JWT |
| GET | `/api/v1/agents` | List Agent Cards + health | Bearer JWT (admin) |
| GET | `/api/v1/workflows/{workflow_id}/trace` | Full A2A trace for a workflow | Bearer JWT (admin) |
| POST | `/api/v1/ingestion/jobs` | Trigger an ingestion job | Bearer JWT (admin) |

### 17.2 Example — `POST /api/v1/copilot/query`

**Request**
```json
{ "question": "Why are ceiling fan noise complaints rising?", "product_sku": "HAV-CF-2201" }
```

**Response `200`**
```json
{
  "answer": "Motor-noise complaints for HAV-CF-2201 have grown 18% month-over-month over the last 90 days.",
  "citations": [
    {"review_id": "r_10234", "quote": "...", "evidence_score": 0.83},
    {"review_id": "r_10240", "quote": "...", "evidence_score": 0.79}
  ],
  "confidence": 0.81,
  "workflow_id": "wf_8f2a1c"
}
```

**Response `200` (insufficient evidence)**
```json
{ "answer": "Insufficient evidence available.", "citations": [], "confidence": 0.0, "workflow_id": "wf_8f2a1d" }
```

**Errors:** `401` unauthenticated, `422` invalid product SKU, `503` orchestrator/agent fleet degraded (with `retry_after`).

---

## 18. Frontend

### 18.1 Architecture

Next.js App Router, server components for data-heavy pages (Dashboard, Trend Analytics), client components for interactive views (PM Copilot chat, Knowledge Graph explorer). State managed via React Server Components + a thin Zustand store for client-only UI state (filters, chat history); charts via Recharts; motion via Framer Motion for panel transitions and the agent-execution graph's live status animation.

### 18.2 Pages

Dashboard · Products · Complaint Explorer · Trend Analytics · Knowledge Graph · Review Explorer · PM Copilot · Recommendations · Alerts · Agent Monitoring · Agent Cards · Workflow Trace.

### 18.3 Design System

shadcn/ui component primitives themed to a Havells-adjacent enterprise palette; full dark-mode via CSS variables/Tailwind `dark:` variants; accessibility — semantic HTML, ARIA labels on all chart components (paired with a data-table fallback), keyboard navigation across the Agent Monitoring grid.

---

## 19. Security

- **AuthN/AuthZ:** JWT-based auth at the Gateway; role-based access (PM vs. Admin) gating admin-only endpoints (Agent Monitoring, ingestion triggers).
- **Secrets:** all credentials (DB, Ollama endpoint if remote, LangSmith key) via `.env`, never committed; loaded through a typed Pydantic Settings object.
- **Rate limiting:** per-user token-bucket limiting on `/copilot/query` at the Gateway.
- **Input validation:** Pydantic models on every request; SKU/time-window validated against the Product Ontology before dispatch.
- **Prompt injection prevention:** review text is always passed to agent LLM calls as clearly delimited, non-instructional data blocks; system prompts explicitly instruct agents to treat review content as data, never as instructions; the Verification Agent additionally rejects any draft claim that references content outside the retrieved evidence set (a common injection payoff).
- **A2A security:** mutual auth between Orchestrator and agents via short-lived service tokens; message envelopes validated against a strict schema before processing.
- **MCP security:** each MCP server is scoped to the minimum operations its declared callers need (e.g., the Neo4j MCP exposes `read_cypher`/`merge_entity`, not arbitrary Cypher execution from agents).

---

## 20. Observability

- **Logging:** structured JSON logs per agent, correlated by `trace_id`/`workflow_id`.
- **Tracing:** OpenTelemetry spans wrap every A2A call and every MCP tool call; a single trace shows the full PM Copilot journey from Gateway to Verification.
- **Metrics:** per-agent request rate, latency histogram, error rate, retry count exposed on each agent's `/metrics` endpoint (Prometheus format).
- **LangSmith:** captures every LLM prompt/completion per agent for prompt-quality review and regression comparison across prompt template versions.
- **Dashboards:** Agent Monitoring page renders live health, latency, and A2A call volume per agent, plus the Workflow Trace page for a Gantt-style view of one workflow's task DAG.

---

## 21. Evaluation Framework

| Metric | Applies To | Method |
|---|---|---|
| Aspect Precision / Recall / F1 | Aspect Discovery | Compare discovered clusters to a human-labeled aspect sample |
| Sentiment Accuracy | Sentiment Analysis | Labeled holdout set |
| Evidence Recall | Evidence Extraction | Fraction of gold evidence reviews retrieved |
| Citation Precision | Evidence Extraction, Verification | Fraction of cited reviews that genuinely support the claim |
| Retrieval Recall@K, MRR | Qdrant retrieval | Standard IR metrics against a labeled query set |
| Faithfulness | Verification | Claim-to-evidence entailment check (human + automated) |
| Hallucination Rate | Verification | Fraction of claims lacking supporting evidence that were **not** caught — target 0% |
| Grounding Accuracy | End-to-end | Fraction of responses meeting the full citation requirement |
| Agent / Workflow Latency | All agents, Orchestrator | P50/P95/P99 from OpenTelemetry spans |
| A2A Performance | A2A layer | Message round-trip time, retry rate |
| Throughput / Scalability | Load test | Requests/sec sustained at target latency under horizontal scale-out |

Evaluation runs nightly against a fixed golden dataset (a curated, human-annotated subset of the ingested Amazon Reviews 2023 sample) and gates production promotion in CI/CD (Section 16).

---

## 22. Deployment

### 22.1 Docker Compose

A single `docker-compose.yml` defines all services (frontend, gateway, orchestrator, 12 agents, 10 MCP servers, PostgreSQL, Neo4j, Qdrant, DuckDB volume, Redis, Ollama, OTel collector) on isolated `frontend`, `backend`, `data`, and `observability` networks (Section 3.5). `docker-compose.prod.yml` overrides with production resource limits, restart policies, and disables hot-reload.

### 22.2 Startup Order

Data services (PostgreSQL, Neo4j, Qdrant, Redis, Ollama) → MCP servers (depend on data services being healthy, via Compose `depends_on: condition: service_healthy`) → Agents (depend on their required MCP servers) → Orchestrator (depends on Agent Card registry being reachable, i.e., PostgreSQL healthy) → Gateway → Frontend.

### 22.3 Kubernetes Readiness

Each agent's Dockerfile and `/health`/`/metrics` endpoints are directly reusable as Kubernetes liveness/readiness probes and Prometheus scrape targets; the A2A layer's HTTP-based routing (rather than in-process calls) means agents map 1:1 to Deployments behind a ClusterIP Service, with the Orchestrator's Agent Card registry serving the same discovery role that Kubernetes Service DNS would reinforce.

### 22.4 Environment Variables (representative)

`POSTGRES_DSN`, `NEO4J_URI`, `QDRANT_URL`, `DUCKDB_PATH`, `REDIS_URL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL=qwen2.5`, `EMBEDDING_MODEL=BAAI/bge-m3`, `A2A_SERVICE_TOKEN`, `LANGSMITH_API_KEY`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `MIN_EVIDENCE_COUNT=3`.

---

## 23. Project Structure

See the repository tree in the cover section. Each `backend/agents/<agent>/` folder is self-contained: `main.py` (FastAPI + A2A endpoint), `agent_card.json`, `prompts/`, `domain/` (persona logic, pure functions), `schemas.py` (Pydantic I/O), `Dockerfile`, `tests/`. `backend/mcp_servers/<server>/` similarly self-contained per tool. `backend/common/` holds the shared A2A envelope library, DI container, and logging/config so every agent depends only on this shared kernel and its own MCP allow-list — never on another agent's code.

---

## 24. Design Decisions (ADRs)

| Decision | Rationale |
|---|---|
| **A2A over direct function calls** | Independent deployability, process isolation, uniform tracing envelope (Section 5.1) |
| **MCP over direct DB access** | Central access-scope enforcement, swappable backends, single audit point (Section 9.1) |
| **Qwen2.5 via local Ollama** | Data stays on-premise (customer review text never leaves the network), no per-token API cost at high review volume, adequate quality for classification/summarization tasks with structured prompts |
| **Neo4j for relationships, Qdrant for similarity, DuckDB for aggregation** | Each store is used for the access pattern it's built for rather than forcing one database to do all three, which is what enables Root Cause's graph traversal, Evidence's semantic search, and Trend's OLAP scans to each be fast |
| **LangGraph for orchestration** | Explicit graph/state-machine model matches the Orchestrator's DAG-planning responsibility better than a linear chain abstraction |
| **Redis for short-term memory/cache** | Sub-millisecond read/write for in-flight workflow state and repeated-query caching |
| **FastAPI** | Native async, Pydantic-first validation, straightforward per-agent microservice packaging |
| **Next.js** | Server components suit data-heavy dashboard pages; large ecosystem for enterprise UI needs (shadcn/ui, Recharts) |
| **Dynamic aspect discovery over fixed taxonomy** | Emerging defects (e.g., a new firmware issue) must surface without a code/label release cycle |
| **Compulsory Verification Agent hop** | The single structural guarantee against hallucination — no code path bypasses it |

---

## 25. Future Improvements

Streaming ingestion via Kafka (replacing scheduled batch pulls) for near-real-time complaint detection; realtime dashboard updates via WebSocket/Server-Sent Events; online/incremental learning for the sentiment classifier as new labeled corrections arrive from PM feedback; multi-language support beyond the current English-centric pipeline (bge-m3 is already multilingual, extending Cleaning/Sentiment prompts is the remaining work); voice review ingestion (call-center transcript adapter, Section 15.5); image review ingestion (defect photos attached to reviews, requiring a vision-capable evidence path); warranty claim system integration; ERP integration for linking complaints to manufacturing batch/lot numbers; CRM integration for closing the loop back to individual customers.

---

## 26. Risks & Mitigations

| Risk | Category | Mitigation |
|---|---|---|
| LLM hallucinated root cause presented as fact | Model | Compulsory Verification Agent, evidence-count threshold, hypothesis labeling (Section 7.8, 14) |
| Amazon dataset demographics unrepresentative of Havells' actual customers | Data | Explicit limitation documented (15.5); architecture ready for live-source swap without code change |
| Aspect Discovery cluster drift produces duplicate/near-duplicate aspects over time | Model | Aspect Ontology merge step, cluster-stability evaluation metric (7.4, 21) |
| Single Ollama instance becomes an inference bottleneck under concurrent agent load | Scalability | Request queuing/backpressure at the Embedding/LLM MCP layer; horizontal Ollama replicas behind a load balancer as a scale-out path |
| A2A message loss/duplication under network partition | Technical | Idempotency keys, at-least-once delivery with dedupe on `workflow_id+task+payload_hash` (5.4) |
| Prompt injection via adversarial review text | Security | Data/instruction delimiting, Verification Agent's out-of-evidence-set rejection (19) |
| PII inadvertently present in review text | Security/Data | Cleaning Agent PII-scrub step (extendable rule), access-scoped MCP servers |
| Knowledge Graph growth degrading traversal latency | Scalability | Indexed relationship types, periodic archival of low-signal old edges |

---

## 27. Appendix

### 27.1 Glossary

- **A2A** — Agent2Agent protocol; structured inter-agent messaging.
- **MCP** — Model Context Protocol; standardized tool-access layer between agents and external systems.
- **Agent Card** — self-describing capability manifest for dynamic discovery.
- **Grounding** — the requirement that every claim traces to cited source evidence.
- **Aspect** — a dynamically discovered facet of a product customers discuss (e.g., motor noise, remote pairing).
- **Workflow ID / Trace ID** — identifiers correlating all messages/spans belonging to one user request.

### 27.2 References

- Amazon Reviews 2023 dataset — McAuley Lab, Hugging Face: `https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023`
- Dataset reference site: `https://amazon-reviews-2023.github.io/`
- BAAI/bge-m3 embedding model
- BERTopic (topic modeling concepts referenced for Aspect Discovery)

### 27.3 Acronyms

SDD (Software Design Document), ADR (Architecture Decision Record), OLTP/OLAP, DI (Dependency Injection), P50/P95/P99 (latency percentiles), MRR (Mean Reciprocal Rank), STL (Seasonal-Trend decomposition using LOESS), TTL (Time To Live).

### 27.4 Mermaid Source Index

All diagrams in this document (Sections 3, 4, 5, 6, 9, 10, 12, 13, 14, 16) are authored as fenced ` ```mermaid ` blocks directly in the corresponding sections above and render natively wherever GitHub-flavored or Mermaid-enabled Markdown is viewed.

---

*End of Document — HAVA v1.0.0 Design Review Baseline*
