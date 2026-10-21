"""Mini Redis 저장소 엔진 — 세 자료구조를 한 엔트리로 묶는다.

키 하나는 ``_Record`` 하나이고, 그 레코드를 세 구조가 함께 가리킨다.

* ``HashMap``           키 → 레코드. "이 키 있어?" 를 평균 O(1) 에 답한다.
* ``DoublyLinkedList``  LRU 순서. 맨 앞 = 방금 쓴 키, 맨 뒤 = 가장 오래 안 쓴 키.
                        레코드가 자기 리스트 노드(``lru_node``)를 들고 있어서
                        "맨 앞으로 옮기기"·"빼기" 가 탐색 없이 O(1) 이다.
* ``MinHeap``           만료 시각 순서. 0번 칸 = 가장 먼저 만료될 키.
                        레코드가 힙 노드(``ttl_node``)를 들고 있어서 TTL 해제·변경이 O(log n) 이다.

used_memory 는 과제 공식 그대로 Σ(len(utf8(key)) + len(utf8(value))) 이고, 자료구조 오버헤드는
세지 않는다. 키를 넣고·바꾸고·지울 때마다 그 차이만큼 더하고 빼서 늘 O(1) 로 맞춘다.

시간은 ``clock`` 함수로 받는다(기본 ``time.monotonic``). 테스트는 가짜 시계를 넣어
sleep 없이 "3초 뒤" 를 만든다. monotonic 은 컴퓨터 시계를 바꿔도 뒤로 가지 않는다.
"""

import math
import time

from mini_redis.doubly_linked_list import DoublyLinkedList
from mini_redis.hash_map import HashMap
from mini_redis.min_heap import MinHeap


class OutOfMemoryError(Exception):
    """키+값 한 쌍이 maxmemory 보다 커서 저장할 수 없을 때."""


def utf8_len(text):
    """문자열을 UTF-8 로 바꿨을 때의 바이트 수. 영문 1, 한글 3."""
    return len(text.encode("utf-8"))


class _Record:
    """키 하나의 모든 정보. 세 자료구조가 같은 레코드를 공유한다."""

    __slots__ = ("key", "value", "nbytes", "lru_node", "ttl_node")

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.nbytes = utf8_len(key) + utf8_len(value)
        self.lru_node = None  # DoublyLinkedList 의 노드
        self.ttl_node = None  # MinHeap 의 노드(만료 시간이 없으면 None)


