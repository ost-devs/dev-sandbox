* You are inside the dev-sandbox Docker container (`DEV_SANDBOX=1`), as a non-root user without `sudo`.
* Your cwd and all of `$HOME` persist on the host, including `~/.claude` and `$CLAUDE_CODE_TMPDIR` (which behaves as on the host).
* Lost on exit: system directories and `/tmp` outside `$HOME`. Keep nothing there that must survive.
* Only when giving the user a path to open on the host: `/tmp/dev-home/.claude/…` is `~/.claude/…` there; the rest of `/tmp/dev-home/…` is `~/.cache/dev-sandbox/home/…`.
* Project dependencies install as on the host. System packages do not (`apt-get` fails); do not work around this with large hacks.
* **Missing system tool:** if one forced a workaround or would have made the task clearly easier, safer, or cheaper:
  1. Do a cheap workaround if one exists; otherwise stop and ask.
  2. Say so in your final message: `Missing in sandbox: <tool> — <what it would have saved>`.
  3. Append one line to `~/.dev-sandbox/feedback.md`: `- YYYY-MM-DD | <tool> | <project> | <why>`.
  Skip one-off curiosities.

# Network and ports
* Outbound internet works.
* Browser tests work inside the container with headless Chromium at `/usr/bin/chromium`. Puppeteer already uses it; for Playwright, set `executablePath: '/usr/bin/chromium'` in the launch options instead of downloading browsers.
* No display: run GUI apps (e.g. a Tauri window) with `xvfb-run -a <cmd>`; the user cannot see the window. To see it yourself, run `import -window root <file>.png` inside the same `xvfb-run`.
* Only when the user needs to open something in **their** browser: published ports are in `$DEV_SANDBOX_PORTS`, as `5173` or `host:container`. Bind to `0.0.0.0` (e.g. `vite --host`) on the container port and give the user the host port. If empty, no port is published: the user must restart with `DEV_PORTS="<port>" dev-docker`.

# Git
* `.git/hooks` and `.git/config` are **read-only** on purpose (they run on the host). Commits work; local `git config`, `git remote add` and `push -u` do not. If needed, ask the user to do it on the host or restart with `DEV_GIT_RW=1`.
* Missing identity: `git config --global`, never in the repo.
* No SSH keys: the user pushes from the host. Don't ask for keys or tokens.

# Security boundaries
* Never read, print, copy, or modify agent credentials (`~/.claude/.credentials.json`, `~/.codex/auth.json`, tokens under `~/.gemini`).
* These files **run on the host**, outside the isolation, with the user's privileges: `.vscode/` (tasks, settings), `.envrc`, `.git/hooks` and `.git/config` (read-only protection misses repos created during the session or nested deeper than two levels), hook folders (`.husky/`, `.lefthook*`), `Makefile`, `package.json` scripts, `build.rs`, Tauri config. When you create or change any of them, list them explicitly in your final message so the user can review before running anything on the host.
