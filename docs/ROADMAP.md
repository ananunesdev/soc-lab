# Roadmap

**Document status:** Draft for approval · **Last updated:** 2026-12-04

This roadmap describes the progressive development of SOC Lab. It is a plan, not a commitment to dates. Phases are ordered by dependency: each phase builds on a stable result from the previous one, and no phase begins until the exit criteria of the previous phase are met.

> **Current state: Phase 0. No source code exists yet. Every item below is 📋 Planned or 💡 Under evaluation unless stated otherwise.**

---

## Conventions

### Status labels

| Label | Meaning |
|---|---|
| ✅ **Implemented** | In the repository, covered by automated tests, and documented |
| 🚧 **In progress** | Work has started; not yet usable or not yet tested |
| 📋 **Planned** | Decided and documented; no code yet |
| 💡 **Under evaluation** | An idea with no commitment |

### Definition of Done

An item may be marked ✅ Implemented only when all of the following are true:

1. The code is merged and works as documented.
2. Automated tests cover it, including at least one failure or malformed-input case where relevant.
3. Documentation (README status table, scope, architecture) is updated in the same change.
4. Any data it uses is labeled with its origin (`real`, `lab`, or `synthetic`).
5. It is a working capability, not a mock-up. Simulated behavior is labeled as simulated.

### Versioning

The project uses `0.x` versions until the core model is stable. Breaking changes are allowed in `0.x` but must be documented. The canonical schema carries its own version, independent of the project version.

---

## Overview

| Phase | Version | Theme | Status |
|---|---|---|---|
| 0 | — | Documentation and planning | 🚧 In progress |
| 1 | v0.1 | Core pipeline: ingest → detect → alert | 📋 Planned |
| 2 | v0.2 | Incidents, investigation scenarios, ATT&CK coverage | 📋 Planned |
| 3 | v0.3 | Suricata integration | 📋 Planned |
| 4 | v0.4 | Wazuh integration | 📋 Planned |
| 5 | v0.5 | Sigma rule support | 📋 Planned |
| 6 | v0.6 | SOAR playbooks (dry-run) | 📋 Planned |
| — | — | Under evaluation | 💡 |

---

## Phase 0 — Documentation and Planning

**Objective:** Establish a clear, reviewable foundation before any code is written.

**Deliverables**

- `README.md` — presentation, objectives, educational scope, planned technologies.
- `docs/PROJECT_SCOPE.md` — purpose, planned functionality, limits, and requirements.
- `docs/ARCHITECTURE.md` — modular architecture, conceptual model, data flow, extension points, decisions.
- `docs/ROADMAP.md` — this document.
- `LICENSE` — MIT, with the copyright holder confirmed (`Copyright (c) 2026 Ana Nunes`, already in root).
- `.gitignore` — minimal Python, virtual environment, test/lint cache, SQLite, and local/personal config exclusions (keeping shared `.vscode/` configs trackable).

**Exit criteria**

