# 📚 스택 · 큐 · 덱 — 보너스 2 정리

> 🧒 **쉽게 말하면** — 셋 다 「줄」이다. 차이는 **어느 쪽으로 넣고 어느 쪽으로 빼느냐** 하나뿐이다.
> 접시 더미(스택)는 위에만 올리고 위에서만 꺼낸다. 매표소 줄(큐)은 뒤에 서고 앞에서 빠진다.
> 양쪽 문이 있는 터널(덱)은 앞뒤 어디로든 넣고 뺄 수 있다.

이 문서는 Mini Redis 에서 만든 `DoublyLinkedList`(`mini_redis/doubly_linked_list.py`) 하나로
세 가지를 모두 만들 수 있다는 것을 보이고, 실제로 어디에 썼는지를 적는다.

## 1. 한눈에 비교

| 구조 | 규칙 | 넣기 | 빼기 | 일상 예 | 프로그램 예 |
|---|---|---|---|---|---|
| 스택(Stack) | LIFO — 나중에 넣은 것이 먼저 나온다 | push(위) | pop(위) | 접시 더미, 웹 브라우저 뒤로 가기 | 함수 호출 스택, 되돌리기(Undo), 괄호 짝 검사 |
| 큐(Queue) | FIFO — 먼저 넣은 것이 먼저 나온다 | enqueue(뒤) | dequeue(앞) | 매표소 줄, 프린터 대기열 | 작업 대기열, 메시지 배달, BFS(너비 우선 탐색) |
| 덱(Deque) | 양쪽 끝 모두 넣고 뺄 수 있다 | 앞·뒤 | 앞·뒤 | 양쪽 문이 있는 터널 | 최근 N개 기록, 슬라이딩 윈도, LRU 캐시 |

```mermaid
flowchart LR
    subgraph S["스택 — 한쪽 끝만"]
        direction TB
        s3["3 ← 넣기·빼기"] --- s2["2"] --- s1["1"]
    end
    subgraph Q["큐 — 뒤로 넣고 앞으로 뺀다"]
        direction LR
        qout(["빼기 ←"]) --- q1["1"] --- q2["2"] --- q3["3"] --- qin(["← 넣기"])
    end
    subgraph D["덱 — 양쪽 다"]
        direction LR
        d0(["넣기·빼기 ⇄"]) --- d1["1"] --- d2["2"] --- d3["3"] --- d4(["⇄ 넣기·빼기"])
    end
```

## 2. 이중 연결 리스트 하나로 셋 다 만든다

이중 연결 리스트는 양 끝에서 넣고 빼는 것이 모두 O(1) 이다. 그래서 그 자체가 **덱**이고,
한쪽만 쓰면 스택, 넣는 쪽과 빼는 쪽을 나누면 큐가 된다.

| 하고 싶은 일 | 스택 | 큐 | 덱 |
|---|---|---|---|
| 넣기 | `insert_front(x)` | `insert_back(x)` | `insert_front` / `insert_back` |
| 빼기 | `remove_front()` | `remove_front()` | `remove_front` / `remove_back` |
| 빼지 않고 보기 | `peek_front()` | `peek_front()` | `peek_front` / `peek_back` |
| 시간 복잡도 | 전부 O(1) | 전부 O(1) | 전부 O(1) |

아래는 실제로 돌려 본 짧은 확인이다(저장소 루트에서 실행).

```bash
# 이중 연결 리스트로 스택·큐를 흉내 낸다
python3 -c "
from mini_redis.doubly_linked_list import DoublyLinkedList
stack = DoublyLinkedList()
for x in 'ABC': stack.insert_front(x)
print('stack pop:', stack.remove_front(), stack.remove_front(), stack.remove_front())
queue = DoublyLinkedList()
for x in 'ABC': queue.insert_back(x)
print('queue pop:', queue.remove_front(), queue.remove_front(), queue.remove_front())
"
```

실행 결과 — 스택은 넣은 반대 순서(C B A), 큐는 넣은 순서(A B C)로 나온다.

```text
stack pop: C B A
queue pop: A B C
```

### 왜 파이썬 list 로 큐를 만들면 느린가

`list.pop(0)` 은 맨 앞을 빼고 나머지 원소를 전부 한 칸씩 당기므로 O(n) 이다. 원소가 10만 개면
한 번 뺄 때마다 10만 번 옮긴다. 연결 리스트는 포인터 두 개만 바꾸므로 원소 수와 상관없이 O(1) 이다.
(파이썬 표준 라이브러리에는 `collections.deque` 가 이 문제를 푼 덱이 있지만, 이 과제는 `collections`
사용이 금지라서 직접 만든 연결 리스트를 쓴다.)

## 3. Mini Redis 안에서 실제로 쓰인 곳

| 쓰인 곳 | 어떤 구조로 | 파일 · 메서드 | 왜 그 구조인가 |
|---|---|---|---|
| LRU 추적 | **덱**처럼 — 앞에 넣고(최근 사용), 뒤에서 뺀다(가장 오래됨). 가운데 노드도 앞으로 옮긴다 | `store.py` `Store.set`·`get`·`_evict_until_fits` | 앞·뒤·가운데 어디서든 O(1) 로 넣고 빼야 해서 |
| Pub/Sub 우편함(보너스 5) | **큐** — 뒤에 넣고 앞에서 꺼낸다 | `pubsub.py` `PubSub.publish`(insert_back) · `Subscriber.drain`(remove_front) | 먼저 발행된 메시지가 먼저 보여야 해서(FIFO) |
| 해시맵 버킷(체이닝) | 단순 목록 — 뒤에 매달고 훑는다 | `hash_map.py` `HashMap.put` | 충돌한 키를 개수 제한 없이 매달아야 해서 |

## 4. 스택은 어디에 쓸 수 있었나 (이번에는 만들지 않음)

* **커맨드 히스토리 되돌리기** — 실행한 명령을 스택에 쌓아 두면 「방금 것부터 하나씩 취소」가 된다.
* **명령 파서의 괄호·따옴표 짝 검사** — 여는 기호를 push, 닫는 기호에서 pop 해 짝이 맞는지 본다.
  Mini Redis 는 큰따옴표 한 종류만 다뤄서 스택 없이 「열림/닫힘」 상태 하나로 충분했다(`commands.py` `tokenize`).

## 5. 정리

* 스택·큐·덱은 **넣고 빼는 방향의 규칙**이 다를 뿐, 같은 이중 연결 리스트로 모두 O(1) 에 만들 수 있다.
* Mini Redis 에서는 LRU 가 덱처럼, Pub/Sub 우편함이 큐처럼 이 리스트를 쓴다.
* 내장 `list` 의 맨 앞 삭제는 O(n) 이라 큐로는 맞지 않는다 — 연결 리스트를 직접 만든 이유 중 하나다.
