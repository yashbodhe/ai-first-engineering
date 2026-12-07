# ai-runs: run-state files

One file per multi-step task (`structured` or `orchestrated` mode), named
`YYYY-MM-DD-<slug>.md`. A new session resumes from the file instead of from memory. See
[the operating model](../docs/harness/operating-model.md).

## Format

```markdown
# <task title>
- Status: active | paused | closed
- Branch: <branch>
- Mode: structured | orchestrated

## Goal
<one paragraph, in the user's terms>

## Acceptance criteria
- [ ] <user-visible, checkable>

## Milestones
| # | Milestone | State | Evidence |
|---|---|---|---|
| 1 | ... | planned / in_progress / verifying / sealed / deferred | <command → result> |

## Replan log
- <date>: <what changed>. Why: <reason>

## Verification
- <who verified (self / separate agent)>, <what ran>, <result>
```

Close the run (`Status: closed`) once the [completion gate](../docs/harness/completion-gate.md)
passes. Whether to commit run files or keep them local is a team choice; this template commits
them so that reviewers can see how the work went.
