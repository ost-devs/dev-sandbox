---
name: dev-sandbox
description: Working map of the dev-sandbox repo (Docker sandbox for AI coding agents, plus Claude Code skills and guides for any project) - how dev-docker, the Dockerfile and the mounts fit, the non-obvious decisions behind them, and where each topic lives. Use before answering how dev-sandbox works, judging a change to it, or answering Claude Code questions in this repo.
---

# dev-sandbox: working map

Facts that cost reading time to rebuild. Details live in the files linked; read
them before quoting specifics. Current version and test status: top section of
`CHANGELOG.md`.

## Purpose
Run Claude Code, Codex and agy (Antigravity CLI) in Docker, isolated from the
host, with project files owned by the host user. Audience: Brazilian devs,
including beginners. The image is complete on purpose (6-8 GB): a missing tool
costs more (silent workarounds, tokens, errors) than disk
(`docs/guias/filosofia-da-imagem.md`).

## How it works
- `dev-docker` (bash, runs on the HOST, symlinked from `~/.local/bin`):
  1. Parses `--nome NOME`, `--atalho NOME [path]` (writes `~/.local/bin/dev-docker-NOME` plus symlink `dd-NOME`, skipped if a foreign `dd-NOME` exists; no bare `dd` alias, it would shadow coreutils `dd`), `--atalhos`; `--pasta X[:rw] ...` (takes every value up to the next option; a second positional path is an error, it would silently replace the shortcut's project; X with `/`, `.` or `~` is a path, else an alias saved per `--nome` in `~/.config/dev-sandbox/pastas/NOME` as `alias<TAB>path<TAB>ro|rw`), `--guardar-pasta`, `--esquecer-pasta`, `--pastas`. Shortcuts stay project-only on purpose: extras are opt-in per run (user's choice).
  2. Mount path = host path. `/workspace` for system dirs and for `/` or `$HOME` (asks `sim` first). `/NOME` with `--nome`.
  3. Unless `DEV_GIT_RW=1`: `.git/hooks` and `.git/config` bind-mounted read-only for repos up to 2 levels below the mount, plus their submodules (`.git/modules/*`). Same for `:rw` extra folders; read-only extras need none.
  3b. Extra folders at `/pastas/<alias or basename>`, read-only by default; refuses `/`, `$HOME` and its ancestors, commas, two extras on one destination, and a project mounted at `/pastas`.
  4. `DEV_PORTS="5173 8090:8080"` → `-p 127.0.0.1:host:container`. None by default.
  5. `sudo docker run -it --rm --cap-drop ALL --security-opt no-new-privileges --user UID:GID`.
  6. On exit: lists host-run files changed during the session (ctime vs a marker) in the project and in `:rw` extras, keeps the container's exit code.
- Mounts, outer before inner (order matters): project → `~/.cache/dev-sandbox/home` as `$HOME=/tmp/dev-home` → real host `~/.gemini`, `~/.claude`, `~/.codex` over it → `~/.cache/dev-sandbox/cargo` as `/usr/local/cargo/registry`.
- Env set by the script: `HOME`, `DEV_SANDBOX=1`, `DEV_SANDBOX_NAME`, `DEV_SANDBOX_PORTS`, `CLAUDE_CODE_TMPDIR=/tmp/dev-home/.cache/claude-tmp`.
- `Dockerfile`: debian trixie-slim; apt tools; uv; Node 24 (the cloud image had 22 in 2026-11) + pnpm/yarn/typescript/tsx; Rust stable + llvm-tools, prebuilt `cargo llvm-cov`/`cargo mutants` (`/usr/local/cargo` world-writable); Chromium (`--no-sandbox` via `/etc/chromium.d`) + Tauri v2 libs + `xvfb-run` (virtual display); optional `WITH_GO`/`WITH_JAVA`/`WITH_RUST_NIGHTLY` (nightly + llvm-tools, miri, rust-src); gitignored `local/extra.sh` run as root before the agents layer (personal tools, same lines as the cloud setup field); agents in the last layers (`AGENTS_REFRESH` rebuilds only them while the build cache exists; verify with `which claude`, not the build log); `DISABLE_AUTOUPDATER=1`; `chmod 755 /root` + `a+rX /root/.local` (agents installed as root, run as the host UID); `HOME=/tmp/dev-home` (1777).
- Agent instructions: `sandbox/AGENTS.md` → `/etc/claude-code/CLAUDE.md` (Claude loads it by itself, proven) and `/etc/dev-sandbox/AGENTS.md` (Codex/agy need one conditional line in their host global file, see README). `sandbox/AGENTS-completo.md` is a reference copy, not in the image. `sandbox/managed-settings.json` → `/etc/claude-code/` (deny Read/Edit on agent credentials).

