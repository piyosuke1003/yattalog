# Shared agent workflow baseline

- `PROJECT.md`: stable identity, scope, classification, and resource map. A directory inside this unit
  that has its own `AGENTS.md` or `CLAUDE.md` and is worked as a root of its own is a nested agent root:
  list it under `nestedRoots:` (unit-relative paths) in the front matter, and say in `LOCAL.md` how this
  unit's rules reach it. Distribution never writes into a nested root.
- `work/STATE.md`: the present only, about 50 lines in three sections: current position, next
  actions (at most three, one line each; the detail lives in the Task), and blockers / waiting. It is
  rewritten when one of those changes, and history is left to Git; an existing
  `work/history/YYYY-MM.md` stays as it is.
- `work/TASKS.md`: work decided on, in `Active`, `Waiting` and `Dormant` (set aside, the row saying
  when or on what it resumes); what is not decided yet is a line in `work/PROSPECT.md`, not a Task.
  A row states `priority` only when it is not `normal`. Completed rows stay under
  `Done`, where the next session sees them. Only when `Done` grows long, move its rows unchanged in bulk to
  `work/history/TASKS-YYYY-Qn.md`, where the home still collects them under the same ids; from the
  home root, `python system/interfaces/bin/Archive-CompletedTasks.py --owner <this unit's path> --apply`
  does it.
- Task row: the text is the precise description an agent works from; `title="..."` in its `task:`
  comment is a short Japanese title the owner reads as one line on the phone, left out when the text
  itself already is one. Keep every id.
- The work root's top level holds `STATE.md`, `TASKS.md`, `INITIATIVES.md` and `initiatives/`. One-off
  documents go in `work/history/`, `work/proposals/`, `work/runbooks/` or `work/reviews/`,
  keeping the date in the file name.
- Refer to things by name: write a number or symbol together with its name, and give a Task a title
  that says what is done on its own; its status is the heading it sits under and is not written in the title.
  Create a symbol system only for something referenced across files, with one definition table and a
  stated scope, and never renumber it; check the index in the home's `system/doc/VOCABULARY.md` first
  and add the new system there. One string carries one meaning and one concept one word: the official
  words are in that file (オーナー for the person, Unit for this unit, フェーズ・ステップ for units of
  process, 待機中 for waiting). Japanese text uses established compounds and loanwords, not coined
  native-word paraphrases (保管場所, not 置き場). Records, code identifiers and stored values are not
  rewritten (home decision 0052).
- `agent-workflow/hooks/`: the credential guard. It refuses `.env`-named files and added lines shaped
  like credentials, and never prints the value. `python system/restore.py` at the home root arms it for
  this clone. A known false positive goes in `agent-workflow/hooks/known-false-positives.txt`, staged
  with the commit, with a comment saying why; `--no-verify` is not a routine way past it.
- `[workflow]` task: friction in the common management mechanism that stopped work or came back; the home
  collector copies it to the upstream inbox.

Bring existing files to this shape the next time you update them. Nothing is deleted. When completed
rows are moved in bulk from `Done` to `work/history/TASKS-YYYY-Qn.md`, links to them are fixed in the same
change; STATE narrative is not moved, since its history is in Git.

This file defines common semantics only. Project facts, priorities, and product instructions remain project-owned.
