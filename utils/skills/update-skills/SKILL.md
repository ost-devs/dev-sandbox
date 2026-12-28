---
name: update-skills
description: Installs the dev-sandbox skills (mirrors, share-memories, token-economy, estudar, montar-consultor) in a project or for all projects, each on a recorded version, and updates them - asking first or by itself - with diff, skip, pin and rollback. Use when a session-start hook reports a new version of an installed skill, or when the user wants to install, update, compare, pin, roll back or remove one of these skills, or change how they update.
argument-hint: "[add <skill>... | check | diff <skill> | update [<skill>...] | skip <skill> | versions <skill> | pin <skill> [commit] | mode <skill>... ask|auto | remove <skill>...]"
allowed-tools: Bash(python3 *update_skills.py*)
---

# Update skills

Run `python3 "${CLAUDE_SKILL_DIR}/update_skills.py" <command>` from inside the repository. Add `--global` for the skills in `~/.claude` (all projects); when this skill itself runs from there, that is usually what the user means.

```
add NAME... [--mode ask|auto]    install (default mode: ask); also this skill and its session-start hook
status                           installed skills, mode, version, changed here or not (no network)
check                            new versions, with their commits
diff NAME                        commits and full diff from the installed to the newest version
update [NAME...] [--force]       install the newest version
skip NAME [COMMIT]               decline a version; the next one is offered
versions NAME                    every version (commit, date, subject); * marks the installed one
pin NAME [COMMIT]                stay on the installed version, or go back to COMMIT and stay
mode NAME... ask|auto            also takes a skill out of pin
remove NAME... [--force]         removing update-skills removes the hook
list                             skills the source offers
```

## New version reported by the hook
- Summarize what changes for the user, from `diff`, not from the commit subjects alone; then ask: update, see the diff, or skip. Asked for the diff, show the relevant hunks.
- Update only after a yes. On a no, run `skip` with the commit the hook gave: the same version is not offered again.
- "Always update this one" is `mode NAME auto`; "I don't want this change" on an installed version is `versions`, then `pin NAME <commit>`.

## Facts
- The manifest `.claude/dev-sandbox-skills.json` holds source, branch, `max_age` (hours between checks, 24) and each skill's mode and commit. It is versioned with the skills: after a change, tell the user to commit `.claude/`.
- `kept` means files were changed here. Show what the user would lose before proposing `--force`.
- The hook fails silently (no network); `status` shows the last successful check, `check` runs one now.
- An updated skill applies to its next invocation; text already loaded in this conversation stays old.
