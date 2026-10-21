"""과제 제약 「dict, set, collections 사용 금지」 검사 — 검사기 자체와 저장소 전체."""

import os
import unittest

from tools.check_no_builtin_collections import (
    DEFAULT_TARGETS,
    find_violations,
    iter_py_files,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class CheckerDetectsTest(unittest.TestCase):
    """검사기가 정말 잡아내는지 — 일부러 금지 코드를 넣어 본다."""

    def test_detects_each_forbidden_form(self):
        cases = (
            "x = {}",
            "x = {'a': 1}",
            "x = {1, 2}",
            "x = {k: 1 for k in 'ab'}",
            "x = {k for k in 'ab'}",
            "x = dict()",
            "x = set()",
            "import collections",
            "from collections import OrderedDict",
            "import heapq",
            "def f(**kw):\n    pass",
            "f(**kw)",
            "y = obj.__dict__",
            "h = hash('a')",
        )
        for src in cases:
            self.assertTrue(find_violations(src), msg=src)

    def test_allows_lists_tuples_and_strings(self):
        src = "a = [None] * 8\nb = (1, 2)\nc = 'dict set {}'\nd = [x for x in a]\n"
        self.assertEqual(find_violations(src), [])


class RepositoryIsCleanTest(unittest.TestCase):
    def test_no_violations_in_repository(self):
        targets = [os.path.join(ROOT, t) for t in DEFAULT_TARGETS]
        checked = 0
        for path in iter_py_files(targets):
            checked += 1
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(find_violations(fh.read(), path), [], msg=path)
        self.assertGreaterEqual(checked, 10)


if __name__ == "__main__":
    unittest.main()
