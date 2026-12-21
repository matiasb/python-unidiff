"""Git's source and target headers disambiguate spaces in diff --git paths."""

import unittest

from unidiff import PatchSet
from unidiff.errors import UnidiffParseError


class TestGitAmbiguousPaths(unittest.TestCase):
    def test_partial_target_cannot_drop_part_of_git_path(self):
        text = ('diff --git a/file b/full b/file\n'
                '--- a/file\n'
                '+++ b/file\n'
                '@@ -1 +1 @@\n-x\n+y\n')
        for metadata_only in (False, True):
            with self.subTest(metadata_only=metadata_only):
                with self.assertRaises(UnidiffParseError):
                    PatchSet(text, metadata_only=metadata_only)

    def test_target_missing_from_git_header(self):
        text = ('diff --git a/file b/file\n'
                '--- a/file\n'
                '+++ b/other\n'
                '@@ -1 +1 @@\n-x\n+y\n')
        with self.assertRaises(UnidiffParseError):
            PatchSet(text)

    def test_source_and_target_headers_disambiguate_git_paths(self):
        for name in ('a b/c.txt', 'x b/y b/z.txt', 'plain name.txt'):
            for prefixes in (('a/', 'b/'), ('', '')):
                source, target = (prefix + name for prefix in prefixes)
                for metadata_only in (False, True):
                    with self.subTest(name=name, prefixes=prefixes,
                                      metadata_only=metadata_only):
                        text = ('diff --git {source} {target}\n'
                                'index 587be6b..975fbec 100644\n'
                                '--- {source}\t\n'
                                '+++ {target}\t\n'
                                '@@ -1 +1 @@\n-x\n+y\n').format(
                                    source=source, target=target)
                        patch = PatchSet(text, metadata_only=metadata_only)
                        self.assertEqual(len(patch), 1)
                        self.assertEqual(patch[0].source_file, source)
                        self.assertEqual(patch[0].target_file, target)
                        self.assertEqual(patch[0].path, name)
                        self.assertEqual(patch[0].added, 1)
                        self.assertEqual(patch[0].removed, 1)

    def test_git_addition_and_removal_with_ambiguous_path(self):
        for added in (False, True):
            for metadata_only in (False, True):
                with self.subTest(added=added, metadata_only=metadata_only):
                    source = '/dev/null' if added else 'a/a b/c.txt'
                    target = 'b/a b/c.txt' if added else '/dev/null'
                    mode = 'new' if added else 'deleted'
                    hunk = ('@@ -0,0 +1 @@\n+y\n' if added else
                            '@@ -1 +0,0 @@\n-x\n')
                    text = ('diff --git a/a b/c.txt b/a b/c.txt\n'
                            '{mode} file mode 100644\n'
                            '--- {source}\t\n'
                            '+++ {target}\t\n{hunk}').format(
                                mode=mode, source=source, target=target,
                                hunk=hunk)
                    patch = PatchSet(text, metadata_only=metadata_only)
                    self.assertEqual(len(patch), 1)
                    self.assertEqual(patch[0].source_file, source)
                    self.assertEqual(patch[0].target_file, target)
                    self.assertEqual(patch[0].path, 'a b/c.txt')
                    self.assertEqual(patch[0].is_added_file, added)
                    self.assertEqual(patch[0].is_removed_file, not added)
