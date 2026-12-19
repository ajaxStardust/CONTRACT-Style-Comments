# CONTRACT.md — The Invariants (The Law)

> **"A system's boundaries define its identity. To change the system, you must first understand its constraints."**

## Purpose of This Artifact

In the **contract-style-comments** (CSC) framework, `CONTRACT.md` serves as the system's **Law Layer**. It defines the critical invariants, architectural boundaries, preconditions, and postconditions that must remain true across development sessions.

While code changes rapidly, the **Contract** represents the stable laws of the system. Project chronology and historical memory live in **version control** (`.git`), not in this law artifact.

---

## Required Reading Order

To ensure the agent is fully synchronized with the system's current state, the following sequence is mandatory at the start of every session:

1.  **[CONTRACT.md](CONTRACT.md)**: Establish the invariants and boundaries.
2.  **[WHY.md](WHY.md)**: Understand the relationship between artifacts and the governance rules.
3.  **[QUICKSTART.md](QUICKSTART.md)**: Verify the current operational state and key file map.
4.  **[ASSETS.md](ASSETS.md)**: Establish presentation and visual boundaries to resolve VSRs and stateless sensory blindness.
5.  **[FUTURE.md](FUTURE.md)**: Optionally review planned intent after governing synchronization (non-binding queue).

---

## System Invariants (The Law)

> **Modify this section to define the laws of your specific project.**

### Contract Statement Forms (recommended)
- **INVARIANT**: A condition that must always hold while the system operates.
- **PRECONDITION**: A required condition before a function, route, or process may execute.
- **POSTCONDITION**: A guaranteed condition after successful execution.
- **PROHIBITION**: A forbidden action or architecture pattern.

Use explicit labels where possible so claims are easy to test, audit, and dispute.

### 1. Architectural Boundaries
- **Rule**: Define the "What" and the "Must."
- **Example**: "The frontend must communicate with the backend exclusively through the `/api/v1` namespace."
- **Invariant**: Do not introduce direct database calls from the view layer.
- **Customization Tip**: For a web app, add: "User authentication must use JWT tokens; no session-based auth."

### 2. Data Integrity & State
- **Rule**: Define the shape and expectations of data.
- **Example**: "The `User` object must always contain a verified `uuid` before reaching the billing service."
- **Invariant**: Do not modify the `User` schema without updating the matching validation contract.
- **Customization Tip**: For an e-commerce site, add: "Product prices must be stored in cents (integer) to avoid floating-point errors."

### 3. Critical Route/Logic Chains
- **Rule**: Identify the paths that must not be blocked.
- **Example**: "The `/health` check must return a `200 OK` even if the database is in read-only mode."
- **Invariant**: Do not add middleware to the health-check route that requires a database connection.
- **Customization Tip**: For a CMS, add: "Admin login must remain accessible even during maintenance mode."

### 4. Multi-Agent Orchestration Invariants
- **Rule**: Define the control-plane and execution-plane boundaries when more than one stateless agent operates on the repository.
- **INVARIANT**: Only the Orchestrator (Conductor) may modify Triumvirate governance artifacts (`CONTRACT.md`, `WHY.md`, `QUICKSTART.md`). Workers are prohibited from editing these files.
- **INVARIANT**: A Worker may only modify files within its assigned silo as recorded in `DELEGATION.md`. Cross-silo edits require an explicit scope extension granted by the Orchestrator.
- **INVARIANT**: No two active Workers shall be assigned overlapping write scopes simultaneously.
- **INVARIANT**: Source-touching edits produced by Workers must be written as `.suggested` copies under `evidence/edited/` for Orchestrator or human review. They must not be applied directly to live source files at execute time.
- **INVARIANT**: The Orchestrator must reject or escalate any Delta proposal that lacks reproducible evidence (e.g., `evidence/pow.json`, test output, diff, or probe result).
- **PROHIBITION**: Workers must not self-adjudicate conflicts. A Worker that discovers a conflict with another Worker's output must raise the conflict to the Orchestrator rather than overwrite the conflicting evidence.
- **PROHIBITION**: The Orchestrator must not simultaneously act as a Worker on the same ticket. The control plane and execution plane must remain separate for the duration of an orchestrated task.
- **Customization Tip**: For a project using the example persona set, label the Orchestrator as "Cue" and the Worker roles as "Stores-It", "Solves-It", "Builder", and "Rescues-It". The labels are mnemonic handles; the authority model is defined by the invariants above.

