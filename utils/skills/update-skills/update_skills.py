#!/usr/bin/env python3
"""Install dev-sandbox skills in a project, pinned to a commit, and keep them up to date.

  update_skills.py add NAME... [--mode ask|auto]   install skills (and this one, with its session-start hook)
  update_skills.py status                          what is installed, no network
  update_skills.py check                           what has a new version (exit 1 if any)
  update_skills.py diff NAME                       commits and changes between the installed and the newest version
  update_skills.py update [NAME...] [--force]      install the newest version (default: all but pinned ones)
  update_skills.py skip NAME [COMMIT]              don't offer this version again; the next one is offered
  update_skills.py versions NAME                   every version: commit, date, subject
  update_skills.py pin NAME [COMMIT]               stay on a version (default: the installed one); goes back too
  update_skills.py mode NAME... ask|auto           ask before updating, or update by itself
  update_skills.py remove NAME... [--force]        delete skills; removing update-skills removes the hook
  update_skills.py list                            skills available in the source
  update_skills.py hook                            what the SessionStart hook runs: checks once a day

Works on <repository>/.claude; with --global, on ~/.claude (all projects). The manifest
dev-sandbox-skills.json there says source, branch, hours between checks ("max_age") and, per skill, mode, commit and
file hashes. A version is the last commit that changed what gets installed: a change only to a skill's tests is not
one. Files changed here since the install are never overwritten without --force. Without the script at hand:

  curl -fsSL https://raw.githubusercontent.com/ost-devs/dev-sandbox/main/utils/skills/update-skills/update_skills.py \\
    | python3 - add mirrors
"""
import argparse, contextlib, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time

SOURCE = 'https://github.com/ost-devs/dev-sandbox'
SELF = 'update-skills'
FOLDER = 'utils/skills'
INSTALLER = f'{FOLDER}/install-skill.sh'
NEEDS = {'estudar': 'mirrors', 'montar-consultor': 'mirrors'}
UNTRACKED = {'node_modules', '__pycache__', '.pytest_cache'}
ENV = {**os.environ, 'GIT_TERMINAL_PROMPT': '0'}
WHAT = ('Skills installed from dev-sandbox by the update-skills skill (update_skills.py). mode: "ask" offers new '
        'versions, "auto" installs them, "pin" stays on "commit". "skipped" is a version the user declined.')


def run(*a, check=True, **k):
    r = subprocess.run(a, capture_output=True, text=True, env=ENV, **k)
    if check and r.returncode:
        sys.exit(f'{" ".join(map(str, a[:4]))}: {r.stderr.strip() or r.stdout.strip()}')
    return r


