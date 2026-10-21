"""보너스 5 — Pub/Sub(발행/구독). 채널에 메시지를 보내면 그 채널 구독자에게 배달한다.

자료구조는 이미 만든 것을 다시 쓴다.

* 채널 목록:      ``HashMap``  채널 이름 → 그 채널 구독자들의 ``DoublyLinkedList``
* 구독자의 우편함: ``DoublyLinkedList`` 를 **큐**로 쓴다 — 뒤에 넣고(insert_back) 앞에서 꺼낸다
                  (remove_front). 둘 다 O(1) 이고 먼저 온 메시지가 먼저 나간다(FIFO).
* 구독 취소:      구독자가 "채널 → 그 채널 리스트 속 내 노드" 를 ``HashMap`` 으로 들고 있어서
                  채널 리스트를 훑지 않고 ``remove_node`` 로 O(1) 에 빠진다.

이 프로그램은 REPL 하나뿐이라 구독자도 하나(그 REPL)다. 받은 메시지는 다음 명령의 답 뒤에 찍힌다.
구조는 구독자 여럿을 받도록 되어 있고, 테스트에서 여러 구독자로 확인한다.
"""

from mini_redis.doubly_linked_list import DoublyLinkedList
from mini_redis.hash_map import HashMap


class Message:
    """우편함에 쌓이는 메시지 한 통."""

    __slots__ = ("channel", "payload")

    def __init__(self, channel, payload):
        self.channel = channel
        self.payload = payload


class Subscriber:
    """구독자 한 명 — 우편함(큐)과 구독 중인 채널표."""

    __slots__ = ("name", "inbox", "_channels", "hub")

    def __init__(self, name):
        self.name = name
        self.hub = None  # 이 구독자가 속한 PubSub. 채널표가 한 PubSub 기준이라 하나에만 묶는다
        self.inbox = DoublyLinkedList()
        self._channels = HashMap()  # 채널 → 그 채널 구독자 리스트 속 내 노드

    def channel_count(self):
        return self._channels.size()

    def channels(self):
        return self._channels.keys()

    def drain(self):
        """우편함의 메시지를 들어온 순서대로 전부 꺼낸다."""
        out = []
        while self.inbox.size():
            out.append(self.inbox.remove_front())
        return out


class PubSub:
    """채널별 구독자 관리와 메시지 배달."""

    def __init__(self):
        self._channels = HashMap()

    def _claim(self, subscriber):
        """구독자를 이 PubSub 에 묶는다. 다른 PubSub 에 이미 묶였으면 ValueError.

        채널표가 PubSub 하나 기준이라, 둘에 걸치면 구독 여부를 잘못 판단한다(OCR 지적 재현 후 반영).
        """
        if subscriber.hub is None:
            subscriber.hub = self
        elif subscriber.hub is not self:
            raise ValueError("subscriber belongs to another PubSub")

    def subscribe(self, subscriber, channel):
        """구독한다. 이미 구독 중이면 아무 일도 안 한다. 구독 후 그 구독자의 채널 수를 돌려준다."""
        self._claim(subscriber)
        if not subscriber._channels.contains(channel):
            members = self._channels.get(channel)
            if members is None:
                members = DoublyLinkedList()
                self._channels.put(channel, members)
            node = members.insert_back(subscriber)
            subscriber._channels.put(channel, node)
        return subscriber.channel_count()

    def unsubscribe(self, subscriber, channel):
        """구독을 끊는다. 끊은 뒤 그 구독자의 채널 수를 돌려준다."""
        self._claim(subscriber)
        node = subscriber._channels.get(channel)
        if node is not None:
            members = self._channels.get(channel)
            members.remove_node(node)
            if members.size() == 0:
                self._channels.remove(channel)
            subscriber._channels.remove(channel)
        return subscriber.channel_count()

    def publish(self, channel, payload):
        """채널 구독자 전원의 우편함에 넣는다. 받은 구독자 수를 돌려준다."""
        members = self._channels.get(channel)
        if members is None:
            return 0
        for subscriber in members:
            subscriber.inbox.insert_back(Message(channel, payload))
        return members.size()

    def subscriber_count(self, channel):
        members = self._channels.get(channel)
        return 0 if members is None else members.size()
