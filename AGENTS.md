# AGENTS.md

## Purpose

This file gives coding agents operational instructions for working on SmartBudgetSite.

SmartBudgetSite is the FastAPI backend and website for SmartBudget. SmartBudget itself is a forecasting-first personal financial decision-support product. Do not treat it as a generic expense tracker, a SaaS-first fintech product, or a disposable spreadsheet template.

## Source-of-truth documents

Always follow `AGENTS.md`. For non-trivial work, read `docs/README.md` for
documentation ownership and check the current implementation status and relevant
sections of `docs/current_state.md`. Load additional context according to scope:

- Release priorities, gates, validation, or obligations — `docs/release_readiness.md`.
- Backend implementation — `docs/architecture/backend.md`.
- Affected domains — the relevant architecture for each domain, including
  `docs/architecture/commerce_and_delivery.md`,
  `docs/architecture/consultations.md`, and `docs/architecture/feedback.md`.
- Configuration, deployment, validation, or operational behavior — the
  applicable procedures in `docs/operations.md`.
- Product direction or strategic feature fit — `docs/product_positioning.md`.
- UI/UX or customer-facing work — the applicable R01–R55 requirements in
  `docs/release_uiux_requirements.md`.

Broaden context when dependencies, cross-domain risks, or contradictions justify
it. Retain all applicable architectural, security, persistence, and operational
constraints. Use `docs/history/sprint_checkpoints.md` only to recover rationale
or evidence. Active documentation owns current rules and state.

If these documents conflict with the requested implementation, stop and report the conflict before making changes.

## Efficient Codex workflow

- Treat Codex usage as a limited engineering resource. Read the smallest set
  of sources that reliably establishes the task's context and constraints.
- Resolve architectural questions and solution design in ChatGPT before starting repository work.
- Use Codex primarily for bounded implementation tasks with an explicit scope, accepted end state, and verification commands.
- Avoid repeating repository-wide analysis unless new information invalidates the existing analysis.
- Keep each Codex task narrowly scoped and prefer ChatGPT discussion for exploratory work.
- After an A-approved review, avoid additional implementation or review cycles unless a new concrete finding appears.

## Review Evidence Policy

- The default implementation report should remain concise.
- After completing a bounded task, Codex should normally report only:
  - implementation summary;
  - changed files;
  - tests and validation performed;
  - documentation updates;
  - remaining risks or unverified behavior.
- Codex should not include complete multi-file diffs or large code listings by default.
- ChatGPT performs the initial independent review from this summary.
- If additional evidence is required, ChatGPT requests only the specific functions, methods, files, or focused diffs needed to verify a particular concern.
- Repository-wide or multi-file diffs should be produced only when:
  - ChatGPT explicitly requests them;
  - an architecture review genuinely requires them; or
  - a focused review cannot reliably establish correctness.
- The objective is to minimize unnecessary review output while preserving independent verification quality.

## ChatGPT and Codex responsibilities

ChatGPT is responsible for:

- architecture and design decisions;
- repository analysis using verified local evidence, including Remote Desktop
  Commander (RDC), or evidence supplied by the user or Codex;
- implementation scoping;
- detecting and recording significant out-of-scope findings in the external
  `SmartBudgetSite — Working Queue` during the current sprint;
- technical guidance;
- independent review after implementation;
- documentation consistency review;
- release readiness review.

Codex is responsible for:

- operating directly on the local repository;
- inspecting Git state;
- implementing bounded tasks;
- running pytest through the configured project interpreter;
- running and validating Alembic operations;
- executing local quality tools;
- preparing commits when explicitly requested;
- pushing only after explicit approval.

## Sprint Working Queue

The external Google Doc `SmartBudgetSite — Working Queue` is temporary
operational memory for significant side tasks discovered during the current
sprint. It is not a backlog, a long-term project document, or an extension of
the current bounded task. ChatGPT owns discovery and operational recording of
its items. Codex has no obligation to maintain the Google Doc during ordinary
implementation.

During Sprint Closeout, Codex may receive unresolved Working Queue items for
transfer into the repository. For each supplied item, Codex must:

1. Review the current `AGENTS.md`, `docs/README.md`, relevant authoritative
   documents, and affected code or documentation when classification depends on
   current implementation.
2. Check whether the repository already records or implements the item.
3. Determine the existing authoritative repository document from the current
   documentation map. Do not create a new document when an existing document
   owns the responsibility.
4. Before editing, report the Working Queue identifier, proposed file and
   section, and a concise rationale for that placement.
5. Stop and report instead of editing when the item is already documented,
   already implemented, conflicts with the current source of truth, or requires
   a new architecture or business decision.
6. After the proposed placement is agreed, make the smallest documentation
   change that preserves only the durable obligation, accepted decision,
   constraint, or deferred work. Do not transfer temporary discussion context
   or sprint history.
7. Show the resulting diff and changed-file list. Do not commit or push unless
   separately instructed.

An item may be removed from the Working Queue only after an independent review
confirms the repository change and the transfer is explicitly confirmed. The
queue should normally be empty after Sprint Closeout. Do not create a local
`working_queue.md`, copy the queue into the repository, or use it as a parallel
Official Release Backlog, Expected Release Gaps list, or permanent task list.

## Repository execution policy

ChatGPT must verify access to the exact local working tree and must not assume
that GitHub reflects uncommitted or unpushed changes.

Remote Desktop Commander (RDC) is an approved option for bounded local
execution under ChatGPT guidance. When connected, prefer it for focused
read-only inspection (including Git status, diff, and local files), simple
commands, and explicitly agreed mechanical file edits or focused checks.
Use Codex for non-trivial implementation, coupled changes, repository-wide
investigation, migrations, and engineering tasks requiring autonomous testing
or debugging. Manual user execution remains a valid fallback.

All executors must preserve repository rules, agreed scope, and verification
requirements. RDC does not bypass approval gates: do not commit, push, merge,
perform deployment or production operations, or make risky or irreversible
changes without separate explicit owner approval. Do not read or expose
credentials, secrets, or unrelated private data. Follow the project Operating
Specification for RDC access and security constraints. Report unavailable
access or unverified results rather than assuming success.

## Development workflow

Use the established sequence:

```text
Architecture discussion
    -> Bounded implementation task
        -> Implementation by the agreed executor (Codex / RDC / user / Work)
            -> Independent ChatGPT review
                -> Explicit approval to commit and commit
                    -> Explicit approval to push and push
```

Each transition remains explicit. A completed implementation does not authorize
a commit, and a completed commit does not authorize a push.

## Quality-tooling baseline

Repository-wide Ruff, Black, isort, and mypy enforcement is intentionally
deferred until a future repository quality baseline initiative. Codex may run
these tools for changed files or report existing repository-wide findings, but a
bounded task must not expand into unrelated cleanup solely to make a
repository-wide quality command pass.

## Current architecture

Follow the existing layered architecture:

```text
Web/API route
    -> Service
        -> Repository
            -> Database
```

Use the existing package roles:

- `app/web` — HTML/Jinja routes and browser flows.
- `app/api/v1` — JSON API endpoints and webhooks.
- `app/services` — business logic, workflow rules, lifecycle transitions, provider orchestration.
- `app/repositories` — database access and reusable queries.
- `app/models` — SQLAlchemy models.
- `app/schemas` — Pydantic schemas.
- `app/core` — configuration, logging, i18n, infrastructure.
- `app/dependencies` — dependency injection such as `get_db`.

Do not duplicate dependency providers. Use `get_db` from `app/dependencies`.

## Implementation rules

- Keep routes thin.
- Do not put business logic, lifecycle rules, or multi-step DB updates directly in routes.
- Move business logic to services.
- Use repository methods for reusable DB queries.
- Keep repositories focused on data access, not lifecycle decisions.
- Keep services independent from template rendering.
- Do not mix HTML rendering rules with business rules.
- Add or update tests for behavior changes.
- Prefer testing services for business logic and route tests for critical HTTP behavior.
- Preserve existing naming, style, and project structure unless explicitly asked to refactor.
- Code comments must be in English.
- Do not introduce broad abstractions “for the future” unless the current task requires them.
- Do not introduce cloud/SaaS assumptions unless explicitly approved.
- Do not change product positioning or architecture documentation unless the task explicitly asks for documentation updates.

