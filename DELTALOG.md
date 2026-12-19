# DELTALOG.md — The Proposal Queue (Transit of Law)

> **"The Law is stable, but the understanding of it evolves. The Delta Log is the la bridge between discovery and legalization."**

## Purpose
In the Multi-Agent Orchestration model, Workers are prohibited from modifying the Triumvirate. `DELTALOG.md` serves as the formal queue for proposing changes to the system's invariants, operational map, or reasoning.

---

## Proposal Queue

| ID | Proposed Change | Rationale | Status | Approver |
|---|---|---|---|---|
| `DELTA-001` | [Awaiting first proposal of this session] | - | `PENDING` | `CONDUCTOR-01` |
| `DELTA-002` | Add timestamp prefix `[YYYY-MM-DD] ` to all echo output lines. | User request for temporal traceability in echo logs. | `APPROVED` | `CONDUCTOR-01` |
| `DELTA-003` | Sync `contract/ASSETS.md` with `posts/Draft/BOOK_ASSETS.md` to include orchestration diagrams and migration assets. | Correcting "Diplomatic Incident" (divergence between app and book asset registries). | `APPROVED` | `CONDUCTOR-01` |

---

## Hot/Cold Monthly Split (Archive Discipline)

To keep cold-start CSC ingestion lean, `DELTALOG.md` operates on a **hot/cold monthly split**: this active file holds the current calendar month's recent window, standing rulings, open proposals, and the Archive Index. Closed calendar months live verbatim in `./contract/DELTALOG_ARCHIVE/deltalog-YYYY-MM.md` and are omitted from session startup unless auditing historical lineage.

**Rotation Policy**: Rotate a closed month into the archive once the next month opens (recommended grace window: 7 days). Record each archive's line count, byte size, and SHA-256 in the Archive Index. Rotation is a lossless **verbatim move** — entries and stamps are relocated byte-for-byte, never summarized or rewritten; history is preserved even when it contains duplicates or retired IDs. A read-only rotation probe (see `scripts/deltalog_rotation_probe.py`) can be scheduled alongside the heartbeat discipline (`CONTRACT.md` §6) so an overdue rotation fails verification instead of being forgotten.

---

## The Delta Lifecycle

1. **PROPOSED**: A Worker discovers a hidden axiom or a flaw in the current Law $\rightarrow$ submits a Delta.
2. **UNDER REVIEW**: The Conductor evaluates the Delta against the system's teleology (`WHY.md`) and existing invariants.
3. **APPROVED**: The Conductor agrees the change is necessary.
4. **MERGED**: The Conductor updates the corresponding Triumvirate artifact (`CONTRACT.md`, `WHY.md`, or `QUICKSTART.md`) and closes the Delta.

---

## Governance Corrections (Stamp Format)

When a delta results in a correction to the governance itself, record it using the incident naming convention:
`**Governance correction (YYYY-MM-DD-QUALIFIER):** [What was wrong and what was corrected.]`

---

## Last Updated
- **LAST UPDATED**: 2026-06-10-SYNC-INIT SIGNATURE: Claude Code (Gemma 4)
