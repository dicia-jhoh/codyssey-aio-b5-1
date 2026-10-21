"""명령 파싱·답 모양·에러 표준 테스트(과제 「결과 예시」 그대로)."""

import unittest

from mini_redis.commands import CommandError, Session, parse_int, tokenize
from mini_redis.store import Store
from tests.test_store import FakeClock


class TokenizeTest(unittest.TestCase):
    def test_plain_and_quoted(self):
        self.assertEqual(tokenize('SET user:1 "Alice"'), ["SET", "user:1", "Alice"])
        self.assertEqual(tokenize("  GET   k  "), ["GET", "k"])
        self.assertEqual(tokenize('SET "my key" "hello world"'), ["SET", "my key", "hello world"])
        self.assertEqual(tokenize('SET k ""'), ["SET", "k", ""])

    def test_escapes_inside_quotes(self):
        self.assertEqual(tokenize(r'SET k "say \"hi\""'), ["SET", "k", 'say "hi"'])
        self.assertEqual(tokenize(r'SET k "a\\b"'), ["SET", "k", "a\\b"])

    def test_unbalanced_quotes(self):
        with self.assertRaises(CommandError):
            tokenize('SET k "abc')
        with self.assertRaises(CommandError):
            tokenize('SET k "abc"def')


class ParseIntTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(parse_int("30"), 30)
        self.assertEqual(parse_int("-5"), -5)
        self.assertEqual(parse_int("0"), 0)

    def test_huge_digit_strings_do_not_crash(self):
        # OCR 지적 재현: 3.11+ 의 int() 자릿수 한계(4300)를 넘는 입력이 ValueError 로 REPL 을 죽였다
        with self.assertRaises(CommandError):
            parse_int("9" * 5000)
        self.assertEqual(parse_int("0" * 5000 + "7"), 7)
        self.assertEqual(parse_int("-" + "0" * 5000), 0)
        self.assertEqual(parse_int(str(2**63 - 1)), 2**63 - 1)
        self.assertEqual(parse_int(str(-(2**63))), -(2**63))
        s = Session(Store(clock=FakeClock()))
        s.execute("SET k v")
        self.assertEqual(
            s.execute("EXPIRE k " + "9" * 5000),
            "(error) ERR value is not an integer or out of range",
        )

    def test_invalid(self):
        for bad in ("abc", "", "-", "1.5", "+5", " 5", "1_000", "３", str(2**63)):
            with self.assertRaises(CommandError, msg=bad):
                parse_int(bad)


def run_lines(session, lines):
    out = []
    for line in lines:
        reply = session.execute(line)
        if reply is not None:
            out.append(reply)
    return out


class ExampleSessionTest(unittest.TestCase):
    """과제 「8. 결과 예시」 실행 예시를 가짜 시계로 sleep 없이 재현한다."""

    def test_example_transcript(self):
        clock = FakeClock()
        s = Session(Store(clock=clock))
        before = run_lines(
            s,
            [
                "CONFIG SET maxmemory 30",
                'SET user:1 "Alice"',
                'SET user:2 "Bob"',
                'SET user:3 "Charlie"',
                "# maxmemory(30) 초과로 LRU(user:1) 제거",
                "GET user:1",
                "INFO memory",
                "KEYS",
                "EXPIRE user:2 3",
            ],
        )
        clock.advance(0.5)
        before += run_lines(s, ["TTL user:2"])
        clock.advance(3)
        after = run_lines(s, ["GET user:2", "TTL user:2"])
        self.assertEqual(
            before,
            [
                "OK",
                "OK",
                "OK",
                "OK",
                "(nil)",
                "used_memory:22\nmaxmemory:30\nevicted_keys:1",
                '1. "user:2"\n2. "user:3"',
                "(integer) 1",
                "(integer) 2",
            ],
        )
        self.assertEqual(after, ["(nil)", "(integer) -2"])


class ErrorStandardTest(unittest.TestCase):
    def setUp(self):
        self.s = Session(Store(clock=FakeClock()))

    def test_example_errors(self):
        self.assertEqual(
            self.s.execute("CONFIG SET maxmemory abc"),
            "(error) ERR value is not an integer or out of range",
        )
        self.assertEqual(
            self.s.execute("GET"), "(error) ERR wrong number of arguments for 'GET' command"
        )
        self.assertEqual(self.s.execute("HELLO"), "(error) ERR unknown command 'HELLO'")

    def test_command_names_are_case_insensitive_and_shown_upper(self):
        self.assertEqual(self.s.execute("set a 1"), "OK")
        self.assertEqual(self.s.execute("get a"), '"1"')
        self.assertEqual(
            self.s.execute("get"), "(error) ERR wrong number of arguments for 'GET' command"
        )

    def test_oom(self):
        self.s.execute("CONFIG SET maxmemory 5")
        self.assertEqual(
            self.s.execute("SET key value"),
            "(error) OOM command not allowed when used_memory > 'maxmemory'",
        )
        self.assertEqual(self.s.execute("EXISTS key"), "(integer) 0")

    def test_arity_errors(self):
        for line, name in (
            ("SET k", "SET"),
            ("SET k v extra", "SET"),
            ("DEL", "DEL"),
            ("EXISTS", "EXISTS"),
            ("DBSIZE x", "DBSIZE"),
            ("EXPIRE k", "EXPIRE"),
            ("TTL", "TTL"),
            ("CONFIG", "CONFIG"),
            ("CONFIG SET maxmemory", "CONFIG SET"),
        ):
            self.assertEqual(
                self.s.execute(line),
                "(error) ERR wrong number of arguments for '" + name + "' command",
                msg=line,
            )

    def test_integer_errors(self):
        self.s.execute("SET k v")
        for line in ("EXPIRE k abc", "EXPIRE k 1.5", "CONFIG SET maxmemory -1"):
            self.assertEqual(
                self.s.execute(line), "(error) ERR value is not an integer or out of range"
            )


class RepliesTest(unittest.TestCase):
    def setUp(self):
        self.s = Session(Store(clock=FakeClock()))

    def test_basic_replies(self):
        self.assertEqual(
            run_lines(
                self.s,
                [
                    "SET a 1",
                    "EXISTS a",
                    "EXISTS b",
                    "DBSIZE",
                    "DEL a",
                    "DEL a",
                    "KEYS",
                    "TTL a",
                    "EXPIRE a 5",
                    "",
                ],
            ),
            [
                "OK",
                "(integer) 1",
                "(integer) 0",
                "(integer) 1",
                "(integer) 1",
                "(integer) 0",
                "(empty array)",
                "(integer) -2",
                "(integer) 0",
            ],
        )

    def test_value_shown_with_quotes_and_escapes(self):
        self.s.execute(r'SET q "say \"hi\""')
        self.assertEqual(self.s.execute("GET q"), r'"say \"hi\""')

    def test_config_get_and_info_default(self):
        self.assertEqual(self.s.execute("CONFIG GET maxmemory"), '1. "maxmemory"\n2. "0"')
        self.assertEqual(self.s.execute("INFO"), "used_memory:0\nmaxmemory:0\nevicted_keys:0")


if __name__ == "__main__":
    unittest.main()
