"""Offline tests for update_skills.py, run as the CLI it is, against a local git repository that stands in for
dev-sandbox (with the real install-skill.sh).

  python3 -m unittest discover -s utils/skills/update-skills/tests -v
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, unittest

SKILL = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = SKILL / 'update_skills.py'


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.env = {**os.environ, 'HOME': str(self.tmp / 'home'), 'GIT_CONFIG_GLOBAL': '/dev/null',
                    'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t',
                    'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
        self.src, self.proj = self.tmp / 'src', self.tmp / 'proj'
        for d in (self.src, self.proj, self.tmp / 'home'):
            d.mkdir()
        for d in (self.src, self.proj):
            self.git('init', '-q', '-b', 'main', cwd=d)
        self.git('config', 'uploadpack.allowFilter', 'true')
        self.git('config', 'uploadpack.allowAnySHA1InWant', 'true')
        self.v1 = self.commit({'install-skill.sh': (SKILL.parent / 'install-skill.sh').read_text(),
                               'update-skills/SKILL.md': 'updater', 'update-skills/update_skills.py': SCRIPT.read_text(),
                               'mirrors/SKILL.md': 'one', 'mirrors/tests/t.py': 'x', 'mirrors/README.md': 'h',
                               'estudar/SKILL.md': 'study'}, 'first')

    def git(self, *a, cwd=None):
        return subprocess.run(['git', *a], cwd=cwd or self.src, check=True, capture_output=True, text=True,
                              env=self.env).stdout.strip()

    def commit(self, files, msg):
        for n, text in files.items():
            p = self.src / 'utils/skills' / n
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        self.git('add', '-A')
        self.git('commit', '-qm', msg)
        return self.git('rev-parse', 'HEAD')

    def kit(self, *a, code=0, stdin=None):
        cmd = [sys.executable, '-' if stdin else str(SCRIPT), *a]
        r = subprocess.run(cmd, cwd=self.proj, capture_output=True, text=True, env=self.env, input=stdin)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def add(self, *a, **k):
        return self.kit('add', *a, '--source', f'file://{self.src}', **k)

    def installed(self, name='mirrors'):
        return (self.proj / '.claude/skills' / name / 'SKILL.md').read_text()

    def entry(self, name='mirrors'):
        return json.loads((self.proj / '.claude/dev-sandbox-skills.json').read_text())['skills'][name]

    def hook(self):
        """The hook as a new day: the last check is forgotten."""
        shutil.rmtree(self.tmp / 'home/.cache', ignore_errors=True)
        out = self.kit('hook')
        return json.loads(out) if out else None

    def test_add_from_stdin(self):
        self.add('mirrors', stdin=SCRIPT.read_text())   # curl ... | python3 - add mirrors
        self.assertEqual(self.installed(), 'one')
        self.assertEqual(self.entry()['commit'], self.v1)
        self.assertFalse((self.proj / '.claude/skills/mirrors/tests').exists())
        self.assertTrue((self.proj / '.claude/skills/update-skills/update_skills.py').exists())
        self.assertIn('already installed', self.add('mirrors'))
        settings = json.loads((self.proj / '.claude/settings.json').read_text())
        self.assertEqual(len(settings['hooks']['SessionStart']), 1)
        self.kit('status')

    def test_hook_command_runs_as_written(self):
        self.add('mirrors')
        self.commit({'mirrors/SKILL.md': 'two'}, 'second')
        shutil.rmtree(self.tmp / 'home/.cache')
        cmd = json.loads((self.proj / '.claude/settings.json').read_text())['hooks']['SessionStart'][0]['hooks'][0]['command']
        r = subprocess.run(['sh', '-c', cmd], cwd='/', capture_output=True, text=True,
                           env={**self.env, 'CLAUDE_PROJECT_DIR': str(self.proj)})
        self.assertIn('mirrors', json.loads(r.stdout)['systemMessage'])

    def test_ask_offers_and_skip_silences_that_version(self):
        self.add('mirrors')
        self.assertIsNone(self.hook())
        v2 = self.commit({'mirrors/SKILL.md': 'two'}, 'second')
        out = self.hook()
        self.assertIn(v2, out['hookSpecificOutput']['additionalContext'])
        self.assertIn('second', out['hookSpecificOutput']['additionalContext'])
        self.assertEqual(self.installed(), 'one')
        self.assertEqual(self.kit('hook'), '')   # checked less than 24 h ago
        self.assertIn('+two', self.kit('diff', 'mirrors'))
        self.kit('check', code=1)
        self.kit('skip', 'mirrors', v2)
        self.assertIsNone(self.hook())
        self.kit('check')
        self.commit({'mirrors/SKILL.md': 'three'}, 'third')
        self.assertIsNotNone(self.hook())
        self.kit('update')
        self.assertEqual(self.installed(), 'three')
        self.assertNotIn('skipped', self.entry())

    def test_auto_updates_and_reloads(self):
        self.add('mirrors', '--mode', 'auto')
        v2 = self.commit({'mirrors/SKILL.md': 'two'}, 'second')
        out = self.hook()['hookSpecificOutput']
        self.assertTrue(out['reloadSkills'])
        self.assertNotIn('ask', out['additionalContext'])
        self.assertEqual((self.installed(), self.entry()['commit'], self.entry()['mode']), ('two', v2, 'auto'))

    def test_bench_only_change_is_not_a_version(self):
        self.add('mirrors')
        self.commit({'mirrors/tests/t.py': 'y', 'mirrors/README.md': 'z'}, 'tests')
        self.assertIsNone(self.hook())

    def test_local_changes_survive(self):
        self.add('mirrors', '--mode', 'auto')
        mine = self.proj / '.claude/skills/mirrors'
        (mine / 'SKILL.md').write_text('mine')
        (mine / 'extra.md').write_text('note')
        (mine / '__pycache__').mkdir()
        (mine / '__pycache__/x.pyc').write_text('')
        self.commit({'mirrors/SKILL.md': 'two'}, 'second')
        self.assertIn('SKILL.md, extra.md', self.hook()['hookSpecificOutput']['additionalContext'])
        out = self.kit('update', 'mirrors', code=1)
        self.assertIn('SKILL.md, extra.md)', out)
        self.kit('pin', 'mirrors', self.v1, code=1)
        self.kit('remove', 'mirrors', code=1)
        self.assertEqual(self.installed(), 'mine')
        self.kit('update', 'mirrors', '--force')
        self.assertEqual(self.installed(), 'two')

    def test_rollback_pins(self):
        self.add('mirrors')
        self.commit({'mirrors/SKILL.md': 'two'}, 'second')
        self.kit('update')
        self.assertIn(f'  {self.v1[:7]}', self.kit('versions', 'mirrors'))
        self.kit('pin', 'mirrors', self.v1[:7])
        self.assertEqual(self.installed(), 'one')
        self.assertIsNone(self.hook())
        self.assertIn('pinned', self.kit('update'))
        self.kit('mode', 'mirrors', 'ask')
        self.assertIsNotNone(self.hook())
        self.kit('pin', 'mirrors', 'nope', code=1)

    def test_existing_copy(self):
        d = self.proj / '.claude/skills/mirrors'
        d.mkdir(parents=True)
        (d / 'SKILL.md').write_text('someone else')
        self.assertIn('nothing changed', self.add('mirrors', code=1))
        self.assertFalse((self.proj / '.claude/dev-sandbox-skills.json').exists())
        (d / 'SKILL.md').write_text('one')   # copied by hand, from a version that is no longer the newest
        self.commit({'mirrors/SKILL.md': 'two'}, 'second')
        self.add('mirrors')
        self.assertEqual(self.installed(), 'two')

    def test_dependency_and_missing_folder(self):
        self.add('estudar')
        self.assertEqual(self.installed('mirrors'), 'one')
        shutil.rmtree(self.proj / '.claude/skills/mirrors')
        self.kit('update')
        self.assertEqual(self.installed('mirrors'), 'one')

    def test_remove_keeps_other_settings(self):
        (self.proj / '.claude').mkdir()
        other = {'permissions': {'deny': ['x']}, 'hooks': {'SessionStart': [{'hooks': [{'type': 'command', 'command': 'y'}]}]}}
        f = self.proj / '.claude/settings.json'
        f.write_text(json.dumps(other))
        self.add('mirrors')
        self.assertNotEqual(json.loads(f.read_text()), other)
        self.kit('remove', 'mirrors', 'update-skills')
        self.assertEqual(json.loads(f.read_text()), other)
        self.assertFalse((self.proj / '.claude/dev-sandbox-skills.json').exists())

    def test_global(self):
        self.add('mirrors', '--global')
        self.assertTrue((self.tmp / 'home/.claude/skills/mirrors/SKILL.md').exists())
        self.assertFalse((self.proj / '.claude').exists())
        self.assertIn('--global', (self.tmp / 'home/.claude/settings.json').read_text())

    def test_unreachable_source_is_not_a_check(self):
        self.add('mirrors')
        shutil.rmtree(self.tmp / 'home/.cache')
        self.src.rename(self.tmp / 'gone')
        self.kit('hook', code=1)
        self.assertIn('last check never', self.kit('status'))


if __name__ == '__main__':
    unittest.main()