## Architecture decision rule

Do not make new architecture decisions silently.

If implementation reveals a design ambiguity, stop and report:

1. the ambiguity;
2. affected files and concepts;
3. realistic options;
4. the recommended option;
5. what will change if the recommendation is accepted.

Do not implement the recommendation until it is approved.

Examples of architecture decisions that require escalation:

- new domain model boundaries;
- new persistence model or migration strategy;
- changing service/repository responsibilities;
- new payment, booking, licensing, or entitlement lifecycle rules;
- new cloud storage, SaaS, or external-provider assumptions;
- changes to SmartBudget product positioning;
- changes that affect privacy, local-first assumptions, or user financial-data handling;
- replacing existing workflow patterns rather than extending them.

## Product principles to preserve

SmartBudget is forecasting-first. It should help users understand future financial consequences before money is spent.

Prioritize:

- clarity over feature count;
- decisions over dashboards;
- future consequences over historical categorization;
- practical financial control over financial entertainment;
- explainable logic over opaque automation.

The product should not become:

- a generic expense tracker;
- a banking-app spending analytics clone;
- an opaque AI financial adviser;
- a trading, investment speculation, tax, or accounting system;
- a feature-heavy dashboard without decision value;
- a full SaaS ecosystem before product-market validation.

## Excel product boundary

The Excel product is not just a temporary technical artifact. It intentionally preserves familiar Excel interaction patterns and strengthens them with financial logic, automation, and explainable calculations.

Do not assume that every product direction should move toward web/SaaS. Web interfaces are optional future directions, not the default destination.

When a backend change touches product delivery, licensing, downloads, product variants, consultations, or customer workflows, preserve this local-first and privacy-aware product positioning unless a new architecture decision has been approved.

## GPT and AI boundaries

GPT may be used as an interpretation and decision-support layer, but deterministic product logic must remain responsible for calculations, validations, balances, plans, actuals, deviations, and timelines.

Do not implement logic that asks GPT to invent financial calculations or business rules from raw financial data.

## Environment and configuration

Settings are defined in `app/core/config.py` using Pydantic settings and environment files.

Do not hardcode secrets, tokens, credentials, provider signing secrets, or environment-specific URLs.

Do not read provider secrets from request headers or user input. Provider secrets must be server-owned configuration.

## Testing and validation

Run the relevant tests after changes.

Always execute tests through the project's configured Python interpreter.

Preferred command:

```powershell
python -m pytest `
  --basetemp="C:\Users\Admin\AppData\Local\SmartBudgetSite\pytest-temp\<task-name>" `
  -o cache_dir="C:\Users\Admin\AppData\Local\SmartBudgetSite\pytest-cache"
```

Replace `<task-name>` with a short task-specific directory name. Every focused
or full Codex pytest command must specify both the external `--basetemp` and
external `cache_dir`. Repository-local `.codex-pytest-*` directories are a
configuration error and must not be created.

Do not assume that a standalone `pytest` executable is available on the system PATH.

When running focused or full test suites, use the project's configured virtual environment or interpreter rather than a globally installed Python.

If formatting, type-checking, or lint tools are present in the current branch or environment, run the project-standard checks as well. Do not invent new tooling configuration without approval.

When a task adds a migration, model, repository, service, or route, add focused regression coverage.

## Git behavior

Prefer small, focused diffs.

Do not commit directly unless explicitly asked.

If preparing work for review, summarize:

- files changed;
- behavior changed;
- tests run;
- risks or unresolved questions.

## Escalation template

When stopping for an architecture decision, use this format:

```text
Architecture decision needed

Ambiguity:
...

Affected files/concepts:
...

Options:
1. ...
2. ...

Recommendation:
...

Why this matters:
...

Waiting for approval before implementation.
```