### 5. Asset Lifecycle & Deploy Boundary
- **Rule**: Every static/binary resource directory MUST be classified by deploy lifecycle so that a code deploy never silently drops shipped assets or clobbers runtime-generated data.
- **INVARIANT**: Each resource directory MUST be tagged as exactly one of: **SHIP** (version-controlled, deployed with code), **GENERATED** (runtime-produced, owned by a record, never deployed), or **EPHEMERAL** (caches/logs/temp, never deployed). The registry of tags lives in `ASSETS.md`.
- **INVARIANT**: A deployment sync (rsync, SCP, CI artifact upload, or equivalent) MUST exclude GENERATED and EPHEMERAL directories explicitly *by subdirectory name*. It MUST NEVER exclude a parent directory that also contains SHIP assets.
- **PROHIBITION**: A parent-directory exclude (e.g., `--exclude='static/'` or `--exclude='public/'`) that drops SHIP assets (CSS/JS/images) alongside GENERATED assets (uploads/media) is a boundary violation — a Separation of Concerns failure in the deploy boundary. Name the GENERATED subdirectories individually instead.
- **Customization Tip**: For a web app with a shared `static/` parent housing both `static/css/` (SHIP) and `static/uploads/` (GENERATED), the safe exclude set is `--exclude='static/uploads/'`, never `--exclude='static/'`. Record the classification in `ASSETS.md` and the safe command in `QUICKSTART.md`.
- **Law-vs-Guidance Note**: This invariant is stated with `MUST`/`PROHIBITION`, not "should" or "for example". Stateless agents treat soft guidance as permission to ignore; the deploy boundary must be law.

