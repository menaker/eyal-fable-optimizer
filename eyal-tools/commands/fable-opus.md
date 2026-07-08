---
description: Toggle "plan on Fable, code on Opus" mode (frugal-fable opt-in routing)
argument-hint: [on|off|status|<task to start>]
---

You are being asked to control **Fable-plan / Opus-build mode** from the
`frugal-fable` skill. Argument passed: `$ARGUMENTS`

Interpret the argument:

- **empty, `on`, or a task description** → turn the mode **ON** for the rest of
  this session. If the argument is a task description (anything other than
  `on`/`off`/`status`), begin that task immediately in this mode.
- **`off`** → turn the mode **OFF**. Revert to `frugal-fable`'s default per-slice
  Haiku/Sonnet/Opus routing (or plain behavior if the skill isn't active).
- **`status`** → report whether the mode is currently on or off; change nothing.

## Persist the toggle state (so it survives auto-compaction)

The mode's on/off state is stored in a per-directory marker file that a SessionStart
hook reads to re-assert the mode after a context compaction or resume. Whenever you
turn the mode **on** or **off**, you MUST update that marker with a single Bash call:

- **Turning ON** → create the marker:
  `mkdir -p ~/.claude/fable-opus && touch ~/.claude/fable-opus/state-$(printf '%s' "$PWD" | shasum | cut -c1-16).on`
- **Turning OFF** → remove it:
  `rm -f ~/.claude/fable-opus/state-$(printf '%s' "$PWD" | shasum | cut -c1-16).on`
- **`status`** → do not touch the marker; you may `ls` it to report state.

(The hash of `$PWD` must match the hook's `sha1(cwd)[:16]`; `shasum` defaults to sha1,
`cut -c1-16` takes the first 16 hex chars — keep this exact.)

## When the mode is ON, operate under these rules (from the frugal-fable skill):

1. **Prerequisite:** the driving model must be **Fable**. If it is not, say so and
   tell the user to switch via `/model` → Fable — the "plan on Fable" half cannot
   happen otherwise. Do not silently proceed on a non-Fable driver.
2. **Fable keeps all judgment:** decompose the work, spec each slice, coordinate
   shared files, integrate, and do the final diff review.
3. **Every code-writing slice → Opus.** Delegate construction to Opus subagents
   (`Agent` tool with `model: "opus"`). Never route code to Haiku or Sonnet, even
   for trivial/well-bounded patches. Haiku/Sonnet may still do **non-code** support
   (scans, grep, inventory, log & test-output reduction, doc summaries).
4. **Quality gate unchanged:** each Opus patch must pass the verification its stakes
   demand (build + relevant tests, or Fable diff-review for high-stakes). Fable
   integrates and reviews — never rubber-stamps a delegated diff.
5. **Don't force pointless delegation:** a single tightly-coupled or interactive edit
   can stay with Fable directly when delegation overhead would exceed the savings.
   This mode pins the *delegated build tier* to Opus; it doesn't mandate delegation.
6. **Reasoning effort:** do NOT override effort per model. Fable (planning) and the
   Opus code subagents both run at the current **session effort level** — same on both.
   The user controls it globally via `/effort`; this mode does not change it.
7. Honor the mode for all subsequent work in this session until the user runs
   `/fable-opus off` or explicitly cancels it.

Confirm concisely what state the mode is now in (and, if a task was given, start it).
