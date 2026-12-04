# Project Scope

**Document status:** Draft for approval · **Applies to:** Phase 0 and v0.1 (with forward-looking notes) · **Last updated:** 2026-12-04

This document defines what SOC Lab is intended to do, what it is explicitly not intended to do, and the requirements that the first functional release must meet. It is a planning document: nothing described here as a feature exists in code unless it is marked **Implemented**.

---

## 1. Conventions

### 1.1 Status labels

| Label | Meaning |
|---|---|
| ✅ **Implemented** | Exists in the repository, is covered by automated tests, and is documented. |
| 🚧 **In progress** | Work has started; not yet usable or not yet tested. |
| 📋 **Planned** | Decided and documented; no code yet. |
| 💡 **Under evaluation** | An idea with no commitment. |

At the time of writing, **no functional capability is implemented**. All items below are 📋 Planned or 💡 Under evaluation.

### 1.2 Terminology

| Term | Definition |
|---|---|
| **Event** | A normalized record of an observation from a log source. No judgment attached. |
| **Detection** | A record that a detection rule matched one or more events. |
| **Alert** | An actionable notification derived from one or more detections, with a lifecycle and deduplication. |
| **Incident** | An analyst-assessed grouping of related alerts requiring investigation. |
| **Rule** | A versioned definition describing what to look for and how to classify it, including ATT&CK metadata. |
| **Scenario** | A structured investigation exercise: context, evidence, hypotheses, procedures, and conclusion. |
| **Fixture** | A small, labeled dataset with expected outputs, used by automated tests. |
| **Data origin** | A mandatory label stating whether data is `real`, `lab` (captured from a controlled lab), or `synthetic`. |

---

## 2. Purpose

SOC Lab is a modular, independent laboratory for studying and practicing SOC operations. It exists to make the internal mechanics of a detection pipeline visible, testable, and extensible, rather than to compete with mature platforms.

The project serves three purposes:

1. **Learning.** Provide a small and readable implementation of the path from raw log to investigated incident.
2. **Experimentation.** Offer a safe, offline environment for writing and testing detection rules and investigation workflows.
3. **Demonstration of engineering practice.** Show careful design, explicit trade-offs, automated testing, and honest documentation.

### 2.1 Target audience

- Students and early-career practitioners in defensive security.
- Practitioners who want a sandbox for detection engineering concepts.
- Reviewers evaluating the author's technical and documentation skills.

---

## 3. Goals and Non-Goals

### 3.1 Goals

- G1. A **functional, testable** v0.1 pipeline: ingestion → normalization → detection → alerting → persistence → CLI inspection.
- G2. A clear data model separating events, detections, alerts, and incidents.
- G3. Detection rules mapped to MITRE ATT&CK tactics and techniques from the first release.
- G4. A structured format for investigation scenarios.
- G5. Modular boundaries so that Suricata, Wazuh, Sigma, and SOAR integrations can be added without changing the core.
- G6. Explicit labeling of synthetic, lab-generated, and simulated data and results.

### 3.2 Non-Goals

