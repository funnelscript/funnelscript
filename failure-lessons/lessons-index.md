# FunnelScript Failure Lessons Index

This index categorizes all engineering failures, debugging breakthroughs, and resulting architectural invariants across the FunnelScript ecosystem.

---

## Lessons Registry

| ID | Title | Category | Status | Primary Root Cause |
| :---: | :--- | :--- | :---: | :--- |
| **FL-001** | [Python Import Path in src-Layout](testing-and-verification.md#1-python-import-path-resolution-in-src-layout-pyproject-packages) | Testing & Verification | **Resolved** | Missing `pythonpath = ["src"]` in pytest options |
| **FL-002** | [Parser Method Signature Drift](testing-and-verification.md#2-parser-method-signature-drift-in-test-fixtures) | Testing & Verification | **Resolved** | Test fixture called `from_json_string` instead of `from_json_str` |
| **FL-003** | [Schema Title Assertion Mismatch](testing-and-verification.md#3-schema-title-assertion-mismatch-in-cli-unit-tests) | Testing & Verification | **Resolved** | Brittle literal assertion on human-readable title |
| **FL-004** | [Bun Test Type Absence Under tsc](testing-and-verification.md#4-bun-test-type-definition-absence-under-typescript-tsc--b) | Testing & Verification | **Resolved** | `bun-types` not registered in `tsconfig.json`'s `types` |
| **FL-005** | [Frozen Dataclass setattr Mutation](runtime-and-types.md#1-frozen-dataclass-attribute-mutation-via-object__setattr__) | Runtime & Types | **Resolved** | Calling unbound `object.__setattr__` without instance `self` |
| **FL-006** | [Linter Duck-Typing ID Access](runtime-and-types.md#2-linter-duck-typing-id-access-mismatch) | Runtime & Types | **Resolved** | Calling `.id` on collection already projected to strings |
| **FL-007** | [TypeScript Strict Unused & Union Access](runtime-and-types.md#3-typescript-strict-unused-variable--discriminated-union-build-failures) | Runtime & Types | **Resolved** | Unused JSX `React` imports & missing `'action' in step` type guards |
| **FL-008** | [Interactive CLI Subprocess Deadlock](runtime-and-types.md#4-interactive-cli-subprocess-deadlock-in-background-tasks) | DevOps & Tooling | **Resolved** | Interactive terminal prompts inside headless subshells |
| **FL-009** | [Conflating Model Assumptions with Language Axioms](architecture-and-domain-boundaries.md#1-conflating-model-assumptions-with-language-axioms) | Architecture & Scope | **Resolved** | Hardcoding e-commerce rules as universal compiler constraints |
| **FL-010** | [GitHub REST API Org Provisioning Block](architecture-and-domain-boundaries.md#2-github-rest-api-prohibition-on-personal-account-org-provisioning) | DevOps & Tooling | **Resolved** | Third-party REST API restricts org creation to web browser UI |
| **FL-011** | [New Module Collection Failure Before Behavioral RED](testing-and-verification.md#5-new-module-api-causing-pytest-collection-failure-before-behavioral-red) | Testing & Verification | **Resolved** | Bootstrap an executable API contract before counting behavior-level RED |
| **FL-012** | [World AST Incorrectly Sent to Campaign Linter](architecture-and-domain-boundaries.md#3-dispatching-a-new-typed-world-ast-into-the-legacy-campaign-linter) | Architecture & Scope | **Resolved** | Typed AST dispatch before invoking domain-specific compiler stages |
| **FL-013** | [Forward AST Union Declaration](testing-and-verification.md#13-forward-ast-type-alias-referencing-a-later-runtime-class) | Testing & Verification | **Resolved** | Module-level union evaluated before new class binding |
| **FL-014** | [Bun Missing from Shell PATH](testing-and-verification.md#14-bun-installed-but-missing-from-noninteractive-shell-path) | DevOps & Tooling | **Resolved** | Installed Bun binary not included in noninteractive zsh PATH |
| **FL-015** | [World Import Grammar Feature-Absence RED](testing-and-verification.md#15-world-import-grammar-rejected-source-modules-before-resolver-tests) | Testing & Verification | **Resolved** | Parser previously accepted only entity and agent declarations in World blocks |
| **FL-016** | [Unknown CLI Command False-Green TDD](testing-and-verification.md#16-invalid-negative-path-tdd-checks-counted-an-unknown-command-as-success) | Testing & Verification | **Resolved** | Nonzero exit code alone did not prove intended target validation |
| **FL-017** | [Double-Escaped Starter CLI Newline](testing-and-verification.md#17-double-escaped-newline-in-remotely-authored-cli-output) | DevOps & Tooling | **Resolved** | Nested editing transport escaped user-facing newline twice |
| **FL-018** | [Docs Copy Drift, Broken Links and False-Green Matcher](testing-and-verification.md#18-documentation-copy-drift-broken-links-and-a-false-green-matcher) | Documentation & Verification | **Resolved** | Cross-repo template drift, local file URLs and a zero-match regex |
| **FL-019** | [Bundled Skill Name Drift and Build Bloat](testing-and-verification.md#19-bundled-skill-name-drift-missing-shared-contract-and-ignored-build-bloat) | Developer Tooling | **Verified with full suites; vendor closure unverified** | Skill path metadata mismatch, entrypoint/registry link drift and ignored Cargo artifacts |

| **FL-020** | [Premature Finite-State Initializer Rejection](runtime-and-types.md#6-premature-finite-state-initialization-rejection-during-arithmetic-hardening-fl-020) | Runtime & Types | **Resolved** | New arithmetic finiteness guard accidentally changed existing initializer/payload validation timing |
| **FL-021** | [Conformance Oracle Float Serialization and Invalid Overflow Probe](testing-and-verification.md#21-conformance-oracle-float-serialization-and-invalid-overflow-probe) | Testing & Verification | **Resolved** | Decimal-kind erasure in independent JSON golden and a mathematically finite negative probe |
| **FL-022** | [Stable Agent RNG Cannot Be Claimed from a Shared Event Stream](testing-and-verification.md#22-stable-agent-rng-cannot-be-claimed-from-a-shared-event-stream) | Architecture & Verification | **Historical STOP; opt-in instance streams verified in 007A** | One default World run RNG remains coupled to event insertion order; isolated population instance streams are separately keyed |
| **FL-023** | [Ambient Decimal Context Corrupted Monetary Minor Units](testing-and-verification.md#23-ambient-decimal-context-silently-corrupted-financial-minor-units-fl-023) | Financial Precision | **Resolved in 007B** | Decimal scaleb obeyed ambient precision and silently rounded monetary amounts |
| **FL-024** | [Cross-Repo Accepted ADR Index Drift](architecture-and-domain-boundaries.md#recovery-checkpoint-duplicate-accepted-adr-indexes-drift-without-a-ci-gate-2026-11-02) | Architecture & Governance | **Verified in GitHub CI** | Historical decision indexes were maintained independently without cross-repository enforcement |
| **FL-025** | [Multi-Repo Tooling Scoping](multi-repo-workspace-tooling-scoping.md) | Workspace & Tooling | **Resolved** | Unscoped execution from umbrella parent directory polluting root |
| **FL-026** | [Terminal Width Diagnostic Wrapping](terminal-width-wrapping-diagnostic-assertions.md) | CLI & Verification | **Resolved** | Rich console 80-col wrapping breaking path assertions in CI |
| **FL-027** | [Subsystem Bridge CI Isolation](cross-repo-subsystem-bridge-ci-isolation.md) | Integration & Tooling | **Resolved** | Assuming sibling repo availability in isolated CI runners |
| **FL-028** | [Zombie Branch Protection Status Checks](decoupled-subsystem-zombie-branch-protection.md) | GitHub & Governance | **Resolved** | Stale required status checks persisting after subsystem decoupling |
| **FL-029** | [Optional Extra Resolved to an Unrelated PyPI Project](pypi-name-collision-fpm-extra.md) | Packaging & Dependencies | **Resolved** | Optional extra named the bare PyPI project `fpm`, owned by the Fortran Package Manager |
| **FL-030** | [Test Probe Did Not Mirror Runtime Discovery](test-environment-probe-must-mirror-runtime.md) | Testing & Verification | **Resolved** | Availability probe accepted a directory the runtime could not import |
| **FL-031** | [Executable Name Collision With an Unrelated Tool](fnpm-executable-discovery.md) | Packaging & Dependencies | **Resolved** | Forwarded to whatever `fpm` was first on `PATH`, which may be the Fortran tool |
| **FL-032** | [Absolute Throughput Gate Flaky Under Contention](absolute-throughput-gate-flaky-under-contention.md) | Testing & Verification | **Resolved** | Host-specific absolute throughput constant asserted in the default suite |

---

## Rules We Now Enforce

1. **Continuous Trajectory Synchronization:** The agent MUST update roadmaps (`ROADMAP.md`), debates (`DEBATES.md`), and failure lessons (`failure-lessons/`) whenever architectural decisions or milestone completions occur.
2. **Deterministic Scaffolding:** Never use interactive CLI wizards in automation; author explicit configuration files (`package.json`, `pyproject.toml`) and run non-interactive package managers.
3. **Multi-Runtime Type Bridging:** In TypeScript projects evaluated by `tsc` but executed by Bun, always declare `"types": ["bun-types"]` in `tsconfig.json`.
4. **Frozen Dataclass Safety:** `object.__setattr__(self, name, value)` must always supply `self` as the first argument when mutating frozen dataclasses in `__post_init__`.
5. **Separation of Language Kernel vs. Model Constraints:** The language compiler checks syntax, types, and topology; model-specific economic rules (mass conservation, liquidity halts, solvency bounds) must be declared as expressive constraints (`constraint { ... }`), not universal compiler axioms.
6. **Multi-Repo Hermetic Scoping:** Commands and test runners must execute with explicit `cwd` scoping to the target child repository; the umbrella parent directory must remain free of transient caches and uncoordinated binary artifacts ([FL-025](multi-repo-workspace-tooling-scoping.md)).
7. **Virtual Terminal Geometry & Normalized Assertions:** CLI diagnostics containing paths or panel-bordered text must instantiate wide virtual dimensions (`Console(width=1000)`) and test assertions must normalize whitespace to prevent ambient terminal width wrapping failures in headless CI ([FL-026](terminal-width-wrapping-diagnostic-assertions.md)).
8. **Sibling Subsystem Bridge Isolation:** Integration tests bridging external subsystem executables (`fpm`) must verify both capability-present and capability-absent branches, guaranteeing clean diagnostic exit in isolated CI runners where sibling checkouts do not exist ([FL-027](cross-repo-subsystem-bridge-ci-isolation.md)).
9. **Decoupled Status Check Reconciliation:** When retiring workflow jobs or decomposing monorepos into separate repositories, engineers must immediately reconcile remote GitHub branch protection required status checks via API to prevent zombie check deadlocks ([FL-028](decoupled-subsystem-zombie-branch-protection.md)).
10. **Dependency Names Are Not Owned By Us:** an optional extra or dependency must name the distribution we publish, never a bare project name that another tool already owns on PyPI ([FL-029](pypi-name-collision-fpm-extra.md)).
11. **Probes Mirror Runtime Discovery:** a test that decides whether a tool is available must repeat the discovery steps the runtime performs, including the import that needs the tool's own dependencies ([FL-030](test-environment-probe-must-mirror-runtime.md)).
12. **Executable Name Precedence:** when our command can share a name with an unrelated tool on `PATH`, try our primary name first and pin that order in a test ([FL-031](fnpm-executable-discovery.md)).
13. **Relative Performance Gates:** a benchmark gate compares two implementations measured in the same process on the same host, with repeats and the minimum as the estimator, never an absolute throughput or wall-clock constant ([FL-032](absolute-throughput-gate-flaky-under-contention.md)).
