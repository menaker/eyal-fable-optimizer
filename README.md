# eyal-tools — Claude Code plugin

Everything for the **"plan on Fable, code on Opus"** workflow, plus a few extra
skills, in a single Claude Code plugin.

## Install (one marketplace, one plugin)

```bash
claude plugin marketplace add menaker/eyal-fable-optimizer
claude plugin install eyal-tools@eyal-tools-marketplace
```

Then **restart Claude Code**. That's it — you now have everything below.

> Replace `menaker/eyal-fable-optimizer` with the actual `owner/repo` if this was forked.

## What you get

| Component | What it does |
|---|---|
| **`frugal-fable`** skill | Keeps Fable on the judgment and delegates heavy work to cheaper models. Includes the opt-in **Fable-plan / Opus-build mode**. |
| **`/fable-opus`** command | Toggle the mode: `/fable-opus on`, `/fable-opus off`, `/fable-opus status`, or `/fable-opus <task>`. |
| **SessionStart hook** | Automatically re-asserts the mode after a context auto-compaction or session resume, if it was left on. |
| **`prd-creator`** skill | Create comprehensive PRDs through conversational discovery. *(by JeredBlu)* |
| **`mcp-evaluator`** skill | Security & privacy evaluation for MCP servers. *(by JeredBlu)* |
| **`agent-skill-evaluator`** skill | Security & safety evaluation for agent skills. *(by JeredBlu)* |

## Using "plan on Fable, code on Opus"

1. Set your session model to **Fable** (`/model` → Fable) — the planning half needs it.
2. Run **`/fable-opus on`** (or `/fable-opus <your task>`), or just say
   *"plan with Fable, code on Opus"* in a message.
3. From then on: Fable plans, decomposes, coordinates, and reviews; every
   **code-writing** slice is delegated to **Opus** subagents. Non-code grunt work
   (scans, logs) may still go to cheaper models.
4. It stays on across auto-compaction/resume until you run **`/fable-opus off`**.

State is tracked per working directory in `~/.claude/fable-opus/` on your own
machine — nothing about your projects is stored in this repo.

## Credits

The `prd-creator`, `mcp-evaluator`, and `agent-skill-evaluator` skills are by
**JeredBlu** (https://github.com/JeredBlu/jeredblu-marketplace) and are included
here for convenience. The `frugal-fable` skill is adapted from BuilderIO's
`efficient-fable` (via JeredBlu), extended with the Fable-plan / Opus-build mode,
the `/fable-opus` command, and the auto-reassert hook.

If you'd rather get the JeredBlu skills from the original source, install them
separately with:

```bash
claude plugin marketplace add JeredBlu/jeredblu-marketplace
claude plugin install jeredblu-tools@jeredblu-marketplace
```

(Do **not** install both `eyal-tools` and `jeredblu-tools` — they'd each provide a
`frugal-fable` skill and collide.)
