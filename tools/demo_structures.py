"""자료구조 속을 들여다보는 시연 — README 「과제 기록」의 실행 증거를 만든다.

저장소 루트에서 ``python3 tools/demo_structures.py``. 시간에 기대지 않아 늘 같은 결과가 나온다.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mini_redis.doubly_linked_list import DoublyLinkedList  # noqa: E402
from mini_redis.hash_map import HashMap, fnv1a_32  # noqa: E402
from mini_redis.min_heap import MinHeap  # noqa: E402


def demo_hash():
    print("[1] FNV-1a 해시 → 칸 번호(버킷 8칸: hash & 7)")
    for key in ("user:1", "user:2", "user:3", "banana", "cherry", "grape"):
        h = fnv1a_32(key)
        print("  " + key.ljust(7) + " hash=" + str(h).rjust(10) + "  칸=" + str(h & 7))


def demo_chaining():
    print("[2] 충돌과 체이닝 — banana·cherry·grape 는 모두 0번 칸")
    m = HashMap(capacity=8)
    for key in ("banana", "cherry", "grape"):
        m.put(key, key.upper())
    print("  칸별 개수:", m.bucket_lengths())
    print("  get('cherry') =", m.get("cherry"), "/ 0번 칸 줄을 따라가며 키를 비교해 찾았다")


def demo_resize():
    print("[3] 로드 팩터 0.75 초과 → 버킷 2배")
    m = HashMap(capacity=8)
    for i in range(1, 8):
        m.put("k" + str(i), i)
        print(
            "  키 "
            + str(m.size())
            + "개  버킷 "
            + str(m.capacity()).rjust(2)
            + "칸  로드 팩터 "
            + format(m.load_factor(), ".3f")
        )


def demo_lru():
    print("[4] LRU 리스트 — 앞 = 최근, 뒤 = 가장 오래됨(다음 희생자)")
    lru = DoublyLinkedList()
    nodes = []
    for key in ("user:1", "user:2", "user:3"):
        nodes.append(lru.insert_front(key))
        print("  SET " + key + "   →", lru.to_list())
    lru.move_to_front(nodes[0])
    print("  GET user:1   →", lru.to_list(), "(user:1 을 맨 앞으로, O(1))")
    print("  쫓겨날 키     →", lru.peek_back().data)


def demo_heap():
    print("[5] 최소 힙 — 만료 시각이 가장 빠른 키가 0번 칸")
    heap = MinHeap()
    for key, sec in (("session", 30), ("otp", 3), ("cache", 10), ("token", 5)):
        heap.push(sec, key)
        top = heap.peek()
        print("  push " + key.ljust(8) + str(sec).rjust(2) + "초 → 맨 위: " + top.value)
    order = []
    while heap.size():
        node = heap.pop()
        order.append(node.value + "(" + str(node.priority) + ")")
    print("  pop 순서:", " → ".join(order))


if __name__ == "__main__":
    demo_hash()
    demo_chaining()
    demo_resize()
    demo_lru()
    demo_heap()
