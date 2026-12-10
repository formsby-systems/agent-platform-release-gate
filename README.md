# agent-platform-release-gate

**What a blocked release looks like, and the small test gate behind it.**

I run a private platform where AI coding agents write small patches under rules I set. Nothing reaches GitHub unless (1) the full test suite shows **no new failures**, and (2) an independent AI reviewer approves the **exact commit**. This repo is a public slice of that: one real example and the gate script.

## 1. The real example: two blocks, then an approval

[`ledger/release-story-2026-12-05.jsonl`](ledger/release-story-2026-12-05.jsonl) is eight rows copied unchanged from the platform's release ledger, in time order (UTC, Dec 5 2026):

| Time | Candidate | What happened |
|---|---|---|
| 04:09 | `aa12a004` | Check passed (5 commits). |
| 04:11 | `aa12a004` | **Blocked.** Reviewer found a finished item was being marked "done" even after a later review said changes were needed. |
| 04:22 | `fb89fbc0` | Fix submitted (6 commits). |
| 04:25 | `fb89fbc0` | **Blocked.** Reviewer found the fix treated "a ticket exists" as proof a review happened. |
| 04:30 | `86b45343` | Second fix submitted (7 commits). |
| 04:32 | `86b45343` | **Approved** after tests for both cases. |
| 04:37 | `86b45343` | Full suite: **1,756 tests, new failures 0**. |
| 04:37 | `86b45343` | Pushed to GitHub. |

A block is a recorded verdict, not a proven defect. **As of Dec 9 2026:** 16 gated pushes to GitHub since Dec 5, 87 block verdicts and 17 approvals (repeat verdicts on one candidate count separately, and approvals and pushes are counted separately). The suite behind the gate runs about 1,750 to 2,060 tests. The commits themselves are in a private repository, so hashes here cannot be checked by you; the point is the shape of the process.

## 2. The gate: fail only on new failures

Big suites often have failures that come from the machine (a library not installed), not the code. If you require a fully green run you either ignore red or never ship. This gate lists the known failures **by name**; a run passes only if every failure is already on the list. Anything else is a **new failure** and blocks the release. A run that crashed, was killed, or ran zero tests is never counted as a pass.

Try it (Python 3.10+, standard library only, about 10 seconds):

```sh
git clone https://github.com/formsby-systems/agent-platform-release-gate.git
cd agent-platform-release-gate
python3 -m unittest discover -s tests -t .        # the gate's own 3 tests: OK
python3 -m tools.suitecheck --root demo --known demo/known_failures.txt
# Ran 2 tests ...; known 0, now 1, new 1   -> NEW FAILURE, exit 1
python3 -m tools.suitecheck --root demo --known demo/known_failures.txt --update
python3 -m tools.suitecheck --root demo --known demo/known_failures.txt
# known 1, now 1, new 0                    -> exit 0
```

(`--update` rewrites `demo/known_failures.txt`; `git checkout demo/known_failures.txt` resets it.) Then add a failing test to `demo/tests/test_demo.py` and run it again: the new failure is named and the exit code is 1.

## What this leaves out, and why
The release script itself, the reviewer prompts, the spend caps and the rest of the platform are private. The baseline in the real platform is about 60 known failures tied to private modules and this laptop's environment; it is a visible list, not a hidden red suite. `failing_ids`, `completed` and `compare` are unchanged from the private tool; `main()` was adapted to take `--root` and `--known` and to use the current Python.

## Who wrote what
AI coding agents wrote the code, including this script. I set the rules (what counts as a pass, which failures are allowed), chose the review gate, and reviewed the results. Case study: [Agent Platform](https://formsby-systems.github.io/engineering-portfolio/agent-platform.html). MIT licensed.