- The four documents (`README.md`, [`PROJECT_SCOPE.md`](PROJECT_SCOPE.md), [`ARCHITECTURE.md`](ARCHITECTURE.md), `ROADMAP.md`) and `.gitignore` / `LICENSE` are reviewed and approved by the project owner.
- All relative internal links and section anchors resolve cleanly.
- Phase-0-blocking architectural decisions (explicit reusable `source_id` for deterministic `event.id`, canonical `detection.group_key` serialization for `detection.id`, non-overlapping `[t0, t0 + window)` `threshold` windows emitting only on window close, explicit `--default-year` / `--source-tz` UTC normalization, canonical schema core/required rules, Windows + Linux portability with LF/CRLF test coverage, and SOAR dry-run scope boundary) are resolved across all documents; remaining implementation-level choices in [`ARCHITECTURE.md`](ARCHITECTURE.md#open-decisions) are consciously deferred to v0.1.
- The documents are consistent with one another in terminology, scope boundaries, and status labels.

---

## Phase 1 — v0.1: Core Pipeline

**Objective:** Deliver a small, complete, **functional and testable** pipeline: files in, auditable alerts out.

**Deliverables**

| # | Deliverable | Notes |
|---|---|---|
| 1.1 | Repository scaffolding: `pyproject.toml`, package layout, Ruff, pytest, CI workflow (Linux + Windows) | Foundation for everything else |
| 1.2 | `schema` module: event, detection, and alert definitions; schema version; validation | Includes mandatory `soclab.data_origin` |
| 1.3 | `collectors`: local file collector | Batch only; mandatory `soclab.data_origin` and explicit `source_id`; cross-platform paths |
| 1.4 | `parsers`: Linux authentication log (SSH records) and JSON Lines | Explicit `--default-year` & `--source-tz`; UTC ISO 8601; fails clearly if missing |
| 1.5 | Deterministic event IDs and idempotent ingestion | Explicit `source_id` + position + content hash; independent of cwd/paths |
| 1.6 | `storage`: SQLite persistence for events, detections, alerts | Single access point; explicit connection closure |
| 1.7 | `detection`: YAML rule loading, validation, and `match` and `threshold` evaluation | Non-overlapping `[t0, t0 + window)` windows (emit on close); safe loading |
| 1.8 | ATT&CK metadata on rules, propagated to detections and alerts | ID format validation only |
| 1.9 | `alerting`: deduplication and lifecycle (new, acknowledged, closed) | Dedup policy documented |
| 1.10 | `cli`: run pipeline; list, show, and export events, detections, alerts | Data origin shown in every output |
| 1.11 | Labeled synthetic fixtures with expected outputs (golden files) | Each fixture declares `synthetic` or `lab` |
| 1.12 | Initial rule set: at least one `match` and one `threshold` rule, each with ATT&CK metadata | Small and tested |
| 1.13 | Documentation update: status tables, usage instructions that reflect real behavior | Only after the code works |

**Exit criteria** (mirrors [`PROJECT_SCOPE.md`, Section 10](PROJECT_SCOPE.md#10-acceptance-criteria-for-v01))

- Requirements FR-01 to FR-13 are met, each with at least one automated test.
- End-to-end run on a fixture produces detections and alerts identical to the committed expected output.
- Re-running on the same input yields identical results and no duplicates.
- Malformed lines and invalid rules have tested, explicit error behavior.
- CI passes tests and linting on both Linux and Windows (including LF and CRLF fixture handling).
- All documentation matches the code.

**Explicitly not in this phase:** incidents, scenarios, any external integration, SOAR, dashboards, continuous ingestion.

---

## Phase 2 — v0.2: Incidents, Scenarios, and ATT&CK Coverage

**Objective:** Move from "alerts exist" to "alerts are investigated", and make the ATT&CK mapping useful for study.

**Deliverables**

| # | Deliverable |
|---|---|
| 2.1 | `incidents` module: manual creation from alerts; status; timeline; notes; conclusion; CLI commands |
| 2.2 | Scenario format: `scenario.yaml` plus `investigation.md` (context, evidence, hypotheses, procedures, conclusion), with a loader and validator |
| 2.3 | Two or three example scenarios on labeled synthetic or lab-generated data, each reproducible and each with expected outputs |
| 2.4 | ATT&CK coverage report from the rule set, with documentation of its limits |
| 2.5 | Additional parsers and rules, driven by the needs of the scenarios (not added speculatively) |
| 2.6 | Documentation update |

**Exit criteria**

- An incident can be created from alerts, annotated, and closed, with tests.
- Every example scenario validates, declares its data origin, and its procedures lead to its stated conclusion on its own data.
- The coverage report is generated from rules and states that coverage means a rule exists, not that detection is reliable.

---

## Phase 3 — v0.3: Suricata Integration

**Objective:** Consume network IDS data through the existing pipeline without changing the engine.

**Deliverables**

| # | Deliverable |
|---|---|
| 3.1 | Review of real `eve.json` samples against the canonical schema; schema changes, if needed, follow the evolution rules |
| 3.2 | Collector and parser for `eve.json`, mapping relevant record types to canonical events |
| 3.3 | Handling of Suricata alerts as events with upstream metadata, and a documented promotion path into detections marked `external` |
| 3.4 | Fixtures from labeled sample data (only where licensing permits), with expected outputs |
| 3.5 | At least one scenario involving network data |
| 3.6 | Documentation update |

**Exit criteria**

- Sample `eve.json` data (including malformed record cases) flows through the pipeline to stored events in offline tests on Linux and Windows, without requiring Suricata installed.
- Third-party alerts are never presented as native detections (provenance and `external` promotion path tested).
- The core modules required no changes other than documented schema evolution.

---

## Phase 4 — v0.4: Wazuh Integration

**Objective:** Consume host-based monitoring data from Wazuh.

**Deliverables**

| # | Deliverable |
|---|---|
| 4.1 | Review of Wazuh alert samples against the canonical schema; schema evolution if necessary |
| 4.2 | Decision on the access method: file-based first; API access only if justified and documented |
| 4.3 | Collector and parser mapping Wazuh records to canonical events with upstream metadata |
| 4.4 | Fixtures and at least one scenario that combines host and network sources |
| 4.5 | Documentation update, including requirements for anyone reproducing the setup |

**Exit criteria**

- Sample Wazuh data (including malformed record cases) flows through the pipeline in offline tests on Linux and Windows.
- The project still runs fully without Wazuh installed or running.
- Correlation across Suricata and Wazuh data is demonstrated only through labeled data in a scenario.

---

## Phase 5 — v0.5: Sigma Rule Support

**Objective:** Allow community-style detection rules to be used with the canonical schema.

**Deliverables**

| # | Deliverable |
|---|---|
| 5.1 | Decision: build a converter or use an existing library, documented as an architecture decision |
| 5.2 | Field mapping from Sigma field names to the canonical schema |
| 5.3 | Conversion of a defined subset of Sigma into the internal rule format, including ATT&CK tags |
| 5.4 | Clear rejection of unsupported Sigma constructs, with a documented list of supported features |
| 5.5 | Tests with synthetic data showing converted rules producing the expected detections |
| 5.6 | Licensing review before any third-party rule is included in the repository |

**Exit criteria**

- Supported Sigma rules convert, validate, and produce expected detections in offline tests on Linux and Windows.
- Unsupported constructs fail loudly rather than being silently ignored.

---

## Phase 6 — v0.6: SOAR Playbooks (Dry-Run)

**Objective:** Introduce orchestrated response safely, as simulation first.

**Deliverables**

| # | Deliverable |
|---|---|
| 6.1 | Playbook definition format and the `response` module |
| 6.2 | Triggers from alerts and incidents |
| 6.3 | `dry_run` execution mode as the default; output labeled as **simulated** |
| 6.4 | Audit log of what each playbook would do |
| 6.5 | Tests proving dry-run mode makes no external calls and no system changes |
| 6.6 | Explicit documentation keeping live actions out of scope unless a separate scope decision is approved |

**Exit criteria**

- Playbooks run in dry-run mode only, deterministically, with simulated results clearly marked.
- No live action exists in this phase or in the approved roadmap.

---

## Under Evaluation

These ideas are recorded so they are not forgotten, but they carry no commitment and no schedule. Each would need a scope decision before moving into a phase.

| Idea | Considerations |
|---|---|
| Automatic correlation of alerts into incidents | Requires stable alerts and a clear correlation model |
| Continuous ingestion (file tailing) | Changes the determinism and testing model |
| Web dashboard or HTTP API | Adds dependencies and security surface |
| Additional storage backends (for example OpenSearch) | Only behind the existing storage contract |
| ATT&CK Navigator layer export | Low cost once the coverage report exists |
| More expressive rule types (sequences, cross-source correlation) | Significant complexity |
| Live SOAR actions | Safety and authorization implications; separate scope decision |

---

## Roadmap Maintenance

- The roadmap is reviewed at the end of every phase.
- Status labels change only when the Definition of Done is met.
- Items may be reordered, split, or dropped; changes and their reasons are recorded in the project history.
- The [README status table](../README.md#project-status) and this roadmap must always agree.