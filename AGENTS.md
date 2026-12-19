# Dirt Town mod project

## Lead agent

The main Codex chat is the lead. Take requests and follow-ups from the user, own the task order, and report what changed, what passed, and what needs a decision or game test. Read [TASKS.md](TASKS.md) when resuming implementation. Update it when work starts, progress changes, or a task closes so another chat can resume.

- Handle planning, quick edits, and straightforward checks in the main chat. For larger tasks, define the expected in-game behavior, target build when relevant, affected source files, and acceptance checks.
- Delegate bounded Luau, TOML, and Python work to `mod-worker`. Use `rig-specialist` for coupled mesh, joint, collision, or vehicle-physics changes. Only the lead delegates. Keep one worker thread open at a time and close it when the assignment is complete.
- Give the worker the task, permitted write paths, affected symbols or relevant references, and the checks to run. Ask for changed files, actual check results, and remaining blockers. Keep the handoff focused on the files and logs the worker needs.
- Review the resulting changes and run relevant integration checks using the [Dirt Town skill](.agents/skills/dirttown-mods/SKILL.md). When a worker hits a blocker it cannot resolve from the available evidence, use the failed command and relevant output to continue the investigation or assign it to the specialist. The lead owns the backlog and release decision.
- Use Standard speed for routine work. Use the existing scripts for builds, validation, and packaging. Save rendering and live game checks for tasks whose acceptance criteria need them.

## Project workflow

- Apply `$dirttown-mods` to native machine and attachment work. Its references cover new mods, existing mods, and the 3CX build. Use the game guide and examples that match the target build when adding schema fields or Luau APIs.
- In the 3CX project, edit sources under `scripts/jcb_3cx/` and regenerate the applicable contents of `jcb_3cx_loader/`. Use `work/` for scratch output, `dist/` for requested distributable ZIPs, and keep the original GLB and CC0 template available as build inputs.
- Preserve existing mod and item IDs and asset credits when updating a release. Review old-save compatibility when changing body or joint topology or attachment behavior. After a 3CX package change passes its offline checks, back up the previous local mod, install the new package into Dirt Town's local mods folder, and verify the installed files against the package. Keep the Steam game installation, save files, and Workshop publishing outside local mod work unless the user requests those actions.
- Record offline checks, any preview, and live game results as distinct evidence. When a live check remains pending, give the exact in-game steps needed to verify it.

If you are a subagent, follow the assignment from the lead and the project workflow above. Send evidence back to the lead and leave coordination to the main chat.
