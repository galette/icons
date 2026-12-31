# This file is part of Galette icons (https://galette.eu).
# SPDX-FileCopyrightText: Copyright © 2026 The Galette Team
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = (ROOT / 'VERSION').read_text().strip()


class GaletteIconsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name)

    def write(self, icons, **others):
        content = {**others, 'icons': icons}
        (self.project / '.galette-icons.json').write_text(json.dumps(content))

    def run_command(self, *args):
        return subprocess.run(
            [sys.executable, ROOT / 'bin/galette-icons', *args],
            capture_output=True, text=True
        )

    def test_sync_then_check(self):
        self.write({'images/users.svg': 'icons/users', 'map.svg': 'plugins/maps'}, note='kept')
        self.assertEqual(1, self.run_command('check', self.project).returncode)

        result = self.run_command('sync', self.project)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual((ROOT / 'icons/users.svg').read_bytes(), (self.project / 'images/users.svg').read_bytes())
        self.assertEqual((ROOT / 'plugins/maps.svg').read_bytes(), (self.project / 'map.svg').read_bytes())
        manifest = json.loads((self.project / '.galette-icons.json').read_text())
        self.assertEqual(VERSION, manifest['version'])
        self.assertEqual('kept', manifest['note'])
        self.assertEqual(0, self.run_command('check', self.project).returncode)
        self.assertIn('0 updated', self.run_command('sync', self.project).stdout)

    def test_check_finds_changes(self):
        self.write({'users.svg': 'icons/users'})
        self.run_command('sync', self.project)
        (self.project / 'users.svg').write_text('<svg/>')
        result = self.run_command('check', self.project)
        self.assertEqual(1, result.returncode)
        self.assertIn('users.svg: differs from icons/users', result.stderr)

        self.run_command('sync', self.project)
        self.write({'users.svg': 'icons/users'}, version='0.1')
        result = self.run_command('check', self.project)
        self.assertEqual(1, result.returncode)
        self.assertIn('version is 0.1', result.stderr)

    def test_nothing_is_written_on_error(self):
        for icons in (
            {'users.svg': 'icons/users', 'other.svg': 'icons/nothing'},
            {'users.svg': 'icons/users', 'other.svg': '../LICENSE'},
            {'users.svg': 'icons/users', '../other.svg': 'icons/users'},
            {'users.svg': 'icons/users', 'other.php': 'icons/users'},
            {'users.svg': 'icons/users', 'small.svg': 'small/maps@outline'},
            {'users.svg': 'icons/users', 'plain.svg': 'icons/users@plain'},
            {'users.svg': 'icons/users', 'unknown.svg': 'small/maps@red'},
            {'users.svg': 'icons/users', 'dark.svg': 'small/objectslend-arrows@dark'},
            {'users.svg': 'icons/users', 'mask.svg': 'icons/theme-biscuit@outline'},
        ):
            with self.subTest(icons=icons):
                self.write(icons)
                result = self.run_command('sync', self.project)
                self.assertEqual(2, result.returncode)
                self.assertNotIn('Traceback', result.stderr)
                self.assertFalse((self.project / 'users.svg').exists())

    def test_invalid_manifest(self):
        self.assertEqual(2, self.run_command('check', self.project).returncode)
        for content in ('{', '[]', '{"icons": ["icons/users"]}'):
            (self.project / '.galette-icons.json').write_text(content)
            result = self.run_command('check', self.project)
            self.assertEqual(2, result.returncode)
            self.assertNotIn('Traceback', result.stderr)

    def test_outline(self):
        names = [
            name for name in self.run_command('list').stdout.split()
            if not name.startswith('small/') and name != 'icons/theme-biscuit'
        ]
        self.write({f'{name}.svg': f'{name}@outline' for name in names})
        result = self.run_command('sync', self.project)
        self.assertEqual(0, result.returncode, result.stderr)
        for name in names:
            content = (self.project / f'{name}.svg').read_text()
            ET.fromstring(content)
            self.assertGreater(content.count('stroke="#fff"'), 0, name)

    def test_variants(self):
        names = [name for name in self.run_command('list').stdout.split() if name.startswith('small/')]
        self.write({
            f'{variant}/{name}.svg': f'{name}@{variant}' for name in names for variant in ('plain', 'yellow')
        })
        result = self.run_command('sync', self.project)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(0, self.run_command('check', self.project).returncode)
        for name in names:
            #outlines are the only lines of that width
            self.assertIn('stroke-width="5.4"', (ROOT / f'{name}.svg').read_text(), name)
            for variant in ('plain', 'yellow'):
                content = (self.project / f'{variant}/{name}.svg').read_text()
                ET.fromstring(content)
                self.assertNotIn('stroke-width="5.4"', content, name)
                self.assertEqual(variant == 'yellow', '<rect width="32"' in content, name)

    def test_dark_variant(self):
        self.write({'galette.svg': 'small/galette@dark'})
        self.assertEqual(0, self.run_command('sync', self.project).returncode)
        self.assertIn('fill="#19191a"', (self.project / 'galette.svg').read_text())


if __name__ == '__main__':
    unittest.main()
