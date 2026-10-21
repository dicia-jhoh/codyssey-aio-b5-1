"""명령 한 줄을 해석(파싱)·실행하고, redis-cli 처럼 보이는 답 문자열을 만든다.

흐름: ``"SET user:1 \\"Alice\\""`` → ``tokenize`` → ``["SET", "user:1", "Alice"]``
→ 명령표(우리 HashMap)에서 ``SET`` 을 찾아 인자 개수 검사 → ``Store.set`` 호출 → ``"OK"``.

명령표도 파이썬 dict 가 아니라 직접 만든 ``HashMap`` 에 담는다(명령 이름 → 처리 함수).
"""

from mini_redis.hash_map import HashMap
from mini_redis.pubsub import PubSub, Subscriber
from mini_redis.store import OutOfMemoryError, Store

# ---- 에러 표준(과제 원문 문구 그대로) ------------------------------------
ERR_NOT_INTEGER = "ERR value is not an integer or out of range"
ERR_OOM = "OOM command not allowed when used_memory > 'maxmemory'"
ERR_UNBALANCED_QUOTES = "ERR Protocol error: unbalanced quotes in request"

INT64_MIN = -(2**63)
INT64_MAX = 2**63 - 1


class CommandError(Exception):
    """사용자에게 ``(error) <메시지>`` 로 보여 줄 오류."""

    def __init__(self, message):
        Exception.__init__(self, message)
        self.message = message


def unknown_command(name):
    return CommandError("ERR unknown command '" + name + "'")


def wrong_arity(name):
    return CommandError("ERR wrong number of arguments for '" + name + "' command")


# ---- 입력 파싱 ------------------------------------------------------------
_ESCAPES = (("n", "\n"), ("t", "\t"), ("r", "\r"), ("\\", "\\"), ('"', '"'))
_BLANKS = " \t"


def _unescape(ch):
    for code, real in _ESCAPES:
        if ch == code:
            return real
    return ch


def tokenize(line):
    """한 줄을 공백 기준으로 자른다. 큰따옴표로 감싸면 공백이 든 값도 한 덩어리.

    따옴표 안에서는 ``\\"``·``\\\\``·``\\n`` 같은 이스케이프를 푼다. 따옴표는 값에 포함되지
    않는다(``"Alice"`` → ``Alice``, 5바이트). 닫는 따옴표가 없거나 닫는 따옴표 바로 뒤에
    공백이 아닌 글자가 붙으면 CommandError.
    """
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch in _BLANKS:
            i += 1
            continue
        if ch == '"':
            i += 1
            chars = []
            closed = False
            while i < n:
                ch = line[i]
                if ch == "\\" and i + 1 < n:
                    chars.append(_unescape(line[i + 1]))
                    i += 2
                    continue
                if ch == '"':
                    closed = True
                    i += 1
                    break
                chars.append(ch)
                i += 1
            if not closed or (i < n and line[i] not in _BLANKS):
                raise CommandError(ERR_UNBALANCED_QUOTES)
            tokens.append("".join(chars))
        else:
            start = i
            while i < n and line[i] not in _BLANKS:
                i += 1
            tokens.append(line[start:i])
    return tokens


def parse_int(text):
    """``-?[0-9]+`` 만 정수로 인정한다(64비트 범위). 아니면 CommandError.

    파이썬 ``int()`` 는 ``" 5"``·``"1_000"``·``"+5"``·전각 숫자까지 받아 주므로 직접 검사한다.
    """
    body = text[1:] if text.startswith("-") else text
    if body == "":
        raise CommandError(ERR_NOT_INTEGER)
    for ch in body:
        if ch < "0" or ch > "9":
            raise CommandError(ERR_NOT_INTEGER)
    # 64비트 정수는 최대 19자리다. 그보다 길면 int() 에 넘기기 전에 거부한다 — 파이썬 3.11+ 는
    # 4300자리가 넘는 문자열을 int() 하면 ValueError 를 내서 REPL 이 죽는다(OCR 지적 재현).
    digits = body.lstrip("0") or "0"  # 0 만 수천 개인 입력도 int() 한계에 걸리지 않게
    if len(digits) > 19:
        raise CommandError(ERR_NOT_INTEGER)
    value = int(digits)
    if text.startswith("-"):
        value = -value
    if value < INT64_MIN or value > INT64_MAX:
        raise CommandError(ERR_NOT_INTEGER)
    return value


