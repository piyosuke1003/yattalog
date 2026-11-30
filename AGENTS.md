# Agent entry point

Start by reading `PROJECT.md`, `work/STATE.md`, and `work/TASKS.md`. They contain this unit's identity, current position, and actionable queue. Where this unit keeps its work records is declared as `workRoot` in the home Unit registry; every path in this file already follows that declaration. At session start, locate the home root containing `system/home.json`. Read the document named by its `policy` field, resolve that document's `paths.harnessBulletin` relative to the home root, and read the top row of that bulletin. Compare its version with `templateVersion` in this unit's `agent-workflow/.managed-files.json`. If the bootstrap or bulletin pointer cannot be resolved, report the missing prerequisite instead of guessing an old physical path. They usually match, and then there is nothing to do. When they differ, follow that row's link to the release note for what changed, and settle the update before ordinary work, evaluating any `agent-workflow/HARNESS-UPDATE.json` request or deferral first. A release note lists every migration it needs, so a unit several versions behind still takes only the newest release; the transitions above its own version run in order as one transaction. A Unit agent may Apply only a `unit-eligible` release. A `controller-required` release needs a final Unit-specific Plan and a human-approved Home Controller request. Do not replace distributed files after the session's working context has been loaded; defer that update to the next session boundary. This unit is one part of a larger home: the home-wide rules live in `AGENTS.md` at the home root and in the structure map it loads, `system/doc/MAP.md`, and anything reaching outside this unit - a proposal for another unit, a change to a shared convention, knowledge going into Atlas - follows those rather than this file. Read `LOCAL.md` at session start when it exists; it holds the rules specific to this unit. Read other files only when their resource maps make them relevant.

## Always

- At a genuine new Unit session boundary, when the home commands are available, notify `Set-HarnessUpdateState.ps1 -Mode SessionStart -Project <this exact registered Unit path>`. It releases only an existing `next-session` deferral and never grants Apply permission. Ordinary Plan/board refreshes are not session boundaries; do not signal a new boundary after deferring in the same session.
- Treat files, not chat memory, as the durable source of truth.
- After meaningful progress, update `work/STATE.md` in the shape `agent-workflow/BASELINE.md` describes: the present only, with dated narrative moved to `work/history/`; record durable decisions in the project-specific location named by `PROJECT.md`.
- Keep actionable work owned by this unit in `work/TASKS.md`. Send cross-unit, unowned, or larger proposals to the home `inbox/_work_in/` as typed undecided input instead of assigning them here prematurely. Answer “what should I do next?” from this project's state and queue, not the home-wide catalog.
- Keep rules that are specific to this unit in `LOCAL.md`, not in this file. This router is a distributed file: an edit here is overwritten by the next release, and a unit whose copy diverges drops out of automatic distribution. `LOCAL.md` is unit-owned and is never distributed, so create it when there is a first rule to write and leave it absent otherwise.
- Record durable constraints in `DECISIONS.md` and history in `LOG.md` at this unit's root when they are needed. Same rule as `LOCAL.md`: create them on first use rather than carrying empty files.
- Preserve project-specific instructions and existing working-tree changes.
- Put human-delivered files in `_in/`; drain them according to `_in/README.md`.
- Record shared workflow friction as a `[workflow]` item in `work/TASKS.md`; do not redesign the common mechanism during product work.
- Before changing distributed workflow files, consult the machine ledger and `agent-workflow/SYNC.md`. Never overwrite a local patch blindly. `SYNC.md` records only Unit decisions, local exceptions, and reflection history; it is not the technical application-state authority.

## Resource map

| Path | Purpose | Read when |
|---|---|---|
| `PROJECT.md` | Stable identity, scope, lifecycle classification, resource map | Session start |
| `LOCAL.md` | Rules specific to this unit, when the file exists | Session start |
| `work/STATE.md` | Current position, next actions, blockers and waiting items, the present only | Session start and handoff |
| `work/history/` | Dated narrative and completed Tasks moved out of STATE and TASKS | Asking why, or looking for a finished Task |
| `work/TASKS.md` | Active work, queue, waiting items, workflow friction | Session start and task updates |
| `work/INITIATIVES.md`, `work/initiatives/` | Index of Unit-owned Initiatives, when present, and their records | Receiving or decomposing an Initiative |
| `system/home.json` -> `policy` -> `paths.harnessBulletin` | Resolve the home-relative upstream bulletin; one row per release, newest first | **Session start, every time** |
| the note linked from the bulletin row | What a specific release changes | Only when the bulletin is ahead of this unit |
| `agent-workflow/.managed-files.json` | Applied technical state, release/source digests, execution path, and report ID | Session start and workflow update |
| `agent-workflow/HARNESS-UPDATE.json` | Human-approved Home Controller request or explicit deferral, when present | Workflow update |
| `agent-workflow/SYNC.md` | Unit decisions, local exceptions, and reflection history | Workflow update |
| `agent-workflow/BASELINE.md` | Shared meaning of PROJECT / STATE / TASKS | When changing management files |
| `_in/` | Unclassified human input | Files are present beyond README |
| `AGENTS.md` at the home root, `system/doc/MAP.md` | Home-wide rules, routing, and the roles of the top-level directories | Before anything that reaches outside this unit |
| `DECISIONS.md`, `LOG.md` at this unit's root | Durable constraints and history, when this unit keeps them | Changing a constraint, or asking why something is the way it is |

This router comes from the `agent-workflow` project template and is replaced wholesale by each release. Project facts belong in project-owned files, and unit-specific rules belong in `LOCAL.md` - not here.
