---
name: "やったこと"
path: "projects/home/yattalog"
kind: "project"
status: "maintenance"
importance: "unset"
urgency: "unset"
updated: "2026-12-01"
---

# やったこと

## Purpose

Record completed activities as timed entries on the dedicated Google Calendar.

## Scope

- In scope: to be classified
- Out of scope: to be classified

## Resource map

Add only files an agent actually needs and state when to read each one.

| Path | Purpose | Read when |
|---|---|---|
| `work/STATE.md` | Current state and next actions | Session start |
| `work/TASKS.md` | Actionable queue | Session start |
| `agent-workflow/.managed-files.json` | Applied Harness technical state | Workflow update |
| `agent-workflow/HARNESS-UPDATE.json` | Current Home Controller request or deferral, when present | Workflow update |
| `agent-workflow/SYNC.md` | Unit decisions, local exceptions, and Reflection history | Workflow update |

## Lifecycle

Keep detailed progress in `work/STATE.md`; keep actionable items in `work/TASKS.md`.
