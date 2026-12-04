# SOC Lab

A modular, independent laboratory for studying and experimenting with Security Operations Center (SOC) workflows: log ingestion, normalization, detection engineering, alerting, and investigation.

> **Project status: Phase 0 — documentation and planning only.**
> No source code has been implemented yet. Everything described in this repository as a feature is **planned** unless it is explicitly marked **Implemented** in the [status table](#project-status). This README is updated only when the code, the tests, and the documentation all agree.

---

## Table of Contents

- [Purpose](#purpose)
- [Educational Scope](#educational-scope)
- [Core Concepts](#core-concepts)
- [Project Status](#project-status)
- [Planned Technologies](#planned-technologies)
- [Planned Repository Structure](#planned-repository-structure)
- [Data Integrity and Synthetic Data Policy](#data-integrity-and-synthetic-data-policy)
- [Documentation](#documentation)
- [Responsible Use](#responsible-use)
- [Contributing](#contributing)
- [License](#license)

---

## Purpose

SOC Lab is a hands-on environment for learning how a SOC pipeline works from the inside. Instead of treating detection and triage as black boxes, the project builds each stage as a small, testable, replaceable module:

```
events  →  detections  →  alerts  →  incidents  →  (planned) response
```

The first release targets a deliberately small but **functional and testable** core: it ingests log files, normalizes them to a common schema, evaluates detection rules, and produces auditable alerts. Integrations with external tools are designed for from the beginning, but they are not part of the first release.

### Objectives

1. Provide a clear, minimal reference implementation of a SOC data pipeline in Python.
2. Make the distinction between **events**, **detections**, **alerts**, and **incidents** explicit in both documentation and data model.
3. Treat detection rules as versioned, testable artifacts mapped to **MITRE ATT&CK** tactics and techniques.
4. Support structured **investigation scenarios** (context, evidence, hypotheses, procedures, conclusion) for practice and study.
5. Remain modular, so that Suricata, Wazuh, Sigma, and SOAR tooling can be added later without redesigning the core.
6. Keep every claim in the documentation verifiable against the code and tests.

### Non-Objectives

SOC Lab is **not** a production SIEM, an EDR, a replacement for Wazuh or Suricata, or an offensive security toolkit. See [`docs/PROJECT_SCOPE.md`](docs/PROJECT_SCOPE.md) for the complete list of limits.

---

## Educational Scope

The project is intended for:

- Students and practitioners studying defensive security and detection engineering.
- Experimentation with log analysis, rule writing, and triage workflows in an isolated lab.
- Portfolio-grade demonstration of design decisions, testing practice, and documentation discipline.

It is designed to be read as well as run: the architecture documentation records the reasoning behind each decision so that the trade-offs can be studied, challenged, and extended.

---

## Core Concepts

The project uses four terms with precise, distinct meanings. They are used consistently across all documentation and in the data model.

| Concept | Definition | Produced by | Planned in |
|---|---|---|---|
| **Event** | A normalized record of something that was observed in a log source. An observation, with no judgment attached. | Collectors and parsers | v0.1 |
| **Detection** | The fact that a detection rule matched one or more events. Carries the rule reference, the evidence (event IDs), and ATT&CK metadata. | Detection engine | v0.1 |
| **Alert** | An actionable notification derived from one or more detections, with a lifecycle (for example, new, acknowledged, closed) and deduplication. | Alert manager | v0.1 |
| **Incident** | An analyst-assessed grouping of related alerts representing a security matter that requires investigation, with a timeline and a conclusion. | Analyst (manual in first iteration) | v0.2 |

A detection is not necessarily worth a human's attention; an alert is; an incident is a human judgment about what the alerts mean. Details are in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## Project Status

### Status legend

| Label | Meaning |
|---|---|
| ✅ **Implemented** | Exists in the repository, is covered by automated tests, and is documented. |
| 🚧 **In progress** | Work has started; not yet usable or not yet tested. |
| 📋 **Planned** | Decided and documented; no code yet. |
| 💡 **Under evaluation** | An idea with no commitment. May be changed or dropped. |

### Current status

| Capability | Target version | Status |
|---|---|---|
| Project documentation (README, scope, architecture, roadmap) | Phase 0 | 🚧 In progress |
| Canonical event schema (simplified, ECS-inspired) | v0.1 | 📋 Planned |
| File-based log collection | v0.1 | 📋 Planned |
| Parsers: Linux authentication log, JSON Lines | v0.1 | 📋 Planned |
| Rule engine: single-event match and threshold rules | v0.1 | 📋 Planned |
| MITRE ATT&CK metadata on rules, detections, and alerts | v0.1 | 📋 Planned |
| Alert generation with deduplication and lifecycle | v0.1 | 📋 Planned |
| SQLite persistence | v0.1 | 📋 Planned |
| Command-line interface | v0.1 | 📋 Planned |
| Automated tests with labeled synthetic fixtures | v0.1 | 📋 Planned |
| Incident records (manual creation) | v0.2 | 📋 Planned |
| Investigation scenario format and example scenarios | v0.2 | 📋 Planned |
| ATT&CK coverage report | v0.2 | 📋 Planned |
| Suricata integration (`eve.json`) | v0.3 | 📋 Planned |
| Wazuh integration | v0.4 | 📋 Planned |
| Sigma rule support | v0.5 | 📋 Planned |
| SOAR playbooks (dry-run mode only; live actions out of scope) | v0.6 | 📋 Planned |
| Web dashboard or API | — | 💡 Under evaluation |

The phased plan, deliverables, and exit criteria are in [`docs/ROADMAP.md`](docs/ROADMAP.md).

---

## Planned Technologies

None of the following is installed or used yet. The table records intent.

| Technology | Role | Target |
|---|---|---|
| Python 3.11+ | Primary language | v0.1 |
| SQLite (standard library) | Local persistence of events, detections, alerts | v0.1 |
| YAML (PyYAML, safe loading only) | Rule and scenario definitions | v0.1 |
| pytest | Automated testing | v0.1 |
| Ruff | Linting and formatting | v0.1 |
| GitHub Actions | Continuous integration | v0.1 |
| MITRE ATT&CK | Taxonomy for rule and detection metadata | v0.1 (IDs); v0.2 (coverage reporting) |
| Elastic Common Schema (ECS) | Inspiration for the canonical schema; the schema itself is original and simplified | v0.1 |
| Suricata | Network IDS as an event and alert source | v0.3 |
| Wazuh | Host-based monitoring platform as an event and alert source | v0.4 |
| Sigma | Vendor-neutral detection rule format | v0.5 |
| SOAR tooling | Orchestrated response in dry-run mode only (no live actions) | v0.6 |

SOC Lab officially supports running locally on both **Windows and Linux** (Python 3.11+) without Docker, WSL, virtual machines, or external services. Dependencies are kept to a minimum on purpose; any addition must be justified in the architecture documentation.

---

## Planned Repository Structure

This layout is a **plan**. At the end of Phase 0 only the root project files (`README.md`, `LICENSE`, `.gitignore`, `.gitattributes`) and `docs/` exist.

```
soc-lab/
├── README.md
├── LICENSE                  # MIT
├── .gitignore
├── .gitattributes
├── pyproject.toml           # planned, v0.1
├── docs/
│   ├── PROJECT_SCOPE.md
│   ├── ARCHITECTURE.md
│   └── ROADMAP.md
├── src/soclab/              # planned, v0.1
│   ├── schema/              # canonical event, detection, alert definitions
│   ├── collectors/          # log sources → raw records
│   ├── parsers/             # raw records → canonical events
│   ├── detection/           # rule loading and evaluation
│   ├── alerting/            # alert generation, deduplication, lifecycle
│   ├── storage/             # SQLite persistence
│   ├── cli/                 # command-line interface
│   ├── incidents/           # planned, v0.2
│   ├── integrations/        # planned, v0.3+
│   └── response/            # planned, v0.6
├── rules/                   # detection rules (YAML), with ATT&CK metadata
├── scenarios/               # investigation scenarios, planned v0.2
├── datasets/                # labeled synthetic or lab-generated data
└── tests/
```

---

## Data Integrity and Synthetic Data Policy

This project follows explicit rules so that nothing simulated is mistaken for real:

1. **Every dataset declares its origin.** Each event carries a mandatory `soclab.data_origin` attribute with one of three values: `real`, `lab` (captured from a controlled lab environment), or `synthetic` (written or generated artificially).
2. **Origin propagates.** Detections, alerts, incidents, reports, and CLI output inherit and display the origin of the data they were derived from.
3. **No unmarked fixtures.** Test data and example scenarios must be labeled as synthetic or lab-generated in both their metadata and their documentation.
4. **No demonstration-only features.** A capability is not presented as available unless it is implemented and tested. Simulated behavior (for example, a dry-run response action) is always labeled as simulated in its output.
5. **No performance or accuracy claims** will be published without a reproducible method and a stated data origin.

---

## Documentation

| Document | Content |
|---|---|
| [`docs/PROJECT_SCOPE.md`](docs/PROJECT_SCOPE.md) | Purpose, planned functionality, limits, and requirements |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Modular architecture, conceptual model, data flow, extension points, and design decisions |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Phased development plan with deliverables and exit criteria |

---

## Responsible Use

SOC Lab is a defensive, educational project. Use it only with data and systems you own or are explicitly authorized to analyze. The project does not include, and will not accept contributions of, exploit code, malware, or offensive tooling. Log files may contain personal or sensitive information; do not commit real logs to this repository.

---

## Contributing

A contribution guide has not been written yet. Until it exists, please open an issue to discuss proposals before submitting changes. Contributions must respect the status conventions, the data policy, and the scope described in this repository.

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) in the repository root.

MITRE ATT&CK® is a registered trademark of The MITRE Corporation. Suricata, Wazuh, Sigma, and other tools named in this repository are the property of their respective owners; SOC Lab is not affiliated with or endorsed by them.