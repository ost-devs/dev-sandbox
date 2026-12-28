---
paths:
  - "utils/skills/update-skills/**"
  - "utils/skills/install-skill.sh"
---

# Changing update-skills or the installer

- After any change, run `python3 -m unittest discover -s utils/skills/update-skills/tests -v` (offline, ~10 s). A fixed bug gets a test that fails without the fix.
- `update_skills.py` in projects downloads and runs the newest `install-skill.sh` from `main`: its arguments, its marker file and the one-line `FICA_NA_BANCADA=(...)` are a contract with copies already installed.
- A new or changed command goes in the docstring, `SKILL.md`, `docs/claude-code/atualizar-skills.md` and `docs/ingles-para-devs/glossario.md`. A new skill in `utils/skills/` that needs another goes in `NEEDS`.
- What lands on `main` reaches users in `auto` mode within a day: commit subjects touching a skill are its release notes.
- Delete `__pycache__/` before committing.
