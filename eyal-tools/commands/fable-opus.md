---
description: Toggle "plan on Fable, code on Opus" mode, or the full-loop "plan on Fable, code on Opus, verify on Fable" mode (frugal-fable opt-in routing)
argument-hint: [on|verify|off|status|<task to start>]
---

You are being asked to control the **Fable/Opus routing modes** from the
`frugal-fable` skill. Argument passed: `$ARGUMENTS`

There are two mutually exclusive modes:

- **Build mode** (`on`) — *Fable-plan / Opus-build*: Fable plans and reviews,
  every code-writing slice goes to Opus. Verification depth is stakes-based.
- **Verify mode** (`verify`) — *Fable-plan / Opus-build / Fable-verify*: same
  routing, but after Opus executes, Fable ALWAYS runs a dedicated verification
  phase on the result before the task may be reported done.

Interpret the argument:

- **empty, `on`, or a task description** → turn **build mode ON** for the rest of
  this session. If the argument is a task description (anything other than
  `on`/`verify`/`off`/`status`), begin that task immediately in this mode.
- **`verify`** (optionally followed by a task description) → turn **verify mode
  ON** for the rest of this session. If a task follows the word `verify`, begin
  it immediately in this mode.
- **`off`** → turn **both modes OFF**. Revert to `frugal-fable`'s default
  per-slice Haiku/Sonnet/Opus routing (or plain behavior if the skill isn't active).
- **`status`** → report which mode (if any) is currently on; change nothing.

## Persist the toggle state (so it survives auto-compaction)

The mode state is stored in per-directory marker files that a SessionStart hook
reads to re-assert the mode after a context compaction or resume. The two modes
are mutually exclusive — whenever you change state, you MUST update the markers
with a single Bash call:

- **Build mode ON** → create its marker and clear the other:
  `mkdir -p ~/.claude/fable-opus && h=$(printf '%s' "$PWD" | shasum | cut -c1-16) && touch ~/.claude/fable-opus/state-$h.on && rm -f ~/.claude/fable-opus/state-$h.verify`
- **Verify mode ON** → create its marker and clear the other:
  `mkdir -p ~/.claude/fable-opus && h=$(printf '%s' "$PWD" | shasum | cut -c1-16) && touch ~/.claude/fable-opus/state-$h.verify && rm -f ~/.claude/fable-opus/state-$h.on`
- **Turning OFF** → remove both:
  `h=$(printf '%s' "$PWD" | shasum | cut -c1-16) && rm -f ~/.claude/fable-opus/state-$h.on ~/.claude/fable-opus/state-$h.verify`
- **`status`** → do not touch the markers; you may `ls` them to report state.

(The hash of `$PWD` must match the hook's `sha1(cwd)[:16]`; `shasum` defaults to sha1,
`cut -c1-16` takes the first 16 hex chars — keep this exact.)

## When either mode is ON, operate under these rules (from the frugal-fable skill):

1. **Prerequisite:** the driving model must be **Fable**. If it is not, say so and
   tell the user to switch via `/model` → Fable — the "plan on Fable" half cannot
   happen otherwise. Do not silently proceed on a non-Fable driver.
2. **Fable keeps all judgment:** decompose the work, spec each slice, coordinate
   shared files, integrate, and do the final diff review.
3. **Every code-writing slice → Opus.** Delegate construction to Opus subagents
   (`Agent` tool with `model: "opus"`). Never route code to Haiku or Sonnet, even
   for trivial/well-bounded patches. Haiku/Sonnet may still do **non-code** support
   (scans, grep, inventory, log & test-output reduction, doc summaries).
4. **Don't force pointless delegation:** a single tightly-coupled or interactive edit
   can stay with Fable directly when delegation overhead would exceed the savings.
   These modes pin the *delegated build tier* to Opus; they don't mandate delegation.
5. **Reasoning effort:** do NOT override effort per model. Fable (planning) and the
   Opus code subagents both run at the current **session effort level** — same on both.
   The user controls it globally via `/effort`; these modes do not change it.
6. Honor the mode for all subsequent work in this session until the user runs
   `/fable-opus off`, switches modes, or explicitly cancels it.

### Build mode only (`on`)

7. **Quality gate — stakes-based:** each Opus patch must pass the verification its
   stakes demand (build + relevant tests, or Fable diff-review for high-stakes).
   Fable integrates and reviews — never rubber-stamps a delegated diff.

### Verify mode only (`verify`)

7. **Mandatory Fable verification phase — every task, every slice, no exceptions.**
   After Opus finishes executing (and Fable has integrated), Fable runs a
   dedicated verification pass before anything is reported done:
   - **Diff review on Fable:** read the full diff against the spec — correctness,
     edge cases, regressions, security, and spec compliance. Not a skim.
   - **Checks actually run:** build + relevant tests execute (cheap agents may
     *run* them, but Fable judges the results).
   - **Fail → corrective loop:** if verification fails, Fable writes a corrective
     spec and sends it back to an Opus subagent, then re-verifies. After **2**
     failed Opus rounds on the same slice, Fable takes over and fixes it directly.
   - **Report honestly:** the task is "done" only after Fable's verification
     passes; if anything was skipped or is still failing, say so explicitly.

Confirm concisely what state the mode is now in (and, if a task was given, start it).
