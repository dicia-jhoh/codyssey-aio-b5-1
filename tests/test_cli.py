"""REPL 테스트 — 실제 ``python3 main.py`` 를 하위 프로세스로 띄워 입출력을 확인한다."""

import io
import os
import subprocess
import sys
import unittest

from mini_redis.cli import PROMPT, repl
from mini_redis.commands import Session
from mini_redis.store import Store
from tests.test_store import FakeClock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_main(stdin_text):
    # -X utf8: Windows 기본 인코딩(cp949)에서도 표준입출력을 UTF-8 로 — 한글이 깨지지 않게
    proc = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join(ROOT, "main.py")],
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=ROOT,
        timeout=30,
    )
    return proc


class ReplTest(unittest.TestCase):
    def test_prompt_echo_and_exit(self):
        out = io.StringIO()
        code = repl(Session(Store(clock=FakeClock())), io.StringIO("SET a 1\nGET a\nexit\nGET a\n"),
                    out, echo=True)
        self.assertEqual(code, 0)
        self.assertEqual(
            out.getvalue(),
            PROMPT + "SET a 1\nOK\n" + PROMPT + "GET a\n\"1\"\n" + PROMPT + "exit\n",
        )

    def test_quit_and_eof(self):
        out = io.StringIO()
        repl(Session(), io.StringIO("QUIT\n"), out, echo=False)
        self.assertEqual(out.getvalue(), PROMPT)
        out = io.StringIO()
        repl(Session(), io.StringIO(""), out, echo=False)
        self.assertEqual(out.getvalue(), PROMPT + "\n")


class MainProcessTest(unittest.TestCase):
    def test_error_example_through_main(self):
        proc = run_main("CONFIG SET maxmemory abc\nGET\nHELLO\nexit\n")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(
            proc.stdout,
            "mini-redis> CONFIG SET maxmemory abc\n"
            "(error) ERR value is not an integer or out of range\n"
            "mini-redis> GET\n"
            "(error) ERR wrong number of arguments for 'GET' command\n"
            "mini-redis> HELLO\n"
            "(error) ERR unknown command 'HELLO'\n"
            "mini-redis> exit\n",
        )
        self.assertEqual(proc.stderr, "")

    def test_example_first_half_through_main(self):
        proc = run_main(
            "CONFIG SET maxmemory 30\n"
            'SET user:1 "Alice"\nSET user:2 "Bob"\nSET user:3 "Charlie"\n'
            "GET user:1\nINFO memory\nKEYS\nEXPIRE user:2 3\nTTL user:2\nquit\n"
        )
        lines = proc.stdout.splitlines()
        self.assertIn("used_memory:22", lines)
        self.assertIn("evicted_keys:1", lines)
        self.assertIn('1. "user:2"', lines)
        self.assertIn('2. "user:3"', lines)
        # 실제 시계라 보통 2.999…초 → 내림 2. 다만 Windows 의 Python 3.12 이하는 monotonic 해상도가
        # 약 15.6ms 라 파이프로 연달아 넣으면 두 시각이 같아 3.0 → 3 이 될 수 있다. 정확히 2 는
        # 가짜 시계 테스트(ExampleSessionTest)가 고정한다.
        self.assertIn(lines[-2], ("(integer) 2", "(integer) 3"))

    def test_korean_value_round_trip(self):
        proc = run_main('SET 과일 "사과"\nGET 과일\nINFO memory\nexit\n')
        self.assertIn('"사과"', proc.stdout)
        self.assertIn("used_memory:12", proc.stdout)  # 6 + 6 바이트


if __name__ == "__main__":
    unittest.main()
