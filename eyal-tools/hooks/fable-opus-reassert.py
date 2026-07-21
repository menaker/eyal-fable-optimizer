#!/usr/bin/env python3
"""SessionStart hook: re-assert Fable-plan / Opus-build mode (or the full-loop
Fable-plan / Opus-build / Fable-verify mode) after a context compaction (or on
resume) if a mode was left ON for the current working dir.

State is a per-directory marker file created/removed by the /fable-opus command:
  ~/.claude/fable-opus/state-<sha1(cwd)[:16]>.on       -> build mode
  ~/.claude/fable-opus/state-<sha1(cwd)[:16]>.verify   -> verify mode
The two are mutually exclusive; if both somehow exist, verify mode wins.
"""
import sys, os, json, hashlib

SHARED_RULES = (
    "- Fable keeps all judgment: decompose, spec each slice, coordinate shared "
    "files, integrate, and review the final diff.\n"
    "- Every code-writing slice goes to an Opus subagent (Agent tool with "
    'model: "opus"). Never route code construction to Haiku or Sonnet; they may '
    "still do non-code support (scans, grep, log/test-output reduction).\n"
    "- Reasoning effort: same on both — whatever the session effort is; do not "
    "override per model.\n"
)

FOOTER = (
    "- The mode stays ON until the user runs `/fable-opus off` or switches modes.\n"
    "Note: this requires the session model to be Fable for the planning half; if "
    "it is not, tell the user to switch via /model -> Fable."
)

BUILD_CONTEXT = (
    "Fable-plan / Opus-build mode was ON in this working directory before the "
    "context was compacted (or this session was resumed). Continue operating in "
    "that mode automatically:\n"
    + SHARED_RULES +
    "- Quality gate unchanged: each Opus patch must pass the verification its "
    "stakes demand, and Fable reviews the diff.\n"
    + FOOTER
)

VERIFY_CONTEXT = (
    "Fable-plan / Opus-build / Fable-verify mode was ON in this working directory "
    "before the context was compacted (or this session was resumed). Continue "
    "operating in that mode automatically:\n"
    + SHARED_RULES +
    "- MANDATORY Fable verification phase after Opus executes, every task: Fable "
    "reads the full diff against the spec (correctness, edge cases, regressions, "
    "security), build + relevant tests actually run (cheap agents may run them, "
    "Fable judges the results), and nothing is reported done until verification "
    "passes.\n"
    "- If verification fails, Fable writes a corrective spec back to Opus and "
    "re-verifies; after 2 failed Opus rounds on the same slice, Fable fixes it "
    "directly.\n"
    + FOOTER
)

def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0

    cwd = data.get("cwd") or os.getcwd()
    source = (data.get("source") or "").lower()  # startup | resume | compact | clear

    # Only re-assert on compaction and resume — never silently on a fresh startup.
    if source not in ("compact", "resume"):
        return 0

    h = hashlib.sha1(cwd.encode("utf-8")).hexdigest()[:16]
    base = os.path.expanduser(f"~/.claude/fable-opus/state-{h}")
    if os.path.exists(base + ".verify"):
        context = VERIFY_CONTEXT
    elif os.path.exists(base + ".on"):
        context = BUILD_CONTEXT
    else:
        return 0

    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        }
    }))
    return 0

if __name__ == "__main__":
    sys.exit(main())