class Store:
    """String 키-값 저장소 + LRU 제거 + TTL 만료."""

    def __init__(self, clock=time.monotonic):
        self._data = HashMap()
        self._lru = DoublyLinkedList()
        self._ttl = MinHeap()
        self._clock = clock
        self.used_memory = 0
        self.maxmemory = 0  # 0 = 무제한
        self.evicted_keys = 0
        self.expired_keys = 0

    # ---- 내부: 공통 삭제·만료·제거 -------------------------------------
    def _delete_record(self, rec):
        """레코드를 해시맵·LRU 리스트·TTL 힙 세 곳에서 모두 빼고 메모리를 돌려받는다."""
        self._data.remove(rec.key)
        self._lru.remove_node(rec.lru_node)
        rec.lru_node = None
        if rec.ttl_node is not None:
            self._ttl.remove(rec.ttl_node)
            rec.ttl_node = None
        self.used_memory -= rec.nbytes

    def _is_expired(self, rec, now):
        return rec.ttl_node is not None and rec.ttl_node.priority <= now

    def purge_expired(self):
        """힙 맨 위부터 만료 시각이 지난 키를 전부 지운다(능동 만료).

        힙의 0번 칸이 늘 가장 빠른 만료라서, 맨 위가 아직 안 지났으면 나머지는 볼 필요도 없다.
        지운 키 수를 돌려준다.
        """
        now = self._clock()
        count = 0
        top = self._ttl.peek()
        while top is not None and top.priority <= now:
            self._delete_record(top.value)
            self.expired_keys += 1
            count += 1
            top = self._ttl.peek()
        return count

    def _lookup(self, key):
        """살아 있는 레코드를 찾는다. 만료됐으면 먼저 지우고 None(수동 만료).

        LRU 순서는 건드리지 않는다 — 갱신 여부는 부르는 쪽(GET·SET)이 정한다.
        """
        rec = self._data.get(key)
        if rec is None:
            return None
        if self._is_expired(rec, self._clock()):
            self._delete_record(rec)
            self.expired_keys += 1
            return None
        return rec

    def _evict_until_fits(self):
        """used_memory 가 maxmemory 이하가 될 때까지 LRU(리스트 맨 뒤)부터 지운다."""
        evicted = 0
        while self.maxmemory > 0 and self.used_memory > self.maxmemory:
            victim = self._lru.peek_back()
            if victim is None:
                break
            self._delete_record(victim.data)
            self.evicted_keys += 1
            evicted += 1
        return evicted

    # ---- String 명령 --------------------------------------------------
    def set(self, key, value):
        """키에 값을 저장한다. 기존 TTL 은 지우고, LRU 맨 앞으로 보낸다.

        한 쌍이 maxmemory 자체보다 크면 저장하지 않고 OutOfMemoryError.
        저장 뒤 used_memory > maxmemory 면 LRU 부터 제거한다. 제거한 키 수를 돌려준다.
        """
        nbytes = utf8_len(key) + utf8_len(value)
        if self.maxmemory > 0 and nbytes > self.maxmemory:
            raise OutOfMemoryError(key)
        rec = self._lookup(key)
        if rec is None:
            rec = _Record(key, value)
            rec.lru_node = self._lru.insert_front(rec)
            self._data.put(key, rec)
            self.used_memory += rec.nbytes
        else:
            self.used_memory += nbytes - rec.nbytes
            rec.value = value
            rec.nbytes = nbytes
            if rec.ttl_node is not None:  # 덮어쓰면 TTL 초기화
                self._ttl.remove(rec.ttl_node)
                rec.ttl_node = None
            self._lru.move_to_front(rec.lru_node)
        return self._evict_until_fits()

    def get(self, key):
        """값을 돌려준다. 없거나 만료면 None. 성공했을 때만 LRU 를 갱신한다."""
        rec = self._lookup(key)
        if rec is None:
            return None
        self._lru.move_to_front(rec.lru_node)
        return rec.value

    def delete(self, key):
        """키를 지운다. 지웠으면 True."""
        rec = self._lookup(key)
        if rec is None:
            return False
        self._delete_record(rec)
        return True

    def exists(self, key):
        """키가 살아 있으면 True. LRU 는 갱신하지 않는다."""
        return self._lookup(key) is not None

    def dbsize(self):
        """현재 키 개수(만료 키를 먼저 치운 뒤)."""
        self.purge_expired()
        return self._data.size()

    def keys(self):
        """전체 키 list. 순서 = LRU 리스트의 뒤(가장 오래 안 씀) → 앞(가장 최근)."""
        self.purge_expired()
        out = self.lru_order()
        out.reverse()  # 다음에 쫓겨날 키가 1번에 오게
        return out

    # ---- 메모리 -------------------------------------------------------
    def config_set_maxmemory(self, nbytes):
        """maxmemory 를 바꾼다(0 = 무제한). 줄였으면 바로 LRU 제거로 맞춘다."""
        if nbytes < 0:
            raise ValueError("maxmemory must be >= 0")
        self.maxmemory = nbytes
        return self._evict_until_fits()

    # ---- TTL ----------------------------------------------------------
    def expire(self, key, seconds):
        """만료 시간을 ``seconds`` 초 뒤로 정한다. 키가 없으면 False.

        seconds <= 0 이면 즉시 만료(삭제)하고 True.
        """
        rec = self._lookup(key)
        if rec is None:
            return False
        if seconds <= 0:
            self._delete_record(rec)
            return True
        expire_at = self._clock() + seconds
        if rec.ttl_node is None:
            rec.ttl_node = self._ttl.push(expire_at, rec)
        else:
            self._ttl.update(rec.ttl_node, expire_at)
        return True

    def ttl(self, key):
        """남은 초(내림). 키 없음 -2, 만료 시간 없음 -1."""
        rec = self._lookup(key)
        if rec is None:
            return -2
        if rec.ttl_node is None:
            return -1
        # 시계를 한 번만 읽어 판단·계산을 같은 시각으로 한다. _lookup 과 여기 사이에 만료 시각이
        # 지나가면 음수(-1 = "만료 없음")가 새어 나가던 경계(OCR 지적 재현)를 막는다.
        now = self._clock()
        if rec.ttl_node.priority <= now:
            self._delete_record(rec)
            self.expired_keys += 1
            return -2
        return int(math.floor(rec.ttl_node.priority - now))

    def ttl_heap_size(self):
        """TTL 힙에 든 엔트리 수(관찰·테스트용)."""
        return self._ttl.size()

    def lru_order(self):
        """LRU 리스트를 앞(최근) → 뒤(오래됨) 순서의 키 list 로(관찰·테스트용)."""
        out = []
        for rec in self._lru:
            out.append(rec.key)
        return out
