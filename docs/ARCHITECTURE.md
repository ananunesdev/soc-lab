# Architecture

**Document status:** Draft for approval · **Describes:** the target architecture for v0.1, with extension points for later versions · **Last updated:** 2026-12-04

> **This is a design document.** No component described here is implemented yet. Where this document shows data formats (field tables, YAML snippets), they are **illustrative specifications** of intended structure, not working configuration or code. Status labels follow the same convention as the [README](../README.md#status-legend): ✅ Implemented · 🚧 In progress · 📋 Planned · 💡 Under evaluation.

---

## 1. Design Principles

1. **Small core, clear contracts.** The first version implements one complete path through the pipeline. Everything else is a documented extension point, not speculative code.
2. **Normalize once, detect once.** All sources are converted into a single canonical event schema. Detection logic never depends on a source's native format, so new sources do not change the engine.
3. **Distinct concepts, distinct objects.** Events, detections, alerts, and incidents are different data types with different meanings and lifecycles.
4. **Rules are artifacts.** Detection rules are versioned, validated, tested, and mapped to MITRE ATT&CK.
5. **Determinism and reproducibility.** Same input and rules, same output. Time-based logic uses event time, not wall-clock time.
6. **Traceability.** Every alert can be followed back through detections and events to the original log line.
7. **Honest data.** Every record declares whether its data is real, lab-generated, or synthetic. Simulated results are labeled as simulated.
8. **Modular monolith.** One Python package with strict module boundaries. No services, queues, or containers in v0.1.

---

## 2. Conceptual Model

SOC Lab distinguishes four concepts. They form a chain in which each level adds meaning and reduces volume.

```
   Event            Detection            Alert              Incident
 (observation) ─▶ (rule matched) ─▶ (actionable notice) ─▶ (analyst judgment)
   many             fewer               fewer                 few
   v0.1             v0.1                v0.1                  v0.2
```

| Concept | What it represents | Created by | Key attributes | Lifecycle | Status |
|---|---|---|---|---|---|
| **Event** | A normalized observation from a log source. It asserts that something was logged, not that it matters. | Parser | Canonical fields, original raw line, data origin | Immutable | 📋 v0.1 |
| **Detection** | The fact that a rule matched. It is the unit of evidence for the detection logic. | Detection engine | Rule ID and version, evidence event IDs, grouping key, severity, ATT&CK references, data origin | Immutable | 📋 v0.1 |
| **Alert** | A deduplicated, actionable notification derived from one or more detections. | Alert manager | Rule, title, severity, first and last seen, detection count, dedup key, status, data origin | new → acknowledged → closed | 📋 v0.1 |
| **Incident** | A security matter that an analyst has judged to need investigation, grouping related alerts. | Analyst (manual in v0.2) | Title, status, linked alerts, timeline, notes, conclusion, data origin | open → investigating → closed | 📋 v0.2 |

### 2.1 Why separate detections from alerts

A single rule can match many times in a short period (for example, repeated failed logins from one address). Each match is a **detection**: precise, immutable evidence. The analyst should see one **alert** that aggregates them under a deduplication policy, with a state the analyst can change. Keeping both lets the project study detection quality (what matched) independently from alert handling (what a human sees), and keeps the engine free of workflow concerns.

### 2.2 Why incidents are separate and manual first

An incident is a judgment about meaning, often spanning several alerts, hosts, or tools. Automating that judgment before the lower levels are solid would add complexity without educational value. In v0.2 incidents are created by the analyst. Automatic correlation is 💡 under evaluation.

### 2.3 Disposition of third-party alerts

Suricata and Wazuh produce their own alerts. SOC Lab will not relabel them as its own detections. The intended handling (to be validated in v0.3 and v0.4) is:

- The upstream alert is ingested as an **event** that carries upstream detection metadata (signature or rule ID, severity, source tool).
- A rule may then promote such an event into a **detection** whose source is marked as `external`.

This keeps provenance honest and lets the same alert pipeline handle native and third-party detections.

---

## 3. System Overview

```
┌──────────────┐   ┌────────────┐   ┌────────────┐   ┌──────────────┐   ┌─────────────┐
│ Log sources  │   │ Collectors │   │  Parsers   │   │  Detection   │   │   Alert     │
│              │──▶│            │──▶│            │──▶│   engine     │──▶│  manager    │
│ files (v0.1) │   │ raw records│   │ canonical  │   │ rules →      │   │ detections →│
│ eve.json     │   │ + origin   │   │ events     │   │ detections   │   │ alerts      │
│ Wazuh (later)│   └────────────┘   └─────┬──────┘   └──────┬───────┘   └──────┬──────┘
└──────────────┘                          │                 │                  │
                                          ▼                 ▼                  ▼
                                   ┌──────────────────────────────────────────────────┐
                                   │              Storage (SQLite, v0.1)              │
                                   │      events · detections · alerts · (incidents)  │
                                   └──────────────────────────┬───────────────────────┘
                                                              │
                          ┌───────────────────────────────────┼─────────────────────┐
                          ▼                                   ▼                     ▼
                   ┌─────────────┐                    ┌──────────────┐     ┌────────────────┐
                   │     CLI     │                    │  Incidents & │     │  Response      │
                   │ run·inspect │                    │  scenarios   │     │  (SOAR, v0.6)  │
                   │ export      │                    │  (v0.2)      │     │  dry-run only  │
                   └─────────────┘                    └──────────────┘     └────────────────┘

   Rules (YAML, ATT&CK-mapped) ───▶ Detection engine        Sigma (v0.5) ───▶ converted into Rules
```

### 3.1 Data flow (v0.1)

1. **Collect.** The CLI points a collector at a file, requires both a declared data origin and an explicit `source_id` (reused across re-ingestions), and passes explicit parsing context when needed (for example `--default-year` and `--source-tz`). The collector yields raw records with source metadata (`source_id`, display path, and offset/line position) without relying on execution directories, absolute paths, or temporary identifiers.
2. **Parse.** The parser selected for the source converts each raw record into a canonical event, normalizes timestamps to UTC ISO 8601, keeps the original line, and assigns a deterministic ID. Unparseable records or records missing required explicit timestamp context are rejected/counted and reported clearly.
3. **Validate and store.** Events are validated against the schema and written to SQLite. Existing IDs are skipped, making ingestion idempotent.
4. **Detect.** The engine loads and validates rules, then evaluates them over stored events ordered deterministically by event time (with `log.offset` and `event.id` as tie-breakers). Each rule trigger becomes a detection.
5. **Alert.** The alert manager groups detections by the deduplication policy and creates or updates alerts.
6. **Inspect.** The CLI lists, shows, and exports events, detections, and alerts, always displaying data origin.

Collection and parsing are separate stages so that a new source needs only a new collector, a new parser, or both.

---

## 4. Modules

Each module has one responsibility and communicates with others only through the contracts in Section 5. Module paths refer to the planned package `src/soclab/`.

| Module | Responsibility | Depends on | Target | Status |
|---|---|---|---|---|
| `schema` | Definitions and validation of events, detections, alerts, and (later) incidents; schema version | — | v0.1 | 📋 |
| `collectors` | Read sources and yield raw records with provenance | `schema` | v0.1 (file) | 📋 |
| `parsers` | Convert raw records to canonical events | `schema` | v0.1 (auth log, JSON Lines) | 📋 |
| `detection` | Load, validate, and evaluate rules; emit detections | `schema` | v0.1 | 📋 |
| `alerting` | Deduplicate detections into alerts; manage lifecycle | `schema` | v0.1 | 📋 |
| `storage` | Persist and query all object types | `schema` | v0.1 (SQLite) | 📋 |
| `cli` | User-facing commands | all of the above through their contracts | v0.1 | 📋 |
| `incidents` | Incident records and timelines | `schema`, `storage` | v0.2 | 📋 |
| `scenarios` | Load and validate investigation scenarios | `schema`, `storage` | v0.2 | 📋 |
| `integrations` | Source adapters for Suricata, Wazuh, and the Sigma converter | `collectors`, `parsers`, `detection` contracts | v0.3 – v0.5 | 📋 |
| `response` | Playbooks and execution modes | `alerting`, `incidents` | v0.6 | 📋 |

**Dependency rule:** `schema` depends on nothing; every other module may depend on `schema` and on the contracts of other modules, never on their internals. `integrations` and `response` are leaf modules; the core never imports them.

---

## 5. Module Contracts

Contracts are described in prose and tables. The language-level form (for example, Python protocols or abstract base classes) will be decided during implementation and recorded here.

| Contract | Input | Output | Guarantees |
|---|---|---|---|
| **Collector** | A source locator, declared data origin, and explicit stable `source_id` | A sequence of raw records, each with stable source metadata (`source_id`, path, offset/line) | Read-only access; never modifies the source; independent of working directory and OS path format |
| **Parser** | A raw record and explicit timestamp context (`default_year`, `source_tz`) where required | One canonical event, or a structured parse/validation error | No code evaluation; no network; no hidden local timezone fallback; deterministic output and ID |
| **Rule evaluator** | A validated rule and an ordered stream of events | A sequence of detections | Uses event timestamps only; deterministic; each detection lists its evidence event IDs |
| **Alert policy** | A stream of detections | Created or updated alerts | Documented dedup key and window; every alert references its detections |
| **Storage** | Objects of the canonical types | Stored and queryable objects | Idempotent writes by ID; stable ordering; no transformation of content |

---

## 6. Canonical Schema (v0.1 draft)

The canonical schema is original to this project. Its field names and nesting are **inspired by a simplified subset of the Elastic Common Schema (ECS)** so that the names are familiar and future mappings to ECS-based tools are easier. It is not ECS-compliant and makes no claim to be. It is versioned independently of the project.

### 6.1 Event fields

The table separates two orthogonal properties: **Req.** (`yes` = mandatory on every valid v0.1 event; `no` = optional) and **Tier** (`core` = active in v0.1; `reserved` = named now to avoid future conflicts and not required by v0.1 parsers).

| Field | Type | Req. | Description | Tier |
|---|---|---|---|---|
| `@timestamp` | datetime (UTC ISO 8601) | yes | When the event occurred, normalized to UTC ISO 8601 | core |
| `event.id` | string | yes | Deterministic identifier derived from explicit `source_id`, position, and raw content hash | core |
| `event.kind` | keyword | yes | Must be `event` in v0.1 (`external_alert` reserved for v0.3+ third-party alerts) | core |
| `event.category` | keyword list | yes | Non-empty list from: `authentication`, `network`, `process`, `file`, `host` | core |
| `event.type` | keyword list | no | Subset of: `info`, `start`, `end`, `allowed`, `denied`, `connection`, `change` | core |
| `event.action` | keyword | no | What happened, for example `ssh_login` | core |
| `event.outcome` | keyword | no | `success`, `failure`, `unknown` | core |
| `event.dataset` | keyword | yes | Source family, for example `linux.auth` | core |
| `event.original` | string | yes | The raw record exactly as read | core |
| `event.ingested` | datetime (UTC ISO 8601) | no | Storage timestamp; excluded from deterministic IDs and golden-file assertions (tests control the clock when verifying it) | core |
| `message` | string | no | Human-readable summary | core |
| `host.name` | keyword | no | Host that produced the log | core |
| `source.ip`, `source.port` | ip, integer | no | Origin of the activity | core |
| `destination.ip`, `destination.port` | ip, integer | no | Target of the activity | core |
| `user.name` | keyword | no | User involved | core |
| `network.transport`, `network.protocol` | keyword | no | For example `tcp`, `ssh` | reserved |
| `process.name`, `process.pid`, `process.command_line` | keyword, integer, string | no | Process context | reserved |
| `file.path` | keyword | no | File context | reserved |
| `log.file.path`, `log.offset` | keyword, integer | no | File provenance (expected for file collectors; working directories, OS-specific absolute paths, and temporary IDs never enter `event.id`) | core |
| `tags` | keyword list | no | Free-form labels | core |
| `soclab.schema_version` | keyword | yes | Version of this schema | core |
| `soclab.data_origin` | keyword | yes | `real`, `lab`, or `synthetic` | core |
| `soclab.collector`, `soclab.parser` | keyword | yes | Components that produced the event | core |
| `soclab.upstream` | object | no | Upstream tool, rule, and severity for third-party alerts | reserved (v0.3+) |

### 6.2 Schema rules

- **Evolution.** The schema carries a version. Adding optional fields is a minor change; renaming or removing fields is a breaking change and requires a migration note.
- **Time.** All timestamps are normalized to **UTC in ISO 8601** format. For sources lacking a year or time zone (such as BSD-style Linux `auth.log`), `--default-year` and `--source-tz` must be supplied as explicit inputs. Parsers must never silently fall back to the host local time zone or invent missing temporal data; missing required parameters must fail with a clear error.
- **Deterministic IDs.** `event.id` is derived from an explicit, stable `source_id`, event position (`log.offset` or line number), and hash of `event.original` — never from working directories, OS-specific absolute paths, temporary identifiers, or `event.ingested`. Because automatic derivation from relative paths or whole-file hashes is ambiguous across working-directory changes, file moves, and appended logs, **v0.1 requires `source_id` to be supplied explicitly** at ingestion (for example `--source-id`) and reused by the caller on re-ingestion. This guarantees idempotent re-ingestion even if the file is moved, renamed, or appended to, while keeping identical lines at different positions distinct.
- **Origin is mandatory.** An event without `soclab.data_origin` (`real`, `lab`, or `synthetic`) is invalid.
- **Preserve the original.** `event.original` is always retained so analysts can verify normalization.

---

## 7. Detection Rules

### 7.1 Rule format (illustrative specification)

The following snippet shows the intended structure of a rule. It is an **illustrative specification, not an implemented format**; field names may change before v0.1.

```yaml
id: SLR-0001
name: Repeated SSH authentication failures from one source
version: 1
status: experimental            # draft | experimental | stable
severity: medium                # low | medium | high | critical
description: >
  Multiple failed SSH logins from the same source address within a short window.
type: threshold                 # match | threshold
selection:
  event.dataset: linux.auth
  event.action: ssh_login
  event.outcome: failure
threshold:
  count: 5
  window: 5m
  group_by: [source.ip]
attack:
  version: "<ATT&CK release pinned at implementation time>"
  tactics: [TA0006]
  techniques: [T1110]
```

### 7.2 Rule semantics (planned)

- **`match`:** every event that satisfies the selection produces one detection.
- **`threshold`:** events satisfying the selection are sorted deterministically by `@timestamp` (tie-breaking on `log.offset` and `event.id`) and grouped by the `group_by` fields (events missing any `group_by` field do not match). Evaluation uses **non-overlapping event-time windows anchored on the first event of each group**, using half-open intervals `[t0, t0 + window)` (start-inclusive, end-exclusive) so every event belongs to **exactly one** window and boundary events (`@timestamp == t0 + window`) are never double-counted. An event with `@timestamp >= t0 + window` closes the current window and anchors the next window at its own timestamp. **Detections are emitted only when a window closes — including during batch processing** (never mid-window when `threshold.count` is reached): when a window closes (either because an event arrives with `@timestamp >= t0 + window` or because the batch ends for that group), **at most one detection** is emitted if the count in that window is `>= threshold.count` (recording all events in that window as `detection.event_ids` and using the triggering `threshold.count`-th event's `@timestamp`). Windows that close with fewer than `threshold.count` events emit no detection and their events do not carry over into later windows. Windows accept positive durations (`s`, `m`, `h`, `d`).
- **Validation:** unknown fields, missing required keys, malformed ATT&CK IDs, or invalid values cause the rule file to be rejected with a clear error. No partial loading.
- **Safety:** rule files are untrusted input and are loaded with a safe YAML loader. Rules contain no executable code. Pattern matching must avoid constructs prone to catastrophic backtracking.

More expressive rule types (sequences, correlation across sources, statistical baselines) are 💡 under evaluation and are intentionally excluded from v0.1.

### 7.3 MITRE ATT&CK integration

- Each rule may declare one or more tactics and techniques (and sub-techniques) by **ID**, plus the ATT&CK release the mapping refers to.
- v0.1 validates the **format** of the IDs and propagates them from rule to detection to alert.
- v0.1 does **not** bundle the ATT&CK knowledge base and does not verify that an ID exists in a given release. Full verification and technique names require ATT&CK data and are deferred.
- v0.2 adds a **coverage report** listing which tactics and techniques the rule set addresses, with the explicit caveat that coverage means "a rule exists", not "the behavior is reliably detected".
- ATT&CK Navigator layer export is 💡 under evaluation.
- The ATT&CK mapping is metadata for study and reporting. It does not influence rule evaluation.

---

## 8. Detections and Alerts

### 8.1 Detection record (planned)

| Attribute | Description |
|---|---|
| `detection.id` | Deterministic identifier derived from `rule.id`, `rule.version`, canonically serialized `detection.group_key` (keys sorted lexicographically with canonical separators, or explicit empty/null representation when ungrouped), and sorted `detection.event_ids` |
| `rule.id`, `rule.version` | The rule that matched, and its version at evaluation time |
| `detection.source` | `native` in v0.1; `external` reserved for promoted third-party alerts |
| `detection.timestamp` | Event time of the triggering event |
| `detection.group_key` | Values of the `group_by` fields, when applicable |
| `detection.event_ids` | Evidence: IDs of the events that satisfied the rule |
| `severity` | Copied from the rule |
| `attack` | Copied from the rule |
| `soclab.data_origin` | Derived from evidence events; `mixed` if they differ |

### 8.2 Alert record (planned)

| Attribute | Description |
|---|---|
| `alert.id` | Deterministic identifier derived from `alert.dedup_key` and the opening detection ID (stable across subsequent merges) |
| `alert.dedup_key` | Rule ID plus the detection group key |
| `alert.detection_ids` | Detections aggregated into the alert |
| `alert.first_seen`, `alert.last_seen` | Earliest and latest detection time |
| `alert.count` | Number of aggregated detections |
| `alert.status` | `new`, `acknowledged`, `closed` |
| `alert.disposition` | Optional analyst assessment on closing (for example, true positive, false positive, benign) |
| `severity`, `attack` | Inherited from the rule |
| `soclab.data_origin` | Derived from detections |

### 8.3 Deduplication policy (draft)

Detections with the same dedup key whose event times fall within a configurable window (default to be defined) are merged into one alert. A detection arriving after the window closes opens a new alert. The default window and the behavior for already-closed alerts are open decisions (see Section 14).

---

## 9. Incidents (planned, v0.2)

An incident is created by an analyst from one or more alerts. Planned attributes: identifier, title, status (`open`, `investigating`, `closed`), linked alerts, analyst-assigned severity, timeline entries, notes, conclusion, and data origin. Incidents reference alerts; they do not duplicate them. The model deliberately omits case-management features (assignment, SLAs, escalation) because they add complexity without serving the educational purpose.

---

## 10. Investigation Scenarios (planned, v0.2)

A **scenario** is a complete, self-contained investigation exercise that connects the pipeline to analyst practice. Scenarios are distinct from test fixtures: fixtures verify that the software is correct; scenarios teach how to investigate.

### 10.1 Structure (illustrative)

```
scenarios/<scenario-id>/
├── scenario.yaml        # metadata: title, difficulty, data origin, ATT&CK references,
│                        # linked rules and datasets, expected alerts
├── investigation.md     # the five sections below
├── data/                # labeled synthetic or lab-generated logs, with provenance notes
└── expected/            # expected events, detections, and alerts for verification
```

### 10.2 Required sections of `investigation.md`

| Section | Content |
|---|---|
| **Context** | The environment, the assets, the trigger for the investigation, and any assumptions |
| **Evidence** | The artifacts available (events, alerts, files), each referenced by ID and labeled with its data origin |
| **Hypotheses** | Candidate explanations to test, stated so that they can be confirmed or refuted |
| **Procedures** | The analysis steps performed or recommended, including queries and checks against the evidence |
| **Conclusion** | Findings, which hypotheses were supported or rejected, confidence, and recommended actions |

### 10.3 Rules for scenarios

- A scenario must declare its data origin and state clearly that synthetic data is synthetic.
- A scenario must be reproducible: following its procedures on its data must yield its stated conclusion.
- A scenario must not contain functional malware, exploit code, or real personal data.
- Scenario metadata is validated by a loader; the narrative is Markdown.

---

## 11. Storage

SQLite via the standard library holds all persistent objects. Conceptually: one table per object type (`events`, `detections`, `alerts`, later `incidents`), plus link tables for evidence and aggregation relationships.

Design commitments:

- Writes are idempotent by deterministic ID.
- The storage module is the only component that touches the database; others use its contract.
- The database stores objects without transforming them, preserving the original raw record.
- A migration approach for schema changes will be decided at implementation time.

Alternative backends (for example OpenSearch) are 💡 under evaluation and would be implemented behind the same contract.

---

## 12. Extension Points

All integrations are **sources or consumers** attached at module boundaries. The core never depends on them, and the project remains fully functional without any of them.

| Integration | Direction | Attachment point | Intended approach | Target | Status |
|---|---|---|---|---|---|
| **Suricata** | Source | Collector and parser | Read `eve.json` (JSON Lines). Map relevant record types (for example alert, DNS, HTTP, flow) to canonical events. Suricata alerts are ingested as events with upstream metadata. | v0.3 | 📋 |
| **Wazuh** | Source | Collector and parser | Ingest Wazuh alert output (file-based first, API access only if justified). Map to canonical events with upstream metadata. | v0.4 | 📋 |
| **Sigma** | Rule source | Rule loader / converter | Convert Sigma rules into the internal rule format using an explicit field mapping to the canonical schema. Sigma ATT&CK tags map to the `attack` block. Unsupported Sigma features are rejected with a clear message, not ignored. Whether to build the converter or use an existing library is decided in v0.5. | v0.5 | 📋 |
| **SOAR** | Consumer | `response` module | Playbooks triggered by alerts or incidents. Execution in v0.6 is strictly `dry_run` only; every output is labeled as simulated. Live actions are out of scope and require a separate scope decision. | v0.6 | 📋 |

Why this order: Suricata's `eve.json` is a documented JSON format that does not require running infrastructure to study; Wazuh needs more setup and a broader field mapping; Sigma depends on a stable canonical schema; SOAR depends on stable alerts and incidents.

At the start of v0.3 and v0.4, the canonical schema will be tested against real sample outputs of each tool (stored only if their license permits and clearly labeled). If the schema needs changes, they follow the evolution rules in Section 6.2.

---

## 13. Testing Strategy

Testing is part of the architecture because the first release must be functional and verifiable, not demonstrative.

| Level | Purpose | Example |
|---|---|---|
| **Unit** | Verify parsers, rule validation, matching, thresholding, deduplication in isolation | A line parses to specific field values; a malformed ATT&CK ID is rejected |
| **Golden-file** | Verify stage outputs against committed expectations | Fixture log → expected events → expected detections → expected alerts |
| **Integration** | Verify the full pipeline through the CLI | Ingest, detect, alert, export on a fixture |
| **Property / robustness** | Verify behavior with malformed or hostile input | Empty files, binary data, extremely long lines, unusual timestamps |
| **Idempotency / determinism** | Verify repeatability | Running twice yields identical results and no duplicates |

All fixtures are labeled `synthetic` or `lab`. Tests require no network and no external services, and must pass on both **Windows and Linux** (using `pathlib.Path`, explicit `encoding="utf-8"`, and deterministic SQLite connection closure). Test suites must verify correct handling of input files with both LF (`\n`) and CRLF (`\r\n`) line endings on both platforms without imposing unnecessary manual conversions, and must control the clock whenever deterministic assertions involve storage timestamps such as `event.ingested`. Integration phases (Suricata v0.3, Wazuh v0.4, Sigma v0.5) are tested 100% offline using labeled fixtures without requiring installed daemons.

---

## 14. Architecture Decision Records (summary)

| ID | Decision | Rationale | Trade-off |
|---|---|---|---|
| AD-01 | Modular monolith in one Python package | Simplest structure that still enforces boundaries | Cannot scale components independently (acceptable for scope) |
| AD-02 | Original canonical schema inspired by simplified ECS | Familiar names; no dependency on full ECS; room to evolve | Not interoperable out of the box; mappings must be written |
| AD-03 | Separate event, detection, alert, incident types | Clear semantics; allows studying each independently | More types to implement and document |
| AD-04 | Incidents created manually in v0.2 | Avoids premature correlation logic | Less automation |
| AD-05 | Own YAML rule format first; Sigma later | Avoids a premature field mapping; Sigma depends on a stable schema | Delayed access to the Sigma ecosystem |
| AD-06 | ATT&CK as metadata (IDs), not bundled knowledge base | Keeps v0.1 small and offline | No existence check or names until later |
| AD-07 | Event-time evaluation | Reproducible results independent of when the run happens | Requires careful timestamp handling |
| AD-08 | SQLite for persistence | Zero configuration; single file; adequate for the scope | Not suited to large volumes |
| AD-09 | Batch processing only in v0.1 | Far simpler to test and reason about | No live monitoring |
| AD-10 | Integrations as sources and consumers, never dependencies | Project stays usable without any external tool | Integrations must adapt to the core, not the reverse |
| AD-11 | Third-party alerts ingested as events with upstream metadata | Preserves provenance | Adds a promotion step for unified alerting |
| AD-12 | Mandatory `data_origin` on every record | Prevents synthetic or simulated data from being mistaken for real | Extra input required at ingestion |
| AD-13 | SOAR in v0.6 is dry-run only (live actions out of scope) | Safe, testable, honest; avoids unintended system modifications | No real response capability in approved roadmap |

### Open decisions

| Decision | Needed by |
|---|---|
| Final v0.1 field set for the canonical schema | Start of v0.1 implementation |
| ATT&CK release to pin for ID validation | Start of v0.1 implementation |
| Default deduplication window and behavior for already-closed alerts | Alert module implementation |
| Dataclasses versus a validation library for schema models | Start of v0.1 implementation |
| Contract expression in code (protocols or abstract base classes) | Start of v0.1 implementation |
| Migration approach for SQLite schema changes | Storage implementation |

---

## 15. Security Considerations

SOC Lab processes untrusted text (logs) and untrusted definitions (rules, scenarios). It is a security-themed project and is held to a high standard on this point.

- No evaluation of log or rule content as code; safe loaders only.
- Read-only access to log sources.
- Controls against regular-expression denial of service in parsers and rule matching.
- No secrets, credentials, or real personal data in the repository, fixtures, or scenarios.
- Bounded resource use when reading large or malformed input.
- Dry-run response actions must never contact or modify external systems.