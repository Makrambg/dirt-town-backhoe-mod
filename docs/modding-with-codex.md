# Build Dirt Town mods with Codex

Open a **new local Codex chat** at this repository root. Codex loads the project configuration in trusted projects. The lead is the main chat and defaults to GPT-6.2 Sol at medium effort and Standard speed. Check the composer if your app has a different saved model or speed. [Codex configuration](https://learn.chatgpt.com/docs/config-file/config-basic) · [Codex speed modes](https://learn.chatgpt.com/docs/agent-configuration/speed)

Give the lead a task and the behavior you want to see. For example:

> Use $dirttown-mods. Plan and implement a new front shovel for the 3CX. Keep the current shovel available. Target the same game build as the existing mod. Build a local package, run the applicable checks, and give me the in-game attach, dig, and dump steps.

The lead plans and checks the result. It can do small work itself, delegate a narrowly scoped change to `mod-worker` (GPT-6 Luna), or use `rig-specialist` (GPT-6.2 Sol) for harder mesh, linkage, or physics work. The project allows one open worker thread at a time. Review usage after a few real tasks in **Settings → Usage**. [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [Usage and reset times](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)

- [AGENTS.md](../AGENTS.md) describes the lead's workflow and the repository rules.
- [TASKS.md](../TASKS.md) records the next task and evidence from completed work.
- [Dirt Town modding skill](../.agents/skills/dirttown-mods/SKILL.md) routes agents to the native mod guide or the existing 3CX pipeline.
- [3CX runbook](../scripts/jcb_3cx/README.md) contains the detailed rebuild commands and the in-game checklist.
