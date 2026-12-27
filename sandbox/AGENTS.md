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
* No git credentials here (by design): commit, don't push; the user pushes from the host.
# Network and browser
* Outbound internet works.
* Browser tests work inside the container with headless Chromium at `/usr/bin/chromium`. Puppeteer already uses it; for Playwright, set `executablePath: '/usr/bin/chromium'` in the launch options instead of downloading browsers.
* No display: run GUI apps (e.g. a Tauri window) with `xvfb-run -a <cmd>`; the user cannot see the window. To see it yourself, run `import -window root <file>.png` inside the same `xvfb-run`.