# ---- 답 모양(redis-cli 표기) -----------------------------------------------
def fmt_bulk(text):
    """문자열 답: 큰따옴표로 감싸고 특수문자는 이스케이프해서 보여 준다."""
    out = []
    for ch in text:
        if ch == "\\" or ch == '"':
            out.append("\\" + ch)
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def fmt_int(n):
    return "(integer) " + str(n)


def fmt_multi(parts):
    """이미 모양을 낸 답 조각들에 ``1. `` 번호를 붙인다. 비면 ``(empty array)``."""
    if not parts:
        return "(empty array)"
    lines = []
    for i, part in enumerate(parts, 1):
        lines.append(str(i) + ". " + part)
    return "\n".join(lines)


def fmt_array(items):
    """문자열 목록 답: ``1. "a"`` 처럼 번호를 붙인다. 비면 ``(empty array)``."""
    return fmt_multi([fmt_bulk(item) for item in items])


NIL = "(nil)"
OK = "OK"


# ---- 명령 처리 함수 ---------------------------------------------------------
class _Spec:
    """명령표 한 줄: 처리 함수와 인자 개수 범위(max_args = -1 이면 상한 없음)."""

    __slots__ = ("handler", "min_args", "max_args")

    def __init__(self, handler, min_args, max_args):
        self.handler = handler
        self.min_args = min_args
        self.max_args = max_args