## Decisions that look wrong but are not
| Decision | Reason | Where |
|---|---|---|
| `$HOME/.local/bin`, if on `PATH`, goes last | `$HOME` persists and is agent-writable: first, a stale `claude` there hides the image's and survives rebuilds | `docs/aprendizados/2026-10-claude-autoupdate-orfao.md` |
| `--user UID:GID` | Core fix: bind mounts keep UIDs, root-owned files break host tools | `DOCUMENTACAO.md#o-problema-de-fundo-bind-mount-e-uid` |
| No `docker` group, `sudo` every time | The group is passwordless root | `DOCUMENTACAO.md#por-que-nao-usar-o-grupo-docker` |
| Project at its host path | Claude keys memory/`--resume` by path; v0.1 `/workspace` mixed all projects | `docs/aprendizados/2026-10-memoria-misturada-entre-projetos.md` |
| Whole `$HOME` persisted | New tools persist without listing them; cost: poisoned cache survives | `DOCUMENTACAO.md#por-que-a-home-inteira-e-montada` |
| `~/.claude.json` not shared with host | Single-file bind mounts break on atomic rewrite | `docs/claude-code/sessoes-e-persistencia.md` |
| `DEV_CLAUDE_PROFILE=<n>` sets `CLAUDE_CONFIG_DIR` to `~/.claude/dev-sandbox-profiles/<n>/`: own `.credentials.json`, `.claude.json`, backups, usage stats, daemon/jobs; every other `~/.claude` entry is a relative link, refreshed at each start | User wants only the account to change: same conversations and memories, `--continue` across accounts (transcripts record `accountUuid`; resuming in the other account prompts "session belongs to another account" → copy and continue works; "change login" would rebind the profile). A first version with a whole separate `~/.claude-<n>` was rejected for that. Write passes through dir links (tested 2.1.339). `paralelo` script = `DEV_CLAUDE_PROFILE=paralelo exec "$@"`. Same `CLAUDE_CONFIG_DIR` fix for the default profile is a recorded future option, not adopted | `docs/aprendizados/2026-12-claude-json-fora-da-pasta-claude.md` |
| Auto-update off | Updates went to `$HOME` and were never used | `docs/aprendizados/2026-10-claude-autoupdate-orfao.md` |
| No ports by default, `127.0.0.1` only | Conflicts (Syncthing) and one container at a time | `docs/aprendizados/2026-10-portas-fixas.md` |
| Separate cargo registry; `cargo install` binaries are lost | Toolchain mismatch with host cache; only `registry` is mounted | `DOCUMENTACAO.md#por-que-o-cache-do-cargo-fica-separado` |
| No `CARGO_INSTALL_ROOT` in `$HOME`; no personal branch for tools | Tools must be written down (`Dockerfile` for all, `local/extra.sh` for one person) so rebuilds and the cloud get them; persisted binaries diverge from the cloud and go stale | `DOCUMENTACAO.md#o-que-morre-a-cada-sessao-e-o-que-persiste`, `docs/guias/filosofia-da-imagem.md` |
| Cloud env vars: only `GIT_AUTHOR_*` | The cloud proxy signs as Claude; a changed committer loses GitHub's Verified | `docs/guias/nuvem.md` |
| Playwright needs `executablePath` | It reads no env var for the browser | `docs/aprendizados/2026-10-playwright-ignora-chromium-da-imagem.md` |
| `/etc/chromium.d/no-sandbox` adds `--no-sandbox` | Chromium's own sandbox can't start: Docker blocks userns and `no-new-privileges` voids the setuid helper; the container is the isolation. Without it Puppeteer fails (Playwright adds the flag itself) | `docs/aprendizados/2026-11-puppeteer-sem-sandbox-do-chromium.md` |
| Security by mechanism, not prose | Instructions are not locks; mounts, deny rules and the exit report are | `docs/guias/seguranca.md`, `docs/claude-code/instrucao-ou-mecanismo.md` |
| Container-only facts (e.g. host path translation) go in `sandbox/AGENTS.md`, not `~/.claude/rules` | Host `~/.claude` is mounted in, so its rules also load in host sessions, where they are wrong | `docs/claude-code/instrucao-ou-mecanismo.md` |
| `/consolidar` stays a project skill; no generic personal one | Its value is routing to the consultant's pieces, which exist only where `/montar-consultor` ran; elsewhere auto memory already covers it. A personal skill would also shadow the project one (personal > project) | this table |
| Scratchpad not mounted at its host path | Only fixes displayed temp paths; plans live in `~/.claude/plans`, so the path line is still needed | this table |