### 6. Verification Enforcement (The Evidence Layer)
- **Rule**: Every strong contract claim must be challengeable by evidence. A claim that cannot be tested is guidance, not law.
- **INVARIANT**: Every strong contract claim (INV-XX) in this file MUST map to at least one executable check — either in `QUICKSTART.md`'s Proven Checks section or in `scripts/smoke_test.py`. If a claim cannot be challenged by evidence (tests, probes, logs, reproducible checks), it is non-binding prose and must be downgraded to guidance.
- **INVARIANT**: A `scripts/smoke_test.py` (or project-equivalent verification script) MUST exist at the project root. This script encodes the contract's claims as executable assertions and is the system's **Verification Steward**.
- **INVARIANT**: After any code change, deploy, or restart, the smoke test MUST be run before the change is considered complete. A change that passes the smoke test is "Proven"; a change that fails is not ready to ship.
- **INVARIANT (Scheduled Governance Runs — Heartbeat Enforcement)**: The repository supplies governance commands (lock/consistency sweepers, standing verification probes, archival checks) but MUST NOT install the schedule itself — scheduling is provisioned on the host outside the repository (cron, systemd timers, or the platform's scheduler). Every provisioned run MUST append one heartbeat line (UTC timestamp, run name, exit code) to a runtime heartbeat log (for example `instance/governance_heartbeat.log`; see `scripts/governance_heartbeat.py`), and `scripts/smoke_test.py` MUST assert that each expected run's heartbeat is fresh (within its cadence) AND carries exit code 0. A dead or failing scheduler therefore fails the verification gate instead of silently accumulating stale locks, unverified state, or un-archived history. The schedule stays outside the repo; the *proof that the schedule is alive* lives inside the smoke test.
- **Customization Tip**: The verification script is project-specific. For Python/Flask, use Flask's test client. For Node.js, use `curl` probes against the dev server. For a React SPA, use build verification + route smoke. The medium varies; the pattern — encode claims as executable checks — is universal.
- **Law-vs-Guidance Note**: This is `MUST`, not "should". A contract without enforcement is a suggestion. The smoke test closes the governance loop.

### 7. Production State Backup & Restore Boundary
- **Rule**: Before a session mutates production-persistent state or generated assets with durable user value, create a verified, restorable backup. Code history cannot reconstruct database rows, user uploads, generated-media mappings, or other runtime state.
- **PRECONDITION**: Before executing a production database migration, bulk update/delete, batch synthesis/render, data import, or generated-asset replacement, the steward MUST create a timestamped backup of every affected durable store. Read-only audits, code-only edits, and non-production tests do not require a production backup.
- **INVARIANT**: The backup MUST be stored outside the repository, deploy source tree, generated-media directory, and normal rsync/CI deploy paths. It MUST use restrictive permissions appropriate to the platform (for example, `0600` for database dumps containing user data).
- **POSTCONDITION**: The backup MUST be validated before the state-changing operation begins. For PostgreSQL custom-format dumps, `pg_restore -l <dump>` MUST succeed; use the equivalent non-destructive integrity/listing check for other databases or storage systems.
- **INVARIANT**: The execution record MUST identify the backup path or backup-system reference, creation timestamp, checksum when feasible, validation result, retention policy, and the specific mutation it protects. Record this evidence in `DELTALOG.md` or the project's deployment/audit log; never record credentials.
- **INVARIANT**: Retention MUST include a documented, project-appropriate minimum (for example, seven daily and four weekly recovery points). A backup policy without a retention window is incomplete.
- **PROHIBITION**: A restore MUST NOT be performed automatically, in place, or merely because a backup exists. A restore requires explicit Human-in-the-Loop approval after a dry-run/listing or isolated restore demonstrates the intended recovery scope.
- **Customization Tip**: Pair database dumps with a manifest of affected generated assets when records reference files. Restoring database rows without their referenced media is not a complete recovery.

---

## Governance

**The Governance Steward**: Within an active session, the AI agent is authorized — and expected — to act as the steward of this file.

1.  **Authorization**: The agent may propose updates when a new system invariant is discovered or an old one is intentionally retired.
2.  **Responsibility**: No scope-affecting code change is complete until the corresponding invariant is reflected here.
3.  **The Narrowest-Scope Rule**: Update this file only if the change affects an invariant, route, or boundary. If the change is operational, use `QUICKSTART.md`. If it affects visual branding or media assets, use `ASSETS.md`.
4.  **Planning Boundary**: Planned ideas and non-implemented direction belong in `FUTURE.md`, not in this law artifact.
5.  **Authority Boundary**: Governance authority remains with the Triumvirate (`CONTRACT.md`, `WHY.md`, `QUICKSTART.md`), supported by `ASSETS.md` for the presentation plane; `FUTURE.md` does not override law or runbook.
6.  **Verification Efficiency Rule**: Before asking maintainers for browser screenshots or DevTools/network captures, the agent should attempt first-party verification (`curl`, endpoint probes, config/code-path checks, reproducible shell evidence). Ask humans for browser-captured artifacts only when direct verification is genuinely unavailable (e.g., account-specific UI state, manual consent screens, or browser-only behavior).
7.  **The Unconditional Pre-Execution Gatekeeper**: An AI agent operating under CSC is strictly prohibited from executing code-altering scripts, batch pipelines, or media generators without first reconciling the narrowest owning specification (`DELTALOG.md` / `CONTRACT.md`). The Contract is not a passive startup manual; it is an active, pre-execution runtime gatekeeper. If user intent has ambiguity, the agent must define the targeted scope in a `DELTA` proposal before invoking execution tools.
8.  **Interactive Cadence & Anti-Spin Invariant**: Background processes and asynchronous tasks must never decouple the agent from real-time communication with the Human-in-the-Loop. When an asynchronous task is launched, the agent MUST immediately conclude its tool sequence with clear, conversational human feedback and yield execution rather than spinning in autonomous status-checking loops.
9.  **Post-Edit Daemon & Template Refresh Invariant**: After ANY modification to HTML templates, view macros, routes, backend logic, or stylesheets, the agent MUST immediately execute the runtime restart/rebuild command (e.g., `./restart-gunicorn.sh`, `systemctl restart <daemon>`, or `npm run build`) before running verification checks or asking the maintainer to test in a browser. Asking a human to review a web surface while the active server is still executing stale in-memory templates is a strict boundary violation.

**Enforcement Boundary (explicit):** This contract is governance law, not an auto-enforcing runtime. If a claim cannot be challenged by evidence (tests, probes, logs, reproducible checks), it risks becoming non-binding prose.

---

## Last Reviewed & Trigger

- **LAST REVIEWED**: YYYY-MM-DD-QUALIFIER  SIGNATURE: [maintainer identity]
- **REVIEW TRIGGER**: Update this file whenever a core system invariant, architectural boundary, critical logic chain, or multi-agent orchestration rule is modified.

**REVIEW TRIGGER Structure Example:**
```
REVIEW TRIGGER: Changing #chordmode, #degree, or #tonic IDs;
  changing note object shape ({degree, relSemitones, semitones, note});
  changing entry point (index.html); …
```

This shows the REVIEW TRIGGER is a **scanable list of touch-points**, not prose. Each item names what must be checked when that artifact changes.

**Stamp Signature Rule (mandatory):** Every `LAST REVIEWED` and `LAST UPDATED` line must end with `SIGNATURE: <agent-or-human identity>`. For LLM edits/reviews, include both tool identity and model when known (example: `SIGNATURE: GitHub Copilot (GPT-5.3-Codex)`). For direct human-only edits/reviews, use `SIGNATURE: Human maintainer`.

**Incident Naming Convention:** When documenting governance corrections or incident responses, use the stamp format `YYYY-MM-DD-INCIDENT-NAME` (example: `2026-04-07-STACK-NPM`). This creates a searchable, timestamped reference that maps to git history.

---

*Part of the `contract-style-comments` framework. For the full architectural manifesto, visit [WhatsOnYourBrain.com](https://whatsonyourbrain.com).*