class Session:
    """REPL 한 개가 쓰는 실행기. ``execute(line)`` → 화면에 찍을 문자열(없으면 None)."""

    def __init__(self, store=None, pubsub=None):
        self.store = store if store is not None else Store()
        self.pubsub = pubsub if pubsub is not None else PubSub()
        self.client = Subscriber("repl")  # 이 REPL 자신 = 구독자 한 명
        self._commands = HashMap()
        self._register("SET", self._cmd_set, 2, 2)
        self._register("GET", self._cmd_get, 1, 1)
        self._register("DEL", self._cmd_del, 1, 1)
        self._register("EXISTS", self._cmd_exists, 1, 1)
        self._register("DBSIZE", self._cmd_dbsize, 0, 0)
        self._register("KEYS", self._cmd_keys, 0, 1)
        self._register("CONFIG", self._cmd_config, 1, -1)
        self._register("INFO", self._cmd_info, 0, 1)
        self._register("EXPIRE", self._cmd_expire, 2, 2)
        self._register("TTL", self._cmd_ttl, 1, 1)
        self._register("PUBLISH", self._cmd_publish, 2, 2)  # 보너스 5
        self._register("SUBSCRIBE", self._cmd_subscribe, 1, -1)
        self._register("UNSUBSCRIBE", self._cmd_unsubscribe, 0, -1)

    def _register(self, name, handler, min_args, max_args):
        self._commands.put(name, _Spec(handler, min_args, max_args))

    def execute(self, line):
        """명령 한 줄을 실행하고 답 문자열을 돌려준다. 빈 줄·``#`` 주석 줄은 None."""
        if line.lstrip().startswith("#"):
            return None
        try:
            tokens = tokenize(line)
            if not tokens:
                return None
            name = tokens[0].upper()
            spec = self._commands.get(name)
            if spec is None:
                raise unknown_command(name)
            args = tokens[1:]
            if len(args) < spec.min_args or (spec.max_args >= 0 and len(args) > spec.max_args):
                raise wrong_arity(name)
            self.store.purge_expired()  # 매 명령 전 힙 맨 위부터 만료 키 정리
            reply = spec.handler(args)
        except CommandError as exc:
            reply = "(error) " + exc.message
        return self._with_pushed_messages(reply)

    def _with_pushed_messages(self, reply):
        """구독 채널로 들어온 메시지가 있으면 답 뒤에 이어 붙인다(보너스 5)."""
        lines = [reply]
        for msg in self.client.drain():
            parts = [fmt_bulk("message"), fmt_bulk(msg.channel), fmt_bulk(msg.payload)]
            lines.append(fmt_multi(parts))
        return "\n".join(lines)

    # ---- String ---------------------------------------------------------
    def _cmd_set(self, args):
        try:
            self.store.set(args[0], args[1])
        except OutOfMemoryError:
            raise CommandError(ERR_OOM)
        return OK

    def _cmd_get(self, args):
        value = self.store.get(args[0])
        return NIL if value is None else fmt_bulk(value)

    def _cmd_del(self, args):
        return fmt_int(1 if self.store.delete(args[0]) else 0)

    def _cmd_exists(self, args):
        return fmt_int(1 if self.store.exists(args[0]) else 0)

    def _cmd_dbsize(self, args):
        return fmt_int(self.store.dbsize())

    def _cmd_keys(self, args):
        if args and args[0] != "*":
            raise CommandError("ERR pattern matching is not supported, use KEYS or KEYS *")
        return fmt_array(self.store.keys())

    # ---- 메모리 -----------------------------------------------------------
    def _cmd_config(self, args):
        sub = args[0].upper()
        if sub == "SET":
            if len(args) != 3:
                raise wrong_arity("CONFIG SET")
            if args[1].lower() != "maxmemory":
                raise CommandError("ERR unsupported CONFIG parameter '" + args[1] + "'")
            value = parse_int(args[2])
            if value < 0:
                raise CommandError(ERR_NOT_INTEGER)
            self.store.config_set_maxmemory(value)
            return OK
        if sub == "GET":
            if len(args) != 2:
                raise wrong_arity("CONFIG GET")
            if args[1].lower() != "maxmemory":
                raise CommandError("ERR unsupported CONFIG parameter '" + args[1] + "'")
            return fmt_array(["maxmemory", str(self.store.maxmemory)])
        raise unknown_command("CONFIG " + sub)

    def _cmd_info(self, args):
        if args and args[0].lower() != "memory":
            raise CommandError("ERR unsupported INFO section '" + args[0] + "'")
        s = self.store
        return "\n".join(
            [
                "used_memory:" + str(s.used_memory),
                "maxmemory:" + str(s.maxmemory),
                "evicted_keys:" + str(s.evicted_keys),
            ]
        )

    # ---- TTL ------------------------------------------------------------
    def _cmd_expire(self, args):
        seconds = parse_int(args[1])
        return fmt_int(1 if self.store.expire(args[0], seconds) else 0)

    def _cmd_ttl(self, args):
        return fmt_int(self.store.ttl(args[0]))

    # ---- Pub/Sub(보너스 5) -----------------------------------------------
    def _cmd_publish(self, args):
        return fmt_int(self.pubsub.publish(args[0], args[1]))

    def _cmd_subscribe(self, args):
        blocks = []
        for channel in args:
            count = self.pubsub.subscribe(self.client, channel)
            blocks.append(fmt_multi([fmt_bulk("subscribe"), fmt_bulk(channel), fmt_int(count)]))
        return "\n".join(blocks)

    def _cmd_unsubscribe(self, args):
        channels = args if args else self.client.channels()
        if not channels:
            return fmt_multi([fmt_bulk("unsubscribe"), NIL, fmt_int(0)])
        blocks = []
        for channel in channels:
            count = self.pubsub.unsubscribe(self.client, channel)
            blocks.append(fmt_multi([fmt_bulk("unsubscribe"), fmt_bulk(channel), fmt_int(count)]))
        return "\n".join(blocks)
