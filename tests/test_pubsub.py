"""보너스 5 Pub/Sub 테스트 — 구독자 여럿·FIFO 우편함·REPL 출력."""

import unittest

from mini_redis.commands import Session
from mini_redis.pubsub import PubSub, Subscriber


class PubSubCoreTest(unittest.TestCase):
    def setUp(self):
        self.ps = PubSub()
        self.alice = Subscriber("alice")
        self.bob = Subscriber("bob")

    def test_publish_counts_receivers(self):
        self.ps.subscribe(self.alice, "news")
        self.ps.subscribe(self.bob, "news")
        self.ps.subscribe(self.bob, "news")  # 중복 구독은 한 번으로
        self.assertEqual(self.ps.publish("news", "hi"), 2)
        self.assertEqual(self.ps.publish("empty", "hi"), 0)

    def test_inbox_is_fifo_queue(self):
        self.ps.subscribe(self.alice, "a")
        self.ps.subscribe(self.alice, "b")
        for ch, text in (("a", "1"), ("b", "2"), ("a", "3")):
            self.ps.publish(ch, text)
        got = [(m.channel, m.payload) for m in self.alice.drain()]
        self.assertEqual(got, [("a", "1"), ("b", "2"), ("a", "3")])
        self.assertEqual(self.alice.drain(), [])

    def test_subscriber_cannot_be_shared_between_pubsubs(self):
        # OCR 지적 재현: 다른 PubSub 에 재사용하면 구독 안 된 채 1 을 돌려주고 unsubscribe 가 죽었다
        other = PubSub()
        self.ps.subscribe(self.alice, "ch")
        with self.assertRaises(ValueError):
            other.subscribe(self.alice, "ch")
        with self.assertRaises(ValueError):
            other.unsubscribe(self.alice, "ch")
        self.assertEqual(self.ps.publish("ch", "x"), 1)

    def test_unsubscribe_removes_only_that_subscriber(self):
        self.ps.subscribe(self.alice, "news")
        self.ps.subscribe(self.bob, "news")
        self.assertEqual(self.ps.unsubscribe(self.alice, "news"), 0)
        self.assertEqual(self.ps.subscriber_count("news"), 1)
        self.assertEqual(self.ps.publish("news", "x"), 1)
        self.assertEqual(self.alice.drain(), [])
        self.assertEqual(len(self.bob.drain()), 1)
        self.ps.unsubscribe(self.bob, "news")
        self.assertEqual(self.ps.subscriber_count("news"), 0)


class PubSubReplTest(unittest.TestCase):
    def test_subscribe_publish_output(self):
        s = Session()
        self.assertEqual(
            s.execute("SUBSCRIBE news"), '1. "subscribe"\n2. "news"\n3. (integer) 1'
        )
        self.assertEqual(
            s.execute('PUBLISH news "hello world"'),
            '(integer) 1\n1. "message"\n2. "news"\n3. "hello world"',
        )
        self.assertEqual(s.execute("PUBLISH other x"), "(integer) 0")
        self.assertEqual(
            s.execute("UNSUBSCRIBE"), '1. "unsubscribe"\n2. "news"\n3. (integer) 0'
        )
        self.assertEqual(s.execute("UNSUBSCRIBE"), '1. "unsubscribe"\n2. (nil)\n3. (integer) 0')

    def test_pubsub_does_not_touch_key_space(self):
        s = Session()
        s.execute("SUBSCRIBE ch")
        s.execute("PUBLISH ch msg")
        self.assertEqual(s.execute("DBSIZE"), "(integer) 0")
        self.assertEqual(s.execute("INFO memory").splitlines()[0], "used_memory:0")

    def test_arity(self):
        s = Session()
        self.assertEqual(
            s.execute("PUBLISH ch"), "(error) ERR wrong number of arguments for 'PUBLISH' command"
        )
        self.assertEqual(
            s.execute("SUBSCRIBE"), "(error) ERR wrong number of arguments for 'SUBSCRIBE' command"
        )


if __name__ == "__main__":
    unittest.main()