See [Section 6, Out of Scope](#6-out-of-scope).

---

## 4. Planned Functionality

### 4.1 Version 0.1 — Core pipeline

| ID | Capability | Status |
|---|---|---|
| F-01 | Batch collection of log files from the local filesystem | 📋 Planned |
| F-02 | Canonical event schema (simplified, ECS-inspired), versioned | 📋 Planned |
| F-03 | Parser for Linux authentication logs (SSH-related records) | 📋 Planned |
| F-04 | Parser for JSON Lines logs | 📋 Planned |
| F-05 | Deterministic event identifiers and idempotent re-ingestion | 📋 Planned |
| F-06 | YAML rule format with validation | 📋 Planned |
| F-07 | Rule types: single-event `match` and `threshold` (count within a time window, grouped by fields) | 📋 Planned |
| F-08 | MITRE ATT&CK metadata on rules (tactic and technique IDs), propagated to detections and alerts | 📋 Planned |
| F-09 | Detection records linking rule, evidence events, and ATT&CK metadata | 📋 Planned |
| F-10 | Alert generation with deduplication and a minimal lifecycle (new, acknowledged, closed) | 📋 Planned |
| F-11 | SQLite persistence for events, detections, and alerts | 📋 Planned |
| F-12 | Command-line interface to run the pipeline and list, inspect, and export results | 📋 Planned |
| F-13 | Data-origin labeling carried through every stage and shown in all outputs | 📋 Planned |
| F-14 | Automated tests using labeled synthetic fixtures with expected outputs | 📋 Planned |
| F-15 | Continuous integration running tests and linting | 📋 Planned |

### 4.2 Version 0.2 — Incidents and scenarios

| ID | Capability | Status |
|---|---|---|
| F-20 | Incident records created manually from one or more alerts, with status, timeline, notes, and conclusion | 📋 Planned |
| F-21 | Investigation scenario format (context, evidence, hypotheses, procedures, conclusion) with a loader and validator | 📋 Planned |
| F-22 | Example scenarios built on labeled synthetic or lab-generated data | 📋 Planned |
| F-23 | ATT&CK coverage report derived from the rule set | 📋 Planned |
| F-24 | Additional parsers and rules, selected by the needs of the scenarios | 📋 Planned |

### 4.3 Later versions

| ID | Capability | Target | Status |
|---|---|---|---|
| F-30 | Suricata integration: ingest `eve.json` events and alerts | v0.3 | 📋 Planned |
| F-31 | Wazuh integration: ingest Wazuh alerts and events | v0.4 | 📋 Planned |
| F-32 | Sigma support: convert Sigma rules into the internal rule format using a field mapping to the canonical schema | v0.5 | 📋 Planned |
| F-33 | SOAR playbooks, executed strictly in **dry-run mode only** (live actions out of scope) | v0.6 | 📋 Planned |
| F-40 | Automatic correlation of alerts into incidents | — | 💡 Under evaluation |
| F-41 | Continuous ingestion (file tailing) | — | 💡 Under evaluation |
| F-42 | Web dashboard or HTTP API | — | 💡 Under evaluation |
| F-43 | Additional storage backends (for example OpenSearch) behind the storage interface | — | 💡 Under evaluation |
| F-44 | ATT&CK Navigator layer export | — | 💡 Under evaluation |

---

## 5. Scope Boundaries and Design Limits

- **Batch processing first.** v0.1 processes files that already exist. It does not tail files or handle streaming input.
- **Event-time semantics.** Time-based rules evaluate the timestamps carried in events, not the wall-clock time of the run, so results are reproducible.
- **Single-node, single-user.** One process, one local database, no network service.
- **Integrations are sources, not dependencies.** SOC Lab will consume data produced by Suricata or Wazuh; it will not require them to run, and it will not manage or configure them.
- **Third-party detections are treated as data.** When Suricata or Wazuh already produced an alert, SOC Lab ingests it as an event carrying upstream detection metadata, rather than pretending to have detected it itself. (Design intent; to be validated in v0.3.)
- **Human-in-the-loop incidents.** Incidents represent analyst judgment. Automatic incident creation is only under evaluation.

---

## 6. Out of Scope

The following are excluded from the project, not merely postponed:

- Production-grade monitoring, high availability, or scalability to enterprise log volumes.
- Replacing or competing with a SIEM, EDR, NDR, or any of the integrated tools.
- Offensive tooling: exploit code, malware, payload generation, or attack automation.
- Active, destructive, or live response actions against real systems (for example, blocking, isolating, modifying host or network state, or deleting). SOAR support in v0.6 is strictly limited to dry-run simulation; any future live action is outside the approved scope and requires a separate scope decision.
- Packet capture and deep packet inspection (delegated to Suricata).
- User management, authentication, multi-tenancy, or role-based access control.
- Distribution of third-party rule sets or datasets without a verified, compatible license.
- Claims of detection accuracy, coverage, or performance without a reproducible methodology.

---

## 7. Requirements

### 7.1 Functional requirements (v0.1)

| ID | Requirement | Verification |
|---|---|---|
| FR-01 | The system shall read log files from a user-specified local path. | Unit and integration tests |
| FR-02 | The user shall declare both the data origin (`real`, `lab`, or `synthetic`) and an explicit, stable `source_id` when ingesting data; ingestion without either shall be rejected. | Test |
| FR-03 | The system shall convert supported log lines into events conforming to the canonical schema (normalizing timestamps to UTC ISO 8601 using explicit `--default-year` and `--source-tz` inputs when omitted by the source, failing clearly if required inputs are missing) and shall retain the original raw line. | Golden-file tests |
| FR-04 | Lines that cannot be parsed shall be counted and reported, never silently discarded. | Test |
| FR-05 | Event identifiers shall be deterministic (derived from the explicit `source_id` reused across re-ingestions, event position, and raw content hash — never working directories, absolute paths, or temporary identifiers) so that identical lines at different positions remain distinct while re-ingesting the same source is idempotent even across file moves or appends. | Test |
| FR-06 | Rules shall be loaded from YAML using safe loading and validated; invalid rules shall produce clear errors and shall not be partially applied. | Test |
| FR-07 | The engine shall evaluate `match` rules against single events and `threshold` rules over non-overlapping `[t0, t0 + window)` event-time windows anchored on the first event of each group, assigning each event to a single window and emitting at most one detection only when the window closes (including in batch processing) if the count reaches the threshold. | Test with fixtures |
| FR-08 | Each detection shall reference its rule (with version), its evidence event IDs, and the ATT&CK metadata defined by the rule. | Test |
| FR-09 | ATT&CK identifiers in rules shall be format-validated (tactic `TA####`, technique `T####`, sub-technique `T####.###`). | Test |
| FR-10 | Alerts shall be generated from detections, deduplicated by a documented key and window, and support the states new, acknowledged, and closed. | Test |
| FR-11 | Events, detections, and alerts shall be persisted in SQLite and be retrievable after the process ends. | Test |
| FR-12 | The CLI shall allow running the pipeline, listing and inspecting each object type, and exporting results as JSON. | CLI tests |
| FR-13 | Every output (CLI, export) shall show the data origin of the underlying data. Mixed origins shall be reported as `mixed`. | Test |

### 7.2 Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 | **Determinism.** The same input and rules shall always produce the same events, detections, and alerts. |
| NFR-02 | **Offline operation.** The pipeline shall not require network access. |
| NFR-03 | **Minimal dependencies.** Dependencies shall be few, justified, and documented. The standard library is preferred. |
| NFR-04 | **Modularity.** Each pipeline stage shall be replaceable through a documented interface, and modules shall not import each other except through those interfaces. |
| NFR-05 | **Testability.** Every functional requirement shall have an automated test. Tests shall run without external services. |
| NFR-06 | **Safe input handling.** Log content and rule files are untrusted: no code evaluation, safe YAML loading, and attention to regular-expression performance. |
| NFR-07 | **Traceability.** Every detection and alert shall be traceable to its evidence events and, through them, to the original log line. |
| NFR-08 | **Documentation parity.** Documentation shall not describe behavior the code does not have. Status labels shall be updated in the same change that alters the code. |
| NFR-09 | **Portability.** Windows and Linux are both officially supported local platforms, without requiring Docker, WSL, virtual machines, or external services. |

### 7.3 Technical requirements

| Item | Requirement |
|---|---|
| Language | Python 3.11 or later |
| Packaging | `pyproject.toml` |
| Persistence | SQLite via the standard library |
| Rule and scenario format | YAML (safe loading) |
| Testing | pytest |
| Linting and formatting | Ruff |
| Continuous integration | GitHub Actions |
| License | MIT |

---

## 8. Data Policy

- Every event carries a mandatory `soclab.data_origin` field: `real`, `lab`, or `synthetic`.
- Detections, alerts, incidents, and scenarios inherit and display the origin of their source data.
- Real logs shall not be committed to the repository. The repository contains only `synthetic` or `lab` data.
- Dry-run or simulated outputs (for example, future SOAR actions) shall be labeled as simulated in their output and documentation.
- Results derived from synthetic data shall not be presented as evidence of real-world detection performance.

---

## 9. Assumptions, Constraints, and Risks

### Assumptions

- The project is developed and maintained by a single author, with an educational focus.
- Initial usage is local and offline.

### Constraints

- Simplicity takes priority over completeness in v0.1.
- The canonical schema must be stable enough to support later integrations without breaking the rule format.

### Risks

| Risk | Impact | Mitigation |
|---|---|---|
| The canonical schema is wrong or too narrow for later sources | Rework of parsers and rules | Version the schema; keep the v0.1 field set minimal; validate against Suricata and Wazuh samples at the start of v0.3 and v0.4 |
| Scope creep into SIEM-like features | Delayed or unfinished v0.1 | Enforce the out-of-scope list; use the Under evaluation label rather than committing |
| Documentation drifts from code | Loss of credibility | NFR-08; status updates in the same change as code |
| Synthetic data mistaken for real results | Misleading claims | Mandatory `data_origin`; policy in Section 8 |
| Sigma field mapping proves lossy | Limited rule compatibility | Defer Sigma until the schema is stable; document unsupported constructs |
| Unsafe handling of untrusted logs or rules | Security flaws in a security project | NFR-06; safe loaders; test with malformed input |

---

## 10. Acceptance Criteria for v0.1

Version 0.1 is complete only when all of the following hold:

1. Requirements FR-01 to FR-13 are met and each has at least one automated test.
2. The full pipeline runs end to end from the CLI on at least one labeled synthetic fixture, and the resulting detections and alerts match the fixture's committed expected output exactly.
3. Re-running the pipeline on the same input yields identical results and creates no duplicate events.
4. At least one `match` rule and one `threshold` rule exist, each with ATT&CK metadata.
5. Malformed log lines and invalid rules are handled with explicit, tested error behavior.
6. Continuous integration passes tests and linting on both Linux and Windows.
7. Every output shows its data origin.
8. The README status table, this document, and the roadmap reflect the actual state of the code.
9. No feature is presented as available unless it is tested.

---

## 11. Open Points

These implementation-level choices do not block Phase 0 and are tracked alongside [`ARCHITECTURE.md`](ARCHITECTURE.md#open-decisions) and [`ROADMAP.md`](ROADMAP.md) for resolution at the start of v0.1:

- Final v0.1 field set of the canonical schema.
- Selection of ATT&CK release to pin for ID validation.
- Default deduplication window and closed-alert behavior for alerts.
- Choice between standard-library dataclasses and a validation library for schema models.
- Contract expression in code (protocols or abstract base classes) and SQLite schema migration strategy.