## Known open gaps
Credentials readable by a script that opens files itself (deny covers `cat`/`head`/`sed`, not `python`); outbound internet; repos deeper than 2
levels or created in-session get only the exit warning; nested sandboxes
(`/sandbox`, agy nsjail) untested inside Docker. Full list: `docs/guias/seguranca.md`.

## Where each topic lives
| Topic | File |
|---|---|
| Install, daily use, quick table | `README.md` |
| Why each script/Dockerfile line exists, troubleshooting | `DOCUMENTACAO.md` |
| Bridges still open, host-run files | `docs/guias/seguranca.md` |
| Ports, Tauri, parallel sessions, worktrees | `docs/guias/portas-e-sessoes-paralelas.md` |
| Updating agents, image, host | `docs/guias/atualizacao.md` |
| Branch workflow (`claude` by default, when to split) | `docs/guias/branches.md` |
| Image size, disk, Timeshift | `docs/guias/filosofia-da-imagem.md` |
| Backup of `~/.claude` without leaking secrets | `docs/guias/backup-e-git.md` |
| Claude Code behavior (memory, sessions, context, cache, subagents, model) | `docs/claude-code/README.md` (index) |
| Official Claude Code and Claude API docs (pricing, caching, models), local and read-only (not in git: the license isn't open) | `mirrors/claude-code-docs/`, `mirrors/claude-api-docs/` (`mirrors/mirrors.json`; refetch with `python3 utils/skills/mirrors/fetch_mirrors.py`) |
| Real problems and their causes | `docs/aprendizados/README.md` (index) |
| Shareable skills/agents not tied to dev-sandbox (`montar-consultor`, `mirrors`, `estudar`, `share-memories`, `token-economy`, `update-skills`; what `estudar` learned: `docs/claude-code/estudar-calibracao.md`; how `token-economy` was tested, evals in its folder: `docs/claude-code/economia-de-tokens-o-experimento.md`; rules for writing any SKILL.md: `.claude/rules/skills.md`). "Not tied" means no examples that only make sense inside this repo, not a ban on dev-sandbox examples | `utils/` (index: `utils/README.md`; skills: `utils/skills/README.md`). Each `utils/skills/<name>/` is the workbench; `utils/skills/install-skill.sh <name> [dir]` ships only what Claude uses (drops tests, evals, benchmarks, README; runs `npm ci` if `package.json`). Guides install through it, never `cp -r`. `update-skills` (curl one-liner, no clone) installs into a project from `main`, reusing the newest `install-skill.sh`, with a versioned manifest and a daily `SessionStart` hook; chosen over a plugin because plugins auto-update per marketplace, with no diff-and-ask, and rename skills to `plugin:skill` (`docs/claude-code/atualizar-skills.md`) |
| English names of skills and commands, for readers who don't read English | `docs/ingles-para-devs/` |
| Cloud option (claude.ai/code VM, no Docker): `nuvem/setup.sh` installs only what the cloud image lacks and writes `/root/.claude/CLAUDE.md` (the cloud's `sandbox/AGENTS.md`); optional nightly via `| WITH_RUST_NIGHTLY=1 bash` (cloud ships stable only); no browser download, the image ships Playwright + Chrome | `docs/guias/nuvem.md`, `docs/aprendizados/2026-11-nuvem-ja-traz-o-navegador.md` |
| Missing tools reported by agents | host `~/.cache/dev-sandbox/home/.dev-sandbox/feedback.md` |

## Claude Code questions
1. Find the guide in `docs/claude-code/README.md` and read it. Those guides were verified against the official docs (stamp at the bottom of each).
2. Not covered, or possibly outdated:
   - one narrow fact (a setting, a hook field): grep `mirrors/claude-code-docs/en/` yourself and read only the matching lines (`sed -n`); never Read a whole page (they exceed 100k characters). The maintainer prefers this for quick lookups (2026-10-28).
   - a broad or multi-page question: delegate to `claude-code-pesquisador`, which does the same and keeps the pages out of this conversation.
3. Sandbox-specific: the built-in Explore and Plan agents get no CLAUDE.md, so they don't know the container rules; `/etc/claude-code/CLAUDE.md` can't be excluded per project; instruction edits apply only to the next session (and to the image only after a rebuild).
