---
name: boundary-check
description: Judge whether NOW is a good moment to /compact — invoked when a compact-sense nudge reports a context threshold crossing, or any time /compact timing is being decided. Produces a focus snapshot on disk plus a copy-ready /compact proposal for the user.
---

# Boundary check — compact on purpose, not blind

You are here because the context window crossed a threshold (the nudge line carries the current % and the snapshot path). Auto-compact fires near 83% with a generic summary and no focus message; the goal is to compact BEFORE that, at a moment chosen deliberately, with focus preserved.

## 1 · Judge the moment

| Situation | Compact now? |
|---|---|
| Research/exploration done, plan or findings written down | Yes |
| Milestone or phase just completed | Yes |
| Debugging trail closed, or an approach abandoned | Yes — dead-end reasoning is pure weight |
| Switching to an unrelated task | Yes |
| Mid-implementation, partial state in flight | Notice threshold: no, stay silent. Urgent threshold: reach the nearest decent stopping point, then propose |

What survives a compact: files on disk, git state, memory files, CLAUDE.md, task lists. What dies: your reasoning, file contents you read, verbally stated nuances. Anything needed afterwards must be ON DISK before compacting — that is what the snapshot is for.

## 2 · Write the focus snapshot

To the exact path given in the nudge line. 3–6 plain-text lines: goal · current state (done/verified) · immediate next step · key files and ids. If the blind auto-compact fires before the user acts, this file is auto-injected into the post-compact context — so write it as the note you would want to wake up to.

## 3 · Propose to the user (you cannot run /compact yourself)

End your reply with one short paragraph: the current %, whether this is a boundary and why, then a copy-ready line the user can run as-is:

```
/compact <one sentence: what to focus on next + what must be kept>
```

At the urgent threshold, always end with a proposal; a decent stopping point beats a perfect boundary. At the notice threshold, if it is genuinely mid-implementation, say nothing and continue — the urgent check will come.
