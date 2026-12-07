# Analyze: assess AI-readiness

Goal: an evidence-based picture of where agents will struggle in this repo, written to
`ai-first/ASSESSMENT.md`. **Read-only**: analysis changes nothing in the repo except that file.

## Step 1: run the automated audit

```sh
python3 <skill-dir>/scripts/ai_readiness.py <repo>          # markdown
python3 <skill-dir>/scripts/ai_readiness.py <repo> --json   # for the log
```

Record the score and level. The levels are:

| Level | Score | Meaning |
|---|---|---|
| L0 AI-opaque | < 30 | agents can't orient or verify; every change is a gamble |
| L1 AI-tolerant | 30–49 | agents can make local edits with heavy human steering |
| L2 AI-assisted | 50–69 | agents handle routine tasks; humans carry the context |
| L3 AI-guided | 70–84 | the repo carries the context; agents handle most tasks |
| L4 AI-native | 85+ | agents work multi-step tasks end to end, with independent verification |

If an `AGENTS.md` already exists, also run `check_docs.py --root <repo>` and record its findings.

## Step 2: qualitative review

The script sees structure; you need to see meaning. Sample, don't read everything: the root
README, the build files, the five largest source files, the five most recently changed
directories (`git log --name-only -n 200`), and one representative test file.

Answer each question in one or two lines, citing `path:line` evidence:

**Orientation**
1. Could a newcomer state what this system does and its main modules within five minutes?
2. Which domain terms are overloaded or misleading? (These go into the glossary first.)
3. Where do legacy and new patterns coexist, and is the blessed one declared anywhere?

**Change safety**
4. What is the single command to run the tests? Does it pass on a clean checkout today?
   (Run it. A test suite that doesn't run is a finding, not a footnote.)
5. Do tests need network, secrets or shared databases? Which ones?
6. Which hotspots (large and frequently changed files) have little or no test coverage?

**Boundaries**
7. Is there a recognizable module structure? Do modules reach into each other's internals?
8. Where is hidden global state (singletons, module-level mutable variables, env reads deep in
   logic)?
9. Which contracts (APIs, events, schemas) cross boundaries, and are they generated or hand-written?

**Footguns**
10. What compiles and passes tests but fails in production? Look in incident notes, reverts
    (`git log --grep=revert -i`) and comments like "do not", "careful", "hack", "HACK", "XXX".
11. How is money or precision-sensitive data represented?
12. What destructive operations could an agent run (migrations, deletes, deploy scripts)?

## Step 3: identify hotspots

```sh
git log --since=12.months --name-only --pretty=format: | sort | uniq -c | sort -rn | head -20
```

Cross that churn list with the audit's largest-files table. **Hotspot = high churn ∩ large file.**
Hotspots are where agent edits will collide and where refactoring pays off first, and they also
carry the most risk. Note each hotspot's test coverage.

## Step 4: write `ai-first/ASSESSMENT.md`

```markdown
# AI-first assessment: <repo>
Date: <YYYY-MM-DD> · Audit score: <n>/100 (<level>) · Commit: <sha>

## Summary
<3–5 sentences: what the system is, where agents struggle most, the first move.>

## Top risks for agents
1. <risk>: <evidence path:line>: <consequence for an agent>
2. ...

## Audit results
<the dimension table from ai_readiness.py>

## Qualitative findings
<the 12 answers, grouped as above, each with evidence>

## Hotspots
| File | Lines | Changes (12 mo) | Test coverage | Notes |

## Footguns to pin as hot-path facts
- <fact>: <why>: <how to enforce: test / lint / CI / hook>

## Open questions for the team
- <anything that looks deliberate-but-odd; do NOT resolve by guessing>
```

## Step 5: report

Tell the user the score, the top three risks, and that the next step is `plan`. Ask the open
questions now. Their answers often reorder the plan.
