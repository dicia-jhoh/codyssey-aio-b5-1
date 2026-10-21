"""저장소 엔진 테스트 — LRU 제거·used_memory·TTL(가짜 시계, sleep 없음)."""

import unittest

from mini_redis.store import OutOfMemoryError, Store


class FakeClock:
    """부를 때마다 지금 시각을 돌려주는 가짜 시계. ``advance`` 로 시간을 흘린다."""

    def __init__(self, start=1000.0):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class StringCommandsTest(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.s = Store(clock=self.clock)

    def test_set_get_overwrite(self):
        self.s.set("k", "v1")
        self.assertEqual(self.s.get("k"), "v1")
        self.s.set("k", "v22")
        self.assertEqual(self.s.get("k"), "v22")
        self.assertEqual(self.s.dbsize(), 1)
        self.assertEqual(self.s.used_memory, 1 + 3)

    def test_get_missing(self):
        self.assertIsNone(self.s.get("nope"))

    def test_del_exists_dbsize(self):
        self.s.set("a", "1")
        self.s.set("b", "2")
        self.assertTrue(self.s.exists("a"))
        self.assertTrue(self.s.delete("a"))
        self.assertFalse(self.s.delete("a"))
        self.assertFalse(self.s.exists("a"))
        self.assertEqual(self.s.dbsize(), 1)
        self.assertEqual(self.s.used_memory, 2)

    def test_used_memory_counts_utf8_bytes(self):
        self.s.set("이름", "홍길동")  # 6 + 9 바이트
        self.assertEqual(self.s.used_memory, 15)
        self.s.delete("이름")
        self.assertEqual(self.s.used_memory, 0)

    def test_keys_in_lru_order_oldest_first(self):
        for k in ("a", "b", "c"):
            self.s.set(k, "x")
        self.s.get("a")  # a 가 가장 최근
        self.assertEqual(self.s.keys(), ["b", "c", "a"])
        self.assertEqual(sorted(self.s.keys()), sorted(self.s._data.keys()))


class LruEvictionTest(unittest.TestCase):
    def setUp(self):
        self.s = Store(clock=FakeClock())

    def test_example_session_maxmemory_30(self):
        # 과제 「결과 예시」: 6+5, 6+3, 6+7 = 33 > 30 → user:1 제거 → 22
        self.s.config_set_maxmemory(30)
        self.s.set("user:1", "Alice")
        self.s.set("user:2", "Bob")
        evicted = self.s.set("user:3", "Charlie")
        self.assertEqual(evicted, 1)
        self.assertIsNone(self.s.get("user:1"))
        self.assertEqual(self.s.used_memory, 22)
        self.assertEqual(self.s.evicted_keys, 1)
        self.assertEqual(self.s.keys(), ["user:2", "user:3"])

    def test_get_refreshes_lru(self):
        self.s.config_set_maxmemory(30)
        self.s.set("user:1", "Alice")
        self.s.set("user:2", "Bob")
        self.s.get("user:1")  # user:1 을 최근으로 → 다음 희생자는 user:2
        self.s.set("user:3", "Charlie")
        self.assertEqual(self.s.get("user:1"), "Alice")
        self.assertIsNone(self.s.get("user:2"))

    def test_exists_does_not_refresh_lru(self):
        self.s.config_set_maxmemory(30)
        self.s.set("user:1", "Alice")
        self.s.set("user:2", "Bob")
        self.s.exists("user:1")
        self.s.set("user:3", "Charlie")
        self.assertIsNone(self.s.get("user:1"))

    def test_evicts_several_until_fits(self):
        self.s.config_set_maxmemory(10)
        for k in ("a", "b", "c", "d", "e"):
            self.s.set(k, "1")  # 각 2바이트, 합 10
        self.s.set("big", "123456")  # 9바이트 → 합 19. 10 이하가 되려면 a~e 다섯 개 모두 제거
        self.assertEqual(self.s.keys(), ["big"])
        self.assertEqual(self.s.used_memory, 9)
        self.assertEqual(self.s.evicted_keys, 5)

    def test_single_entry_larger_than_maxmemory_is_oom_and_not_stored(self):
        self.s.config_set_maxmemory(10)
        self.s.set("a", "1")
        with self.assertRaises(OutOfMemoryError):
            self.s.set("key", "12345678")  # 11 > 10
        self.assertFalse(self.s.exists("key"))
        self.assertEqual(self.s.used_memory, 2)
        self.assertEqual(self.s.evicted_keys, 0)

    def test_oom_on_overwrite_keeps_old_value(self):
        self.s.config_set_maxmemory(10)
        self.s.set("k", "old")
        with self.assertRaises(OutOfMemoryError):
            self.s.set("k", "0123456789")
        self.assertEqual(self.s.get("k"), "old")

    def test_entry_exactly_maxmemory_is_allowed(self):
        self.s.config_set_maxmemory(10)
        self.s.set("a", "1")
        self.s.set("k", "123456789")  # 정확히 10
        self.assertEqual(self.s.keys(), ["k"])
        self.assertEqual(self.s.used_memory, 10)

    def test_lowering_maxmemory_evicts_immediately(self):
        for k in ("a", "b", "c"):
            self.s.set(k, "1")
        self.assertEqual(self.s.config_set_maxmemory(4), 1)
        self.assertEqual(self.s.keys(), ["b", "c"])

    def test_zero_means_unlimited(self):
        self.s.config_set_maxmemory(0)
        for i in range(200):
            self.s.set("k" + str(i), "v" * 50)
        self.assertEqual(self.s.dbsize(), 200)
        self.assertEqual(self.s.evicted_keys, 0)


class TtlTest(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.s = Store(clock=self.clock)

    def test_example_expire_then_ttl_then_gone(self):
        self.s.set("user:2", "Bob")
        self.assertTrue(self.s.expire("user:2", 3))
        self.clock.advance(0.001)  # 사람이 다음 명령을 치는 사이 흐른 시간
        self.assertEqual(self.s.ttl("user:2"), 2)  # 2.999초 → 내림 2
        self.clock.advance(3)
        self.assertIsNone(self.s.get("user:2"))
        self.assertEqual(self.s.ttl("user:2"), -2)

    def test_ttl_never_leaks_negative_when_deadline_passes_mid_call(self):
        # OCR 지적 재현: _lookup 과 TTL 계산이 시계를 따로 읽어, 그 사이 만료되면 -1 이 나왔다
        class TickingClock:
            def __init__(self):
                self.now = 0.0

            def __call__(self):
                self.now += 0.6
                return self.now

        s = Store(clock=TickingClock())
        s.set("k", "v")
        s.expire("k", 1)
        self.assertEqual(s.ttl("k"), -2)
        self.assertEqual(s.dbsize(), 0)
        self.assertEqual(s.ttl_heap_size(), 0)

    def test_ttl_codes(self):
        self.assertEqual(self.s.ttl("none"), -2)
        self.s.set("k", "v")
        self.assertEqual(self.s.ttl("k"), -1)
        self.s.expire("k", 10)
        self.assertEqual(self.s.ttl("k"), 10)  # 시간이 안 흘렀으면 딱 10

    def test_expire_missing_key(self):
        self.assertFalse(self.s.expire("none", 5))

    def test_expire_zero_or_negative_deletes_now(self):
        self.s.set("a", "1")
        self.s.set("b", "1")
        self.assertTrue(self.s.expire("a", 0))
        self.assertTrue(self.s.expire("b", -5))
        self.assertFalse(self.s.exists("a"))
        self.assertFalse(self.s.exists("b"))
        self.assertEqual(self.s.used_memory, 0)

    def test_set_overwrite_clears_ttl(self):
        self.s.set("k", "v")
        self.s.expire("k", 5)
        self.s.set("k", "v2")
        self.assertEqual(self.s.ttl("k"), -1)
        self.assertEqual(self.s.ttl_heap_size(), 0)
        self.clock.advance(10)
        self.assertEqual(self.s.get("k"), "v2")

    def test_del_removes_from_all_structures(self):
        self.s.set("k", "v")
        self.s.expire("k", 5)
        self.assertTrue(self.s.delete("k"))
        self.assertEqual(self.s.ttl_heap_size(), 0)
        self.assertEqual(self.s.lru_order(), [])
        self.assertEqual(self.s.dbsize(), 0)
        self.assertEqual(self.s.used_memory, 0)

    def test_expired_get_returns_none_and_does_not_touch_lru(self):
        self.s.set("a", "1")
        self.s.set("b", "1")
        self.s.expire("a", 1)
        self.clock.advance(1)  # 정확히 만료 시각 = 만료
        self.assertIsNone(self.s.get("a"))
        self.assertEqual(self.s.lru_order(), ["b"])
        self.assertEqual(self.s.used_memory, 2)
        self.assertEqual(self.s.expired_keys, 1)

    def test_reexpire_updates_heap_in_place(self):
        self.s.set("k", "v")
        self.s.expire("k", 100)
        self.s.expire("k", 2)
        self.assertEqual(self.s.ttl_heap_size(), 1)
        self.clock.advance(2)
        self.assertEqual(self.s.ttl("k"), -2)

    def test_purge_expired_uses_heap_order(self):
        for i, sec in enumerate((5, 1, 3, 2, 4)):
            key = "k" + str(i)
            self.s.set(key, "v")
            self.s.expire(key, sec)
        self.clock.advance(3)
        self.assertEqual(self.s.purge_expired(), 3)  # 1·2·3초짜리
        self.assertEqual(sorted(self.s.keys()), ["k0", "k4"])
        self.assertEqual(self.s.ttl_heap_size(), 2)


if __name__ == "__main__":
    unittest.main()