class Kit:
    """The installed side: a .claude folder, its manifest and its settings.json."""

    def __init__(self, everywhere):
        self.everywhere = everywhere
        if everywhere:
            self.base = pathlib.Path.home() / '.claude'
        else:
            r = run('git', 'rev-parse', '--show-toplevel', check=False)
            self.base = (pathlib.Path(r.stdout.strip()) if r.returncode == 0 else pathlib.Path.cwd()) / '.claude'
        self.skills_dir = self.base / 'skills'
        self.manifest = self.base / 'dev-sandbox-skills.json'
        self.settings = self.base / 'settings.json'
        self.data = json.loads(self.manifest.read_text()) if self.manifest.exists() else {
            '_what': WHAT, 'source': SOURCE, 'branch': 'main', 'max_age': 24, 'skills': {}}
        self.skills = self.data['skills']
        for name in self.skills:
            valid(name)
        key = hashlib.sha256(str(self.base.resolve()).encode()).hexdigest()[:16]
        self.stamp = pathlib.Path.home() / '.cache' / 'dev-sandbox-skills' / key   # last check: per machine, not in git

    def save(self):
        self.base.mkdir(parents=True, exist_ok=True)
        self.manifest.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + '\n')

    def entry(self, name):
        return self.skills.get(name) or sys.exit(f'{name} is not in {self.manifest} (install it: add {name})')

    def files(self, name):
        root, out = self.skills_dir / name, {}
        for d, dirs, names in os.walk(root):
            dirs[:] = [x for x in dirs if x not in UNTRACKED]
            for n in names:
                p = pathlib.Path(d, n)
                out[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else ''
        return dict(sorted(out.items()))

    def modified(self, name):
        """Files changed, added or deleted here since the install."""
        old, now = self.skills[name]['files'], self.files(name)
        return sorted(f for f in old.keys() | now.keys() if old.get(f) != now.get(f)) if now else []

    def set_hook(self, on):
        try:
            conf = json.loads(self.settings.read_text()) if self.settings.exists() else {}
        except ValueError as err:
            sys.exit(f'{self.settings}: not valid JSON ({err}); hook not changed')
        ours = lambda h: 'update_skills.py' in h.get('command', '')
        groups = conf.get('hooks', {}).get('SessionStart', [])
        if on == any(ours(h) for g in groups for h in g.get('hooks', [])):
            return
        if on:
            script = f'skills/{SELF}/update_skills.py'
            cmd = (f'python3 "$HOME/.claude/{script}" hook --global' if self.everywhere
                   else f'cd "$CLAUDE_PROJECT_DIR" && python3 .claude/{script} hook')
            conf.setdefault('hooks', {}).setdefault('SessionStart', []).append(
                {'matcher': 'startup', 'hooks': [
                    {'type': 'command', 'command': cmd + ' 2>/dev/null || true', 'timeout': 120}]})
        else:
            for g in groups:
                if any(ours(h) for h in g.get('hooks', [])):
                    g['hooks'] = [h for h in g['hooks'] if not ours(h)]
            conf['hooks']['SessionStart'] = [g for g in groups if g.get('hooks')]
            if not conf['hooks']['SessionStart']:
                del conf['hooks']['SessionStart']
            if not conf['hooks']:
                del conf['hooks']
        self.settings.write_text(json.dumps(conf, indent=2, ensure_ascii=False) + '\n')
        print(f'{"added" if on else "removed"}    session-start hook in {self.settings}')


class Source:
    """The dev-sandbox repository: commits and trees now, file contents only when needed."""

    def __init__(self, data, tmp):
        self.repo, self.tmp = pathlib.Path(tmp) / 'source', pathlib.Path(tmp)
        run('git', 'clone', '-q', '--filter=blob:none', '--no-checkout', '--single-branch',
            '--branch', data['branch'], '--', data['source'], str(self.repo), timeout=100)
        self.installer = self.git('show', f'HEAD:{INSTALLER}')
        m = re.search(r'^FICA_NA_BANCADA=\((.*?)\)', self.installer, re.M)
        self.bench = m.group(1).split() if m else []

    def git(self, *a, check=True):
        return run('git', '-C', str(self.repo), *a, check=check).stdout

    def has(self, commit, name):
        return run('git', '-C', str(self.repo), 'cat-file', '-e', f'{commit}:{FOLDER}/{name}/SKILL.md',
                   check=False).returncode == 0

    def paths(self, name):
        return ['--', f'{FOLDER}/{name}', *[f':(exclude){FOLDER}/{name}/{b}' for b in self.bench]]

    def names(self):
        out = self.git('ls-tree', '-d', '--name-only', 'HEAD', f'{FOLDER}/').split()
        return [n for n in (o.rsplit('/', 1)[1] for o in out) if self.has('HEAD', n)]

    def latest(self, name):
        """Newest version, or None when the source no longer has the skill."""
        return self.git('log', '-1', '--format=%H', 'HEAD', *self.paths(name)).strip() if self.has('HEAD', name) else None

    def commit(self, name, ref):
        c = self.git('rev-parse', '--verify', '-q', '--end-of-options', f'{ref}^{{commit}}', check=False).strip()
        if not c or not self.has(c, name):
            sys.exit(f'{ref}: no version of {name} (see: versions {name})')
        return self.git('log', '-1', '--format=%H', c, *self.paths(name)).strip()

    def new_version(self, name, entry):
        """The commit to offer, or None when what is installed has the same content."""
        new = self.latest(name)
        if not new or new == entry['commit']:
            return None
        same = run('git', '-C', str(self.repo), 'diff', '--quiet', entry['commit'], new, *self.paths(name), check=False)
        return None if same.returncode == 0 else new

    def log(self, name, old, new):
        out = run('git', '-C', str(self.repo), 'log', '--format=%h %as %s', f'{old}..{new}', *self.paths(name), check=False)
        return out.stdout.strip() if out.returncode == 0 else f'(installed commit {old[:7]} is no longer in the source)'

    def extract(self, name, commit):
        """A folder shaped like utils/skills/: the skill at commit beside today's installer."""
        out = self.tmp / f'{name}-{commit[:12]}'
        if not out.exists():
            out.mkdir()
            tar = out / 'x.tar'
            self.git('archive', '-o', str(tar), commit, f'{FOLDER}/{name}')
            run('tar', '-xf', str(tar), '-C', str(out))
            tar.unlink()
            (out / INSTALLER).write_text(self.installer)
        return out / FOLDER


@contextlib.contextmanager
def source(kit):
    with tempfile.TemporaryDirectory() as tmp:
        yield Source(kit.data, tmp)


def valid(name):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', name):
        sys.exit(f'invalid skill name: {name!r}')
    return name


def install(kit, src, name, commit, mode):
    folder = src.extract(name, commit)
    kit.skills_dir.mkdir(parents=True, exist_ok=True)
    r = run('bash', str(folder / 'install-skill.sh'), name, str(kit.skills_dir), check=False, input='s\n')
    if r.returncode:
        sys.exit(f'{name}: install failed, nothing changed\n{r.stdout}{r.stderr}')
    kit.skills[name] = {'mode': mode, 'commit': commit, 'files': kit.files(name)}
    kit.save()
    return r.stderr.strip()   # the installer's warnings (no npm)


def published(kit, src, name):
    """A copy made by hand, equal to some version of the source: safe to take over. Compares blob ids, so no
    file is downloaded."""
    dst, prefix = kit.skills_dir / name, f'{FOLDER}/{name}/'
    mine = {(f, src.git('hash-object', '--no-filters', str(dst / f)).strip()) for f in kit.files(name) if f != '.gitignore'}
    for c in src.git('log', '--format=%H', 'HEAD', *src.paths(name)).split():
        lines = src.git('ls-tree', '-r', c, prefix).splitlines()
        if mine <= {(path.removeprefix(prefix), meta.split()[2]) for meta, path in (l.split('\t') for l in lines)}:
            return True
    return False


def add(kit, names, mode, force, hook):
    with source(kit) as src:
        wanted = []
        for n in names:
            need = NEEDS.get(valid(n))
            if need and need not in names and not any(
                    (d / need).exists() for d in (kit.skills_dir, pathlib.Path.home() / '.claude' / 'skills')):
                wanted.append(need)
                print(f'note     {n} uses {need}: installing it too')
            wanted.append(n)
        if SELF not in kit.skills:
            wanted.append(SELF)
        wanted = list(dict.fromkeys(wanted))
        new = {}
        for n in wanted:   # all checks before the first change
            new[n] = src.latest(n) or sys.exit(f'{n}: not in the source. Available: {", ".join(src.names())}')
            dst = kit.skills_dir / n
            if n in kit.skills or not (dst.exists() or dst.is_symlink()):
                continue
            if dst.is_symlink():
                sys.exit(f'{dst} is a link; nothing changed')
            if not (force or (dst / '.instalada-por-install-skill').exists() or published(kit, src, n)):
                sys.exit(f'{dst} exists and is no version of the source; nothing changed (--force replaces it)')
        for n in wanted:
            if n in kit.skills:
                print(f'ok       {n} already installed (update {n} to update it)')
                continue
            warn = install(kit, src, n, new[n], mode)
            print(f'added    {n} {new[n][:7]} ({mode})' + (f'\n{warn}' if warn else ''))
    if hook:
        kit.set_hook(True)
    touch(kit)
    if not kit.everywhere:
        print(f'  (commit {kit.base.name}/)')


def update(kit, names, force):
    failed = 0
    with source(kit) as src:
        for n in names or list(kit.skills):
            e = kit.entry(n)
            if e['mode'] == 'pin':
                print(f'pinned   {n} {e["commit"][:7]} (mode {n} ask, to update it again)')
                continue
            if not src.has('HEAD', n):
                print(f'gone     {n} is no longer in the source; the installed copy stays')
                continue
            new = src.new_version(n, e)
            present = (kit.skills_dir / n).exists()
            if not new and present and not (force and kit.modified(n)):
                print(f'ok       {n} {e["commit"][:7]}')
                continue
            changed = kit.modified(n)
            if changed and not force:
                print(f'kept     {n}: changed here ({", ".join(changed)}); --force replaces it')
                failed = 1
                continue
            old, new = e['commit'], new or e['commit']
            warn = install(kit, src, n, new, e['mode'])
            print(f'updated  {n} {old[:7]} -> {new[:7]}' + (f'\n{warn}' if warn else ''))
    return failed


def check(kit):
    found = 0
    with source(kit) as src:
        for n, e in kit.skills.items():
            new = src.new_version(n, e)
            state = 'gone' if not src.has('HEAD', n) else 'new' if new else 'ok'
            note = ' (pinned)' if e['mode'] == 'pin' else ' (skipped)' if new and e.get('skipped') == new else ''
            print(f'{state:8} {n} {e["commit"][:7]}' + (f' -> {new[:7]}' if new else '') + note)
            if new:
                print('  ' + src.log(n, e['commit'], new).replace('\n', '\n  '))
                found |= not note
    touch(kit)
    return int(found)


def touch(kit):
    kit.stamp.parent.mkdir(parents=True, exist_ok=True)
    kit.stamp.touch()


def hook(kit):
    """Silent unless there is something to say. JSON for Claude Code: systemMessage is shown to the user,
    additionalContext goes to Claude."""
    if not kit.skills or kit.stamp.exists() and time.time() - kit.stamp.stat().st_mtime < kit.data['max_age'] * 3600:
        return
    user, claude, updated = [], [], False
    script = f'python3 "{kit.skills_dir / SELF / "update_skills.py"}"'
    flag = ' --global' if kit.everywhere else ''
    with source(kit) as src:
        for n, e in list(kit.skills.items()):
            new = None if e['mode'] == 'pin' else src.new_version(n, e)
            if not new or e.get('skipped') == new:
                continue
            log, changed = src.log(n, e['commit'], new), kit.modified(n)
            if e['mode'] == 'auto' and not changed:
                old = e['commit']
                install(kit, src, n, new, 'auto')
                updated = True
                user.append(f'{n} atualizada ({old[:7]} → {new[:7]})')
                claude.append(f'{n} was updated automatically, {old[:7]} -> {new[:7]}:\n{log}')
                continue
            user.append(f'{n} tem versão nova ({new[:7]})')
            claude.append(f'{n} has a new version, {new}:\n{log}' + (
                f'\nChanged in this project, an update would replace: {", ".join(changed)}' if changed else ''))
    touch(kit)
    if not user:
        return
    context = 'Skills installed from dev-sandbox:\n\n' + '\n\n'.join(claude)
    if any('has a new version' in c for c in claude):
        context += (f'\n\nAt the end of your first reply, say in a line or two what changes in each new version and ask '
                    f'whether to update, see the diff, or skip it. Update nothing before the answer. Commands: '
                    f'{script} diff|update <name>{flag}; {script} skip <name> <commit>{flag}. The {SELF} skill has the rest.')
    out = {'systemMessage': 'Skills do dev-sandbox: ' + '; '.join(user),
           'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': context}}
    if updated:
        out['hookSpecificOutput']['reloadSkills'] = True
    print(json.dumps(out, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('command', choices=['add', 'status', 'check', 'diff', 'update', 'skip', 'versions', 'pin', 'mode',
                                       'remove', 'list', 'hook'])
    p.add_argument('args', nargs='*')
    p.add_argument('--global', dest='everywhere', action='store_true', help='~/.claude instead of this repository')
    p.add_argument('--mode', choices=['ask', 'auto'], default='ask', help='with add')
    p.add_argument('--force', action='store_true', help='replace or delete files changed here')
    p.add_argument('--no-hook', action='store_true', help='with add: leave settings.json alone')
    p.add_argument('--source', help='with add or list: another repository (a fork, a local clone)')
    p.add_argument('--branch', help='with add or list: follow another branch')
    a = p.parse_args()
    kit, args = Kit(a.everywhere), a.args
    if a.command in ('add', 'list'):
        for k in ('source', 'branch'):
            if getattr(a, k):
                kit.data[k] = getattr(a, k)
    elif a.source or a.branch:
        sys.exit('--source and --branch go with add or list')
    if a.command in ('add', 'diff', 'skip', 'versions', 'pin', 'mode', 'remove') and not args:
        sys.exit(f'{a.command}: name a skill')

    if a.command == 'add':
        return add(kit, args, a.mode, a.force, not a.no_hook)
    if a.command == 'update':
        return update(kit, args, a.force)
    if a.command == 'check':
        return check(kit)
    if a.command == 'hook':
        return hook(kit)
    if a.command == 'list':
        with source(kit) as src:
            for n in src.names():
                print(f'{"installed" if n in kit.skills else "available"} {n}')
        return
    if a.command == 'status':
        when = time.strftime('%Y-%m-%d %H:%M', time.localtime(kit.stamp.stat().st_mtime)) if kit.stamp.exists() else 'never'
        print(f'{kit.manifest}: {len(kit.skills)} skill(s), last check {when}')
        for n, e in kit.skills.items():
            state = 'missing' if not (kit.skills_dir / n).exists() else 'changed here' if kit.modified(n) else 'ok'
            print(f'{e["mode"]:5} {n} {e["commit"][:7]} {state}')
        return
    if a.command == 'mode':
        if len(args) < 2 or args[-1] not in ('ask', 'auto'):
            sys.exit('mode NAME... ask|auto')
        for n in args[:-1]:
            kit.entry(n)['mode'] = args[-1]
            print(f'{args[-1]:8} {n}')
        return kit.save()
    if a.command == 'remove':
        for n in args:
            kit.entry(n)
            if kit.modified(n) and not a.force:
                sys.exit(f'{n}: changed here ({", ".join(kit.modified(n))}); --force deletes it')
            if n == SELF:
                kit.set_hook(False)
            shutil.rmtree(kit.skills_dir / n, ignore_errors=True)
            del kit.skills[n]
            kit.save()
            print(f'removed  {n}')
        if not kit.skills:
            kit.manifest.unlink()
        return

    name, ref = args[0], args[1] if len(args) > 1 else None
    e = kit.entry(name)
    if a.command == 'pin' and not ref:
        e['mode'] = 'pin'
        kit.save()
        print(f'pinned   {name} {e["commit"][:7]}')
        return
    with source(kit) as src:
        if a.command == 'versions':
            for line in src.git('log', '--format=%H %as %s', 'HEAD', *src.paths(name)).splitlines():
                c, rest = line.split(' ', 1)
                print(f'{"*" if c == e["commit"] else " "} {c[:7]} {rest}')
        elif a.command == 'pin':
            if kit.modified(name) and not a.force:
                sys.exit(f'{name}: changed here ({", ".join(kit.modified(name))}); --force replaces it')
            commit = src.commit(name, ref)
            install(kit, src, name, commit, 'pin')
            print(f'pinned   {name} {commit[:7]}')
        elif a.command == 'skip':
            e['skipped'] = src.commit(name, ref) if ref else src.latest(name)
            kit.save()
            print(f'skipped  {name} {e["skipped"][:7]} (the next version is offered)')
        elif a.command == 'diff':
            new = src.new_version(name, e)
            if not new:
                print(f'ok       {name} {e["commit"][:7]} is the newest version')
                return
            print(src.log(name, e['commit'], new) + '\n')
            print(src.git('diff', '--stat', '--patch', e['commit'], new, *src.paths(name)))


if __name__ == '__main__':
    sys.exit(main())
