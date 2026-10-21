<div align="center">

# 🧠 Mini Redis

### 정보를 엄청 빠르게 찾아주는 작은 저장소 — 해시맵 · 이중 연결 리스트 · 최소 힙을 밑바닥부터

![Mission](https://img.shields.io/badge/Mission-B5--1%20%C2%B7%20185008-222222)
![Python](https://img.shields.io/badge/Python-3.8%2B%20(3.8.20%20%C2%B7%203.14.8%20tested)-3776AB?logo=python&logoColor=white)
![Stdlib](https://img.shields.io/badge/Dependencies-stdlib%20only-6A6A6A)
![Tests](https://img.shields.io/badge/unittest-83%20passed-2EA44F)
![Forbidden](https://img.shields.io/badge/dict%20%C2%B7%20set%20%C2%B7%20collections-0%20uses-FF385C)
![Bonus](https://img.shields.io/badge/Bonus-2%2F5%20(%232%20%C2%B7%20%235)-FF385C)

경남 AI/SW 기초 · 자료구조와 알고리즘

| 🗄️ 해시맵 = 사물함 | 🚶 이중 연결 리스트 = 줄 서기 | ⏰ 최소 힙 = 알람 시계 더미 |
|:---:|:---:|:---:|
| 키 이름으로 칸 번호를 계산해<br>바로 그 칸을 연다 | 방금 쓴 키는 맨 앞으로,<br>꽉 차면 맨 뒤부터 내보낸다 | 가장 먼저 울릴 알람이<br>늘 맨 위에 있다 |
| `GET` · `SET` 평균 **O(1)** | LRU 갱신·제거 **O(1)** | 가장 빠른 만료 찾기 **O(1)**, 넣기·빼기 **O(log n)** |

</div>

---

## 🧒 쉽게 말하면

> 학교 복도에 **사물함**이 줄지어 있다. 사물함 이름표(키)를 정해진 공식에 넣으면 칸 번호가 나와서, 복도 끝부터 하나씩 열어 보지 않고 **바로 그 칸**을 연다. 이게 **해시맵**이다.
> 사물함 수가 정해져 있으니 꽉 차면 누군가의 짐을 빼야 한다. 그래서 짐을 쓸 때마다 **줄 맨 앞**으로 세우고, 자리가 모자라면 **줄 맨 뒤**(가장 오래 안 쓴 사람)부터 내보낸다. 이게 **LRU** 이고, 줄은 **이중 연결 리스트**로 만든다.
> 어떤 짐에는 「3초 뒤에 버려 주세요」 **알람 시계**가 붙어 있다. 알람 시계들을 **가장 먼저 울릴 것이 맨 위**에 오게 쌓아 두면, 맨 위 하나만 보면 된다. 이게 **최소 힙**이고, 알람이 울린 짐은 사라진다(**TTL**).

이 프로그램은 실제 **Redis**(전 세계에서 많이 쓰는 「메모리 속 키-값 저장소」)의 핵심을 파이썬으로 작게 다시 만든 것이다.
파이썬이 원래 주는 `dict`(사전)·`set`(집합)·`collections` 를 **하나도 쓰지 않고**, 사물함·줄·알람 더미를 전부 직접 만들었다.

| 하고 싶은 일 | 치는 명령 | 안에서 쓰는 자료구조 |
|---|---|---|
| 저장 · 꺼내기 · 지우기 | `SET` `GET` `DEL` `EXISTS` `DBSIZE` `KEYS` | 해시맵(+ LRU 줄 갱신) |
| 메모리 한도 정하기 · 보기 | `CONFIG SET maxmemory` `INFO memory` | 이중 연결 리스트(LRU 제거) |
| 유효 기간 정하기 · 보기 | `EXPIRE` `TTL` | 최소 힙 |

> [!TIP]
> **처음이면 [준비물](#-준비물) → [따라 하기](#-따라-하기) 두 절만 보면 된다.** 그 아래 1~5절은 과제 채점용 기록(어떻게 만들었나·지킨 근거)이다.

## 📚 목차
- 처음 하는 사람: [쉽게 말하면](#-쉽게-말하면) · [준비물](#-준비물) · [따라 하기](#-따라-하기) · [용어 사전](#-용어-사전)
- 과제 기록: [1. 자료구조](#1-기본-자료구조-직접-구현) · [2. String 명령](#2-string-명령) · [3. 메모리와 LRU](#3-메모리-관리와-lru-자동-제거) · [4. TTL](#4-ttl-관리-힙-기반) · [5. 에러와 CLI](#5-에러-처리-표준과-cli) · [제약 근거](#-제약-사항을-지킨-근거) · [파일 구성](#-파일-구성) · [보너스](#-보너스) · [해석한 점](#-해석한-점) · [설명](#-설명)

## 🧰 준비물
아무것도 몰라도 된다. 아래 세 가지만 있으면 된다.

| 필요한 것 | 어떻게 확인하나 | 없으면 |
|---|---|---|
| 💻 컴퓨터 1대 | Windows · macOS · Linux 아무거나 | — |
| ⌨️ 터미널(글자로 명령을 치는 창) | Windows: 시작 메뉴에서 `PowerShell` 검색 · macOS: `⌘ + Space` → `터미널` · Linux: `Ctrl + Alt + T` | 모든 컴퓨터에 이미 들어 있다 |
| 🐍 Python 3.8 이상 | 터미널에 `python3 --version`(Windows 는 `python --version`) → `Python 3.12.4` 처럼 3.8 이상 숫자가 나오면 OK | [python.org](https://www.python.org/downloads/) 에서 받아 설치. Windows 는 설치 첫 화면의 **「Add python.exe to PATH」를 꼭 체크** |

- 추가로 설치할 것(라이브러리)은 **없다**. 파이썬에 처음부터 들어 있는 기능만 쓴다(`math`·`time`·`sys` 정도).
- 이 문서의 명령은 macOS·Linux 기준으로 `python3` 라고 썼다. **Windows 에서는 `python3` 대신 `python` 이라고 친다.**
- 이 저장소는 Linux 에서 Python **3.14.8** 로 만들고, 같은 테스트를 Python **3.8.20** 에서도 돌려 83개 모두 통과했다.

## 🚶 따라 하기
천천히 해도 15분이면 끝난다. 각 단계마다 **칠 것 → 나와야 하는 화면 → 무슨 뜻인지** 순서로 적었다.

1. **파일을 받는다.**
   GitHub 저장소 페이지에서 초록색 **[Code]** 버튼 → **[Download ZIP]** 을 누르고, 받은 ZIP 파일의 압축을 푼다.
   Git 을 쓸 줄 알면 `git clone <저장소 주소>` 도 된다. (지금은 GitHub 에 올리기 전 초안이라, 올린 뒤 이 자리에 주소가 들어간다.)

2. **터미널에서 그 폴더로 들어간다.** `cd ` 까지 치고(뒤에 빈칸 하나), 압축을 푼 폴더를 터미널 창으로 **끌어다 놓으면** 경로가 자동으로 써진다. 그다음 Enter.
   들어왔는지 확인하려고 파일 목록을 본다.
   ```bash
   # 파일 목록 보기 (Windows PowerShell 에서도 ls 가 된다)
   ls
   ```
   👀 아래 이름들이 보이면 성공이다(순서·모양은 운영체제마다 조금 다르다).
   ```text
   main.py  mini_redis  README.md  STACK_QUEUE_DEQUE.md  tests  tools
   ```
   🆘 `main.py` 가 안 보이면 다른 폴더에 있는 것이다. 1단계에서 압축 푼 폴더를 다시 끌어다 놓는다.

3. **프로그램을 켠다.**
   ```bash
   # Mini Redis 실행 (Windows 는 python main.py)
   python3 main.py
   ```
   👀 아래처럼 `mini-redis>` 가 나오고 커서가 깜빡이면 성공이다. 이제부터 이 뒤에 명령을 친다.
   ```text
   mini-redis>
   ```
   🆘 `python3: command not found`(또는 `'python3'은(는) … 아닙니다`)가 나오면 `python main.py` 로 다시 쳐 본다. 그래도 안 되면 준비물 표대로 Python 을 설치한다.

4. **저장하고, 꺼내고, 지워 본다.** `mini-redis>` 뒤에 한 줄씩 치고 Enter. (아래 화면에서 `mini-redis>` 뒤가 내가 친 것, 그 아래 줄이 프로그램의 답이다.)
   ```text
   mini-redis> SET name "Mini Redis"
   OK
   mini-redis> GET name
   "Mini Redis"
   mini-redis> EXISTS name
   (integer) 1
   mini-redis> EXISTS nobody
   (integer) 0
   mini-redis> DBSIZE
   (integer) 1
   mini-redis> DEL name
   (integer) 1
   mini-redis> GET name
   (nil)
   mini-redis> exit
   ```
   💬 무슨 뜻? `SET` 은 「`name` 이라는 사물함에 `Mini Redis` 를 넣어」, `GET` 은 「꺼내 보여 줘」다. `EXISTS` 는 있으면 1, 없으면 0. `DBSIZE` 는 사물함이 몇 개 찼는지. `DEL` 로 지운 뒤에 `GET` 하면 비었다는 뜻의 `(nil)` 이 나온다. `exit` 로 프로그램을 끈다.
   🆘 `"Mini Redis"` 처럼 **빈칸이 든 값은 큰따옴표로 감싸야** 한 덩어리로 들어간다. 따옴표를 하나만 치면 `(error) ERR Protocol error: unbalanced quotes in request` 가 나온다.

5. **과제의 「결과 예시」를 그대로 따라 한다 — 메모리가 모자라면 오래된 것부터 내보내기.** 다시 `python3 main.py` 로 켜고 아래를 친다.
   ```text
   mini-redis> CONFIG SET maxmemory 30
   OK
   mini-redis> SET user:1 "Alice"
   OK
   mini-redis> SET user:2 "Bob"
   OK
   mini-redis> SET user:3 "Charlie"
   OK
   mini-redis> GET user:1
   (nil)
   mini-redis> INFO memory
   used_memory:22
   maxmemory:30
   evicted_keys:1
   mini-redis> KEYS
   1. "user:2"
   2. "user:3"
   ```
   💬 무슨 뜻? 메모리 한도를 **30 바이트**로 정했다. 키와 값의 글자 수(바이트)를 더하면 `user:1`+`Alice` = 6+5 = 11, `user:2`+`Bob` = 9, `user:3`+`Charlie` = 13 이라 셋을 다 넣으면 **33 > 30** 이 된다.
   그래서 **가장 오래 안 쓴** `user:1` 이 자동으로 쫓겨났다(`evicted_keys:1`). 남은 건 9 + 13 = **22** 바이트다. 따옴표는 값에 들어가지 않는다(`"Alice"` 는 5바이트).
   `KEYS` 는 **다음에 쫓겨날 순서(가장 오래 안 쓴 것부터)** 로 보여 준다.

6. **(5단계에 이어서) 3초 뒤에 사라지게 한다.** 프로그램을 끄지 말고 이어서 친다.
   ```text
   mini-redis> EXPIRE user:2 3
   (integer) 1
   mini-redis> TTL user:2
   (integer) 2
   ```
   그다음 **3초 넘게 기다렸다가** 아래 두 줄을 친다.
   ```text
   mini-redis> GET user:2
   (nil)
   mini-redis> TTL user:2
   (integer) -2
   mini-redis> exit
   ```
   💬 무슨 뜻? `EXPIRE user:2 3` = 「`user:2` 에 3초짜리 알람을 붙여」. `TTL` 은 **남은 시간(초)** 이다. 치는 사이에 시간이 조금 흘러 2.9초쯤 남았고, 소수점은 버려서 `2` 로 보인다.
   3초가 지나면 알람이 울려 `user:2` 가 사라졌으니 `GET` 은 `(nil)`, `TTL` 은 「그런 키 없음」이라는 뜻의 `-2` 다. (만료 시간이 없는 키는 `-1` 이다.)
   🆘 `TTL` 이 `1` 이나 `0` 으로 나와도 정상이다 — `EXPIRE` 와 `TTL` 사이에 1초 넘게 걸리면 그만큼 줄어든다.

   > [!NOTE]
   > macOS·Linux 에서는 손으로 치지 않고 **5~6단계를 한 번에** 확인할 수도 있다. 앞부분을 넣고 → 3.1초 쉬고 → 뒷부분을 넣는다. 화면이 5·6단계와 똑같이 나온다(파일·파이프로 넣으면 친 명령도 프롬프트 뒤에 대신 찍어 준다).
   > ```bash
   > # 5~6단계를 자동으로 (macOS·Linux 전용)
   > { printf 'CONFIG SET maxmemory 30\nSET user:1 "Alice"\nSET user:2 "Bob"\nSET user:3 "Charlie"\nGET user:1\nINFO memory\nKEYS\nEXPIRE user:2 3\nTTL user:2\n'; sleep 3.1; printf 'GET user:2\nTTL user:2\nexit\n'; } | python3 main.py
   > ```

7. **일부러 틀려 본다.** 다시 `python3 main.py` 로 켜고 친다.
   ```text
   mini-redis> CONFIG SET maxmemory abc
   (error) ERR value is not an integer or out of range
   mini-redis> GET
   (error) ERR wrong number of arguments for 'GET' command
   mini-redis> HELLO
   (error) ERR unknown command 'HELLO'
   mini-redis> CONFIG SET maxmemory 10
   OK
   mini-redis> SET greeting "hello, world"
   (error) OOM command not allowed when used_memory > 'maxmemory'
   mini-redis> exit
   ```
   💬 무슨 뜻? 차례대로 ① 숫자 자리에 글자를 넣음 ② `GET` 뒤에 키를 안 줌 ③ 없는 명령 ④ 한도를 10바이트로 줄인 뒤 ⑤ 혼자서 20바이트(8+12)인 값을 넣으려 함 → **아예 저장하지 않고** 메모리 초과(OOM) 오류. 어떤 경우에도 프로그램은 꺼지지 않고 다음 명령을 기다린다.

8. **테스트를 돌린다 — 내가 본 화면이 우연이 아니라는 증거.** `exit` 로 끈 뒤 같은 폴더에서 친다.
   ```bash
   # 자동 테스트 83개 실행
   python3 -m unittest
   ```
   👀 마지막이 이렇게 나오면 성공이다(걸린 시간은 컴퓨터마다 다르다).
   ```text
   ...................................................................................
   ----------------------------------------------------------------------
   Ran 83 tests in 0.074s

   OK
   ```
   💬 점 하나가 테스트 하나다. 위 5~7단계 화면(가짜 시계로 3초를 기다리지 않고 확인), 자료구조 하나하나, 오류 문구까지 전부 검사한다.

9. **「`dict`·`set`·`collections` 를 안 썼다」를 확인한다.**
   ```bash
   # 금지 자료형 검사기 실행
   python3 tools/check_no_builtin_collections.py
   ```
   👀 위반이 0건이면 성공이다.
   ```text
   검사한 파일 21개, 위반 0건
   ```
   💬 파이썬 코드를 문법 나무(AST)로 읽어 `{}`·`dict()`·`set()`·`import collections` 같은 것이 한 군데라도 있으면 줄 번호를 찍는다. 자세한 건 [제약 근거](#-제약-사항을-지킨-근거).

10. **끝!** 여기까지 했으면 이 과제가 하는 일을 다 본 것이다. 속이 궁금하면 `python3 tools/demo_structures.py` 로 사물함 칸 번호·줄·알람 더미가 움직이는 모습을 볼 수 있다([1절](#1-기본-자료구조-직접-구현)에 결과가 있다).

---

## 1. 기본 자료구조 직접 구현

> 🧒 사물함(해시맵)·줄(이중 연결 리스트)·알람 더미(최소 힙)를 파이썬이 주는 완제품 없이 **부품부터** 만들었다. 세 개는 각각 다른 파일이다.

| 자료구조 | 파일 | 과제가 정한 메서드(이름 그대로) | 복잡도 |
|---|---|---|---|
| 이중 연결 리스트 | [`mini_redis/doubly_linked_list.py`](mini_redis/doubly_linked_list.py) | `Node(prev, next, data)` · `insert_front` · `insert_back` · `remove_front` · `remove_back` · `remove_node` · `move_to_front` | 모두 O(1) |
| 해시맵(체이닝) | [`mini_redis/hash_map.py`](mini_redis/hash_map.py) | `put` · `get` · `remove` · `contains` · `keys` · `size` | 평균 O(1), `keys` O(n) |
| 최소 힙 | [`mini_redis/min_heap.py`](mini_redis/min_heap.py) | `push` · `pop` · `peek` · `size` · `_heapify_up` · `_heapify_down` | `peek` O(1), 나머지 O(log n) |

세 구조는 [`mini_redis/store.py`](mini_redis/store.py) 에서 **키 하나 = 레코드 하나**를 함께 가리킨다. 레코드가 자기 리스트 노드와 힙 노드를 들고 있어서, 어느 구조에서 빼든 **찾아다니지 않는다**.

```mermaid
flowchart LR
    CMD["SET user:1 Alice"] --> HM["HashMap<br/>키 → 레코드<br/>(사물함)"]
    HM --> R["레코드<br/>key · value · nbytes"]
    R -- "lru_node" --> L["DoublyLinkedList<br/>앞 = 최근 · 뒤 = 오래됨<br/>(줄)"]
    R -- "ttl_node" --> H["MinHeap<br/>0번 칸 = 가장 빠른 만료<br/>(알람 더미)"]
    L -. "꽉 차면 맨 뒤부터 제거" .-> R
    H -. "시간 지나면 맨 위부터 제거" .-> R
```

### 1-1. 이중 연결 리스트
> 🧒 사람마다 「내 앞 사람」「내 뒤 사람」만 기억하는 줄. 누가 빠져도 앞뒤 두 사람이 서로를 가리키게만 바꾸면 끝이다.

- `Node` 는 `prev`·`next`·`data` 세 필드다. `__slots__` 로 필드를 고정해 인스턴스마다 숨은 사전(`__dict__`)도 만들지 않는다(테스트 `test_node_has_no_instance_dict`).
- 양 끝에 데이터가 없는 **보초 노드**(head·tail)를 둬서 「비었나?」「맨 앞인가?」 분기 없이 포인터 4개만 바꾼다(`_link_after`·`_unlink`).
- 삽입 메서드는 **만든 노드를 돌려준다**. 저장소가 그 노드를 기억해 두었다가 `move_to_front(node)`·`remove_node(node)` 를 탐색 없이 O(1) 로 부른다. 이게 LRU 가 O(1) 인 이유다.
- 크기는 셀 때마다 세지 않고 `_size` 카운터로 유지한다.
- 노드는 자기가 매달린 리스트(`owner`)를 기억한다. 그래서 다른 리스트의 노드나 이미 빠진 노드를 `remove_node`·`move_to_front` 에 넘기면 두 리스트를 망가뜨리는 대신 `ValueError` 로 거부한다(O(1) 확인, OCR 리뷰에서 나온 지적을 재현해 고침 — `test_foreign_node_rejected`).

### 1-2. 해시맵 — 해시 함수와 체이닝
> 🧒 이름표 글자를 공식에 넣어 칸 번호를 얻는다. 두 이름이 같은 칸 번호를 받으면(충돌) 그 칸 안에 **줄을 세워** 같이 넣는다.

- **해시 함수 = FNV-1a 32비트(직접 구현)**: 키를 UTF-8 바이트로 바꾼 뒤 바이트마다 `h ^= byte` → `h = (h × 16777619) mod 2³²`. 시작값은 2166136261. 파이썬 내장 `hash()` 는 쓰지 않는다(검사기가 막는다).
  XOR 로 바이트를 섞고 큰 소수를 곱해 비트를 퍼뜨리므로 `user:1`·`user:2` 처럼 한 글자만 달라도 값이 크게 바뀐다. 공개 테스트 벡터(`""`, `"a"`, `"foobar"`)로 값을 검증했다.
- **칸 번호** = `hash & (capacity − 1)`. 버킷 수를 늘 2의 거듭제곱(8, 16, 32 …)으로 유지해서 나머지 연산 대신 비트 AND 로 구한다.
- **체이닝**: 버킷 하나가 `DoublyLinkedList` 다(1-1 을 다시 씀). 같은 칸에 온 엔트리는 그 리스트 뒤에 매달고, 찾을 때는 그 줄만 따라가며 키를 비교한다.
- **확장**: `put` 후 `원소 수 / 버킷 수 > 0.75` 이면 버킷 배열을 2배로 만들고 전부 다시 넣는다(rehash). 줄이 길어지지 않게 해서 평균 O(1) 을 지킨다.
- 버킷 배열은 `[None] * capacity` 로 만든 **고정 길이 list** 이고 칸 번호로만 접근한다. 빈 칸은 `None`, 처음 쓸 때 리스트를 만든다.

시연 스크립트로 실제 칸 번호·충돌·확장을 찍었다.

```bash
# 해시·체이닝·확장·LRU·힙 시연 (저장소 루트에서)
python3 tools/demo_structures.py
```

<details>
<summary>실행 결과 전체 (클릭)</summary>

이 출력은 시간과 무관해서 누가 돌려도 똑같다.

```text
[1] FNV-1a 해시 → 칸 번호(버킷 8칸: hash & 7)
  user:1  hash=1830439627  칸=3
  user:2  hash=1847217246  칸=6
  user:3  hash=1863994865  칸=1
  banana  hash=3649609552  칸=0
  cherry  hash=1232791672  칸=0
  grape   hash=2893541840  칸=0
[2] 충돌과 체이닝 — banana·cherry·grape 는 모두 0번 칸
  칸별 개수: [3, 0, 0, 0, 0, 0, 0, 0]
  get('cherry') = CHERRY / 0번 칸 줄을 따라가며 키를 비교해 찾았다
[3] 로드 팩터 0.75 초과 → 버킷 2배
  키 1개  버킷  8칸  로드 팩터 0.125
  키 2개  버킷  8칸  로드 팩터 0.250
  키 3개  버킷  8칸  로드 팩터 0.375
  키 4개  버킷  8칸  로드 팩터 0.500
  키 5개  버킷  8칸  로드 팩터 0.625
  키 6개  버킷  8칸  로드 팩터 0.750
  키 7개  버킷 16칸  로드 팩터 0.438
[4] LRU 리스트 — 앞 = 최근, 뒤 = 가장 오래됨(다음 희생자)
  SET user:1   → ['user:1']
  SET user:2   → ['user:2', 'user:1']
  SET user:3   → ['user:3', 'user:2', 'user:1']
  GET user:1   → ['user:1', 'user:3', 'user:2'] (user:1 을 맨 앞으로, O(1))
  쫓겨날 키     → user:2
[5] 최소 힙 — 만료 시각이 가장 빠른 키가 0번 칸
  push session 30초 → 맨 위: session
  push otp      3초 → 맨 위: otp
  push cache   10초 → 맨 위: otp
  push token    5초 → 맨 위: otp
  pop 순서: otp(3) → token(5) → cache(10) → session(30)
```

</details>

- `[2]` 가 체이닝이다. 세 키가 모두 0번 칸 한 줄에 매달렸고, 그래도 `get` 은 정확한 값을 찾는다. 테스트 `test_chaining_with_full_collision` 은 **모든 키를 0번 칸으로 보내는 최악의 해시**로 50개를 넣고 빼도 맞는지 확인한다.
- `[3]` 에서 키 6개(0.75 = 「초과」 아님)까지는 8칸, 7개째(0.875)에 16칸으로 늘었다.

### 1-3. 최소 힙
> 🧒 알람 시계 더미에서 **가장 먼저 울릴 시계가 늘 맨 위**에 오도록, 새 시계를 넣을 때마다 위로 올려 보내고 맨 위를 뺄 때마다 아래로 정리한다.

- 완전 이진 트리를 배열로 표현한다. `i` 번 칸의 부모는 `(i−1)//2`, 자식은 `2i+1`·`2i+2`. 규칙은 「부모 ≤ 자식」 하나.
- `push` = 맨 끝에 넣고 `_heapify_up`(부모보다 작으면 자리 바꾸며 위로). `pop` = 0번을 빼고 맨 끝 원소를 0번에 놓은 뒤 `_heapify_down`(더 작은 자식과 바꾸며 아래로). 트리 높이만큼만 움직이니 O(log n).
- 저장소는 `[None] * capacity` **고정 길이 배열**이고, 꽉 차면 2배 배열을 새로 만들어 옮긴다(list 의 `append`/`pop` 자동 확장에 기대지 않음).
- `push` 는 `HeapNode` 를 돌려주고, 노드는 자기 칸 번호(`index`)를 기억한다. 그래서 `remove(node)`·`update(node, 새 시각)` 를 탐색 없이 O(log n) 에 할 수 있다 → DEL·SET 덮어쓰기 때 힙에서 **바로** 빠진다(4절).
- 우선순위가 같으면 넣은 순서(`seq`)로 정해 결과가 늘 같다. 무작위 2000회 push·remove·update 뒤 힙 규칙과 정렬 순서를 확인하는 테스트가 있다(`test_random_remove_and_update_keep_invariant`).

## 2. String 명령

> 🧒 `SET`(넣기) · `GET`(꺼내기) · `DEL`(지우기) · `EXISTS`(있나?) · `DBSIZE`(몇 개?) · `KEYS`(이름 전부) 여섯 가지다.

구현: [`mini_redis/store.py`](mini_redis/store.py) `Store.set`·`get`·`delete`·`exists`·`dbsize`·`keys`, 답 모양은 [`mini_redis/commands.py`](mini_redis/commands.py) `Session._cmd_*`.

| 명령 | 답 | LRU 갱신 | 규칙 |
|---|---|---|---|
| `SET key value` | `OK` | ✅ 맨 앞으로 | 새 키면 리스트 앞에 넣고, 있던 키면 값 교체 + **TTL 삭제** + 맨 앞으로 |
| `GET key` | `"value"` / `(nil)` | ✅ **성공했을 때만** | 만료된 키는 먼저 지우고 `(nil)`, 이때는 LRU 를 건드리지 않음 |
| `DEL key` | `(integer) 1` / `0` | — | 해시맵·LRU 리스트·TTL 힙 **세 곳 모두**에서 빼고 used_memory 차감 |
| `EXISTS key` | `(integer) 1` / `0` | ❌ | 읽기만 한다(테스트 `test_exists_does_not_refresh_lru`) |
| `DBSIZE` | `(integer) N` | — | 해시맵 `size()` — O(1) |
| `KEYS` | `1. "k"` … / `(empty array)` | — | 순서 = LRU 의 **가장 오래된 것부터**(다음에 쫓겨날 키가 1번) |

실행 증거는 [따라 하기 4단계](#-따라-하기) 화면이다.

## 3. 메모리 관리와 LRU 자동 제거

> 🧒 사물함 전체 크기(maxmemory)를 정해 두고, 넘치면 **줄 맨 뒤 사람**부터 내보낸다. 내보낸 사람 수는 `evicted_keys` 에 센다.

- **used_memory 공식**: `Σ( len(utf8(key)) + len(utf8(value)) )`. 노드·포인터·버킷 같은 자료구조 크기는 세지 않는다. 키를 넣고·바꾸고·지울 때마다 **차이만큼만** 더하고 빼서 늘 O(1) 로 맞는다. 한글은 한 글자에 3바이트다(`SET 과일 "사과"` → 6+6 = 12, 테스트 `test_korean_value_round_trip`).
- `CONFIG SET maxmemory N`: 0 이상의 정수, `0` = 무제한. 음수·글자는 정수 오류. (`CONFIG GET maxmemory` 도 된다.)
- `INFO memory`: `used_memory:` · `maxmemory:` · `evicted_keys:` 세 줄.
- **제거 규칙**: `maxmemory > 0` 이고 SET 뒤 `used_memory > maxmemory` 면, 이하가 될 때까지 리스트 **맨 뒤**(가장 오래 안 쓴 키)를 지운다(`Store._evict_until_fits`).
- **단일 엔트리 초과**: 키+값 한 쌍이 maxmemory 보다 크면 **저장하지 않고** OOM 오류. 기존 키를 덮어쓰려던 경우에도 옛 값이 그대로 남는다(`test_oom_on_overwrite_keeps_old_value`).

```mermaid
flowchart TD
    A["SET key value"] --> B{"키+값 바이트 > maxmemory?<br/>(maxmemory > 0 일 때)"}
    B -- "예" --> OOM["(error) OOM …<br/>저장 안 함"]
    B -- "아니오" --> C{"이미 있는 키?"}
    C -- "예" --> D["값 교체 · used_memory 차이 반영<br/>TTL 삭제 · 리스트 맨 앞으로"]
    C -- "아니오" --> E["레코드 생성 · 해시맵에 put<br/>리스트 맨 앞에 insert_front<br/>used_memory += 바이트"]
    D --> F{"used_memory > maxmemory?"}
    E --> F
    F -- "예" --> G["리스트 맨 뒤 = LRU 키 삭제<br/>(해시맵·리스트·힙 모두)<br/>evicted_keys += 1"] --> F
    F -- "아니오" --> OK["OK"]
```

과제 예시의 숫자 흐름(따라 하기 5단계):

| 명령 | 리스트(앞 → 뒤) | used_memory | 제거 |
|---|---|---|---|
| `SET user:1 "Alice"` | user:1 | 11 | — |
| `SET user:2 "Bob"` | user:2 · user:1 | 20 | — |
| `SET user:3 "Charlie"` | user:3 · user:2 · ~~user:1~~ | 33 → **22** | user:1 (33 > 30) |

> [!NOTE]
> `CONFIG SET maxmemory` 로 한도를 **현재 사용량보다 낮추면** 그 자리에서 바로 LRU 제거를 해서 맞춘다(실제 Redis 도 한도를 낮추면 곧바로 제거한다). 원문은 「SET 이후」만 적었지만, `INFO` 에 used > max 가 보이는 상태를 남기지 않으려고 이렇게 정했다.

## 4. TTL 관리 힙 기반

> 🧒 키마다 알람 시계를 붙인다. 시계는 더미(최소 힙)에 쌓여 있어서, **맨 위 하나만** 보고 「아직 안 울렸네」 하면 나머지는 볼 필요도 없다.

- `EXPIRE key seconds`: 키 없으면 `(integer) 0`. `seconds ≤ 0` 이면 즉시 지우고 `(integer) 1`. 아니면 만료 시각 = 지금 + seconds 를 힙에 넣는다(이미 있으면 `update` 로 자리만 고친다).
- `TTL key`: 없음 `-2`, 만료 없음 `-1`, 있으면 **남은 초를 내림**한 정수. 그래서 `EXPIRE 3` 직후는 2.9…초 → `2`(과제 예시와 같음).
- **만료 처리 두 겹**
  1. *능동 만료* — 명령을 실행하기 **직전마다** `purge_expired()` 가 힙 맨 위(`peek`)를 보고 시각이 지났으면 `pop` 해 지운다. 지난 게 없으면 O(1) 로 끝.
  2. *수동 만료* — 키를 찾을 때(`_lookup`) 만료됐으면 먼저 지우고 없는 것으로 친다. `GET` 은 이 경우 `(nil)` 이고 LRU 를 갱신하지 않는다.
- **엣지 규칙**: SET 덮어쓰기 → 힙에서 그 노드 `remove`(TTL 초기화). DEL → 데이터·TTL·LRU 모두 제거. 「지운 척(lazy deletion)」 대신 힙에서 **실제로** 빼므로 힙에 죽은 원소가 쌓이지 않는다(`test_del_removes_from_all_structures`·`test_reexpire_updates_heap_in_place`).
- **시간**: `time.monotonic()`(컴퓨터 시계를 바꿔도 뒤로 가지 않는 시계)을 쓴다. `Store(clock=…)` 로 시계를 바꿔 끼울 수 있어서, 테스트는 **가짜 시계**를 `advance(3)` 으로 3초 흘려 sleep 없이 확인한다(`tests/test_store.py` `FakeClock`). 실제 3초 대기는 따라 하기 6단계에서 사람이 직접 본다.

```mermaid
sequenceDiagram
    participant U as 사용자
    participant S as Store
    participant H as MinHeap
    U->>S: EXPIRE user:2 3
    S->>H: push(지금+3, user:2)
    U->>S: TTL user:2 (0.1초 뒤)
    S-->>U: floor(2.9) = 2
    Note over U,H: 3초 경과
    U->>S: GET user:2
    S->>H: peek() → 시각 지남
    H-->>S: pop() → user:2
    S->>S: 해시맵·리스트에서도 삭제
    S-->>U: (nil)
```

## 5. 에러 처리 표준과 CLI

> 🧒 무엇을 잘못 쳐도 프로그램은 꺼지지 않고, 정해진 네 가지 문구 중 하나로 「무엇이 틀렸는지」 알려 준다.

- **CLI** ([`mini_redis/cli.py`](mini_redis/cli.py)): `mini-redis> ` 프롬프트 → 한 줄 읽기 → 파싱 → 실행 → 출력 반복. `exit`·`quit`(대소문자 무관), `Ctrl+D`, `Ctrl+C` 로 끝난다. 실행 파일은 `main.py` 하나(`python3 main.py`).
- 명령 이름은 대소문자를 가리지 않고(`get` = `GET`), 오류 문구에는 **대문자**로 적는다.
- 명령은 [`mini_redis/commands.py`](mini_redis/commands.py) 의 **명령표**에 등록되어 있다. 이 표도 파이썬 `dict` 가 아니라 직접 만든 `HashMap`(명령 이름 → 처리 함수·인자 개수) 이다.
- **값 파싱**(`tokenize`): 공백으로 자르고, 큰따옴표로 감싸면 공백이 든 값도 한 덩어리. 따옴표 안에서 `\"`·`\\`·`\n` 을 푼다. 따옴표는 값에 포함되지 않는다.
- **정수 파싱**(`parse_int`): `-?[0-9]+` 이고 64비트 범위일 때만 정수. 파이썬 `int()` 는 `" 5"`·`"1_000"`·`"+5"`·전각 숫자 `"３"` 도 받아 주므로 직접 검사한다.
- 파일·파이프로 명령을 넣으면(`python3 main.py < 명령.txt`) 프롬프트 뒤에 읽은 줄을 대신 찍어 손으로 친 화면과 같게 만든다. `#` 로 시작하는 줄은 주석으로 보고 건너뛴다(과제 예시를 통째로 붙여 넣어도 된다).

| 경우 | 출력(원문 문구 그대로) | 확인한 테스트 |
|---|---|---|
| 잘못된 명령 | `(error) ERR unknown command 'HELLO'` | `test_example_errors` |
| 인자 개수 오류 | `(error) ERR wrong number of arguments for 'GET' command` | `test_arity_errors`(9가지) |
| 정수 파싱 실패 | `(error) ERR value is not an integer or out of range` | `test_integer_errors`·`ParseIntTest` |
| 메모리 초과 | `(error) OOM command not allowed when used_memory > 'maxmemory'` | `test_oom` |

실행 증거는 [따라 하기 7단계](#-따라-하기) 화면이고, `tests/test_cli.py` 는 실제 `main.py` 를 하위 프로세스로 띄워 같은 문구가 나오는지 확인한다.

## 🔒 제약 사항을 지킨 근거

> 🧒 「사전·집합·collections 쓰지 말 것」을 말로만 지킨 게 아니라, **검사기로 매번 확인**한다.

| 원문 제약 | 지킨 방법 | 근거 |
|---|---|---|
| `dict`, `set`, `collections` 사용 금지 | 키-값 저장은 전부 직접 만든 `HashMap`. 명령표·Pub/Sub 채널표도 `HashMap` | [`tools/check_no_builtin_collections.py`](tools/check_no_builtin_collections.py) → `검사한 파일 21개, 위반 0건` |
| 고정 길이 배열은 제한적으로 허용 | 해시맵 버킷 배열·힙 저장소만 `[None] * n` 고정 길이 list, 칸 번호로만 접근 | `hash_map.py` `_buckets`, `min_heap.py` `_items`·`_grow` |
| 자료구조는 독립 모듈 | `doubly_linked_list.py` · `hash_map.py` · `min_heap.py` 세 파일 | [파일 구성](#-파일-구성) |
| 핵심 클래스·함수에 주석/docstring | 모든 모듈·클래스·공개 메서드에 한국어 docstring | 각 파일 |
| 네트워크·파일 저장·복잡 자료형·동시성 없음 | `socket`·`open`(쓰기)·`threading` 을 쓰지 않음. String 타입만 | `mini_redis/` 전체 |
| Python 3.8 이상 | `match`·`list[int]` 같은 3.9+ 문법을 쓰지 않음 | Python 3.8.20 으로 83개 테스트 통과 |

검사기는 코드를 실행하지 않고 **문법 나무(AST)** 로 읽는다. 그래서 주석·문자열 속 「dict」 라는 글자에는 걸리지 않고, 실제로 아래를 만드는 자리만 잡는다.

- `{}`·`{"a": 1}`·`{1, 2}` 리터럴, 사전·집합 컴프리헨션
- 이름 `dict`·`set`·`frozenset`·`defaultdict`·`OrderedDict`·`Counter`·`deque`·`ChainMap`, 내장 `hash`·`vars`·`globals`·`locals`
- `import collections`·`heapq`·`bisect`(힙도 직접 만들었음을 보이려고 함께 막음), `builtins`(`builtins.dict`·`from builtins import dict as d` 같은 우회 차단)
- `**kwargs` 받기·`f(**d)` 펼치기(둘 다 내부에서 사전을 만든다), `.__dict__`·`.environ` 접근

이름은 일부러 **철자로** 잡는다 — `hash = …` 처럼 내장을 가리는 변수 이름도 걸린다. 내장 사용을 놓치는 것보다 변수 이름 하나 바꾸는 편이 싸서다. 없는 경로를 주면 「0개 검사, 위반 0건」으로 통과하지 않고 종료 코드 2 로 멈춘다.
검사 범위는 `mini_redis/`·`main.py`·`tests/`·`tools/` 전부이고, 테스트 `tests/test_no_builtin_collections.py` 가 ① 검사기가 위 형태를 정말 잡는지 ② 저장소가 0건인지를 함께 확인한다.

> [!NOTE]
> 파이썬 언어 자체가 속에서 쓰는 사전(모듈 이름표, 클래스 속성표)까지 없앨 수는 없다. 이 과제의 금지는 「**내 코드가** 키-값 저장을 dict 로 대신하지 않는다」로 해석했다. 대신 노드·레코드 클래스에는 `__slots__` 를 달아 인스턴스마다 생기는 숨은 사전도 만들지 않았다.

## 📁 파일 구성

이 저장소의 파일과 하는 일이다.

```text
.
├── main.py                        # 실행 파일: python3 main.py
├── mini_redis/
│   ├── doubly_linked_list.py      # 이중 연결 리스트 (Node, insert_front … move_to_front)
│   ├── hash_map.py                # 해시맵: FNV-1a + 체이닝 + 0.75 확장
│   ├── min_heap.py                # 최소 힙: push/pop/peek, 노드 핸들 remove/update
│   ├── store.py                   # 저장소 엔진: 세 구조 묶기, used_memory, LRU 제거, TTL
│   ├── commands.py                # 파싱·명령표·답 모양·에러 표준
│   ├── cli.py                     # REPL (mini-redis> 프롬프트)
│   └── pubsub.py                  # 보너스 5: PUBLISH / SUBSCRIBE
├── tests/                         # unittest 83개
├── tools/
│   ├── check_no_builtin_collections.py   # 금지 자료형 AST 검사기
│   └── demo_structures.py         # 자료구조 시연
├── STACK_QUEUE_DEQUE.md           # 보너스 2 문서
└── README.md
```

## 🎁 보너스

> 🧒 다섯 개 중 두 개(2번 문서, 5번 Pub/Sub)를 했다. 나머지는 하지 않았다.

| # | 보너스 | 상태 | 어디 |
|---|---|---|---|
| 1 | 동적 배열 직접 구현 | ❌ 안 함 — 다만 힙 저장소가 「꽉 차면 2배 배열로 옮기기」를 직접 한다(`MinHeap._grow`) | — |
| 2 | 스택/큐/덱 문서 | ✅ | [STACK_QUEUE_DEQUE.md](STACK_QUEUE_DEQUE.md) |
| 3 | 이진 트리와 순회 | ❌ 안 함 | — |
| 4 | 이진 탐색 트리 | ❌ 안 함 | — |
| 5 | Pub/Sub | ✅ | [`mini_redis/pubsub.py`](mini_redis/pubsub.py), `tests/test_pubsub.py` |

**보너스 5 — Pub/Sub.** 채널표는 `HashMap`(채널 → 구독자 리스트), 구독자마다 **우편함**이 `DoublyLinkedList` 큐다(뒤에 넣고 앞에서 꺼냄, FIFO). 구독 취소는 구독자가 들고 있는 노드로 `remove_node` 해서 O(1) 이다.
이 프로그램은 REPL 이 하나라 구독자도 그 REPL 하나다. 실제 redis-cli 처럼 구독하면 다른 명령이 막히는 대신, 받은 메시지를 **다음 명령의 답 뒤에** 찍는다. 아래는 실제로 돌린 화면이다.

```text
mini-redis> SUBSCRIBE news
1. "subscribe"
2. "news"
3. (integer) 1
mini-redis> PUBLISH news "hello world"
(integer) 1
1. "message"
2. "news"
3. "hello world"
mini-redis> PUBLISH sports "goal"
(integer) 0
mini-redis> UNSUBSCRIBE news
1. "unsubscribe"
2. "news"
3. (integer) 0
mini-redis> exit
```

`PUBLISH` 의 숫자는 메시지를 받은 구독자 수다(`sports` 는 구독자가 없어 0). 구독자 여럿·순서 보장은 `tests/test_pubsub.py` 가 `Subscriber` 를 둘 만들어 확인한다.

## 🧩 해석한 점

원문이 정하지 않았거나 모호한 부분은 이렇게 정했다.

| 주제 | 이렇게 정했다 | 이유 |
|---|---|---|
| 실행 방법 | `python3 main.py` 하나 | 초보자가 칠 명령을 하나로 |
| TTL 남은 초 | 내림(floor) | 원문 예시가 `EXPIRE 3` 직후 `2` |
| `KEYS` 순서 | LRU 의 가장 오래된 것부터 | 원문은 순서 무관. 이 순서면 원문 예시(`user:2`, `user:3`)와 같고 다음 희생자가 보인다 |
| `KEYS` 인자 | 없음 또는 `*` 만. 다른 패턴은 `(error) ERR pattern matching is not supported, use KEYS or KEYS *` | 원문: 패턴 매칭 구현 안 함 |
| 명령 대소문자 | 무관, 오류 문구에는 대문자 | Redis 와 같음, 원문 예시 `'GET'` |
| `DEL`·`EXISTS` 인자 | 키 1개 | 원문이 1/0 답만 정의 |
| `EXISTS`·`EXPIRE`·`TTL` 의 LRU | 갱신 안 함 | 원문: SET·GET 성공 때만 갱신 |
| maxmemory 를 낮출 때 | 즉시 LRU 제거 | 3절 NOTE |
| 정수 범위 | 64비트 부호 있는 정수 | Redis 와 같음, 넘으면 「out of range」 |
| 원문 4종 밖의 오류 | 따옴표 짝 오류 `ERR Protocol error: unbalanced quotes in request`(Redis 문구), 지원 안 하는 `CONFIG` 항목·`INFO` 섹션 | 4종에 맞는 경우가 아니라서 |
| `#` 로 시작하는 줄 | 주석으로 무시 | 원문 예시의 `# (3초 경과 후)` 줄을 붙여 넣어도 되게 |

## 📝 설명

원문 「과제 목표」 네 가지에 이 코드로 답한다.

| 설명할 것 | 이 코드에서의 답 |
|---|---|
| **해시 함수와 체이닝** | `fnv1a_32` 가 키의 UTF-8 바이트를 하나씩 XOR 로 섞고 FNV 소수(16777619)를 곱해 32비트 값을 만든다. 칸 번호는 `hash & (capacity−1)`. 같은 칸에 온 키는 그 칸의 이중 연결 리스트에 매달고(`put` 의 `insert_back`), 찾을 때는 그 줄만 따라가며 키를 비교한다. 실제로 `banana`·`cherry`·`grape` 가 8칸 중 0번에 함께 매달리고도 정확히 찾아진다(1-2 `[2]`). 원소/칸이 0.75 를 넘으면 2배로 늘려 줄을 짧게 유지하므로 평균 O(1) 이다. |
| **해시맵 + 이중 연결 리스트 = O(1) LRU** | LRU 에 필요한 일은 ① 키 찾기 ② 그 키를 맨 앞으로 ③ 맨 뒤 빼기다. ①은 해시맵이 O(1). 해시맵이 돌려준 레코드가 **자기 리스트 노드(`lru_node`)를 들고 있으므로** ②는 `move_to_front(node)` — 앞뒤 포인터 4개만 바꾸는 O(1). ③은 보초 tail 의 `prev` 라 O(1). 리스트만 있으면 ①이 O(n), 해시맵만 있으면 「가장 오래된 것」을 찾는 데 O(n) 이라 둘을 합쳐야 모두 O(1) 이다. |
| **힙이 TTL 에 맞는 이유** | 만료 처리에 필요한 질문은 「지금 지난 게 있나?」 하나고, 답은 **가장 빠른 만료 하나**만 보면 된다. 최소 힙은 그걸 늘 0번 칸에 두므로 `peek` O(1), 꺼내기 O(log n). 정렬된 리스트는 넣을 때 O(n), 그냥 리스트는 매번 전부 훑어 O(n) 이다. `purge_expired` 는 맨 위가 아직이면 바로 멈춘다. 노드가 자기 칸 번호를 기억해 DEL·덮어쓰기 때도 O(log n) 에 힙에서 뺀다. |
| **메모리 제한 + LRU 제거 전체 흐름** | `SET` → 한 쌍이 maxmemory 보다 크면 OOM(저장 안 함) → 새 키면 해시맵 put + 리스트 맨 앞 + `used_memory += 바이트`, 있던 키면 차이만 반영 + TTL 삭제 + 맨 앞으로 → `used_memory > maxmemory` 인 동안 리스트 맨 뒤 레코드를 해시맵·리스트·힙에서 지우고 `used_memory -= 바이트`, `evicted_keys += 1`. 예시: 11 → 20 → 33 → user:1 제거 → 22(3절 표). |

## 📖 용어 사전
쉬운 말 순서로 적었다. 모르는 말이 나오면 여기서 찾는다.

- **터미널**: 마우스 대신 글자로 컴퓨터에 일을 시키는 창. 명령을 치고 Enter 를 누르면 실행된다.
- **Python(파이썬)**: 이 프로그램을 쓴 프로그래밍 언어. `python3 main.py` = 「파이썬아, main.py 를 읽고 실행해 줘」.
- **Redis(레디스)**: 데이터를 하드디스크가 아니라 **메모리**에 두고 아주 빨리 꺼내 주는 실제 프로그램. 이 과제는 그 작은 흉내다.
- **REPL / 프롬프트**: 「읽고(Read)–실행하고(Eval)–보여 주고(Print)–반복(Loop)」하는 대화형 화면. `mini-redis>` 가 「명령을 쳐 주세요」라는 표시(프롬프트)다.
- **키(key) / 값(value)**: 사물함 이름표와 그 안의 물건. `SET name "Mini Redis"` 에서 키는 `name`, 값은 `Mini Redis`.
- **(nil)**: 「아무것도 없음」. 비어 있는 사물함을 열었을 때.
- **(integer) N**: 답이 숫자라는 표시. `1` 은 「예/했음」, `0` 은 「아니오/안 했음」으로 자주 쓴다.
- **바이트(byte)**: 글자를 컴퓨터에 저장할 때 드는 크기 단위. 영문·숫자·기호는 1바이트, 한글은 3바이트(UTF-8 기준).
- **UTF-8**: 전 세계 글자를 바이트로 바꾸는 가장 흔한 약속.
- **해시맵(사물함)**: 키를 공식(해시 함수)에 넣어 나온 번호의 칸에 값을 넣어 두는 구조. 처음부터 훑지 않고 바로 그 칸을 연다.
- **해시 함수 / FNV-1a**: 글자를 숫자로 바꾸는 공식. 같은 글자는 늘 같은 숫자. FNV-1a 는 그런 공식 중 하나로, 바이트마다 섞고(XOR) 곱한다.
- **버킷(칸)**: 해시맵의 사물함 한 칸.
- **충돌 / 체이닝**: 서로 다른 키가 같은 칸 번호를 받는 일이 충돌, 그 칸에 줄을 세워 같이 넣는 해결법이 체이닝.
- **로드 팩터**: 키 수 ÷ 칸 수. 0.75 를 넘으면 칸을 2배로 늘린다.
- **이중 연결 리스트(줄)**: 각 사람이 앞 사람·뒤 사람만 기억하는 줄. 중간에서 빠지거나 맨 앞으로 옮기는 게 아주 빠르다.
- **노드**: 줄·트리에 선 사람 한 명(칸 하나). `prev`(앞)·`next`(뒤)·`data`(값)를 가진다.
- **보초 노드(sentinel)**: 줄 양 끝에 세워 둔 「가짜 사람」. 덕분에 맨 앞·맨 뒤도 중간과 똑같이 다룬다.
- **LRU(Least Recently Used)**: 「가장 오래 안 쓴 것부터 버리기」 규칙.
- **evicted(제거됨)**: 메모리가 넘쳐서 자동으로 쫓겨난 키. `evicted_keys` 가 그 수.
- **maxmemory / used_memory**: 쓸 수 있는 최대 바이트 / 지금 쓰고 있는 바이트.
- **OOM(Out Of Memory)**: 메모리가 모자라 명령을 거부했다는 뜻.
- **TTL(Time To Live)**: 「앞으로 몇 초 살아 있나」. `-1` = 기한 없음, `-2` = 키 없음.
- **EXPIRE / 만료**: 정해진 시간이 지나면 키가 저절로 사라지게 하는 것.
- **최소 힙(알람 시계 더미)**: 가장 작은 값(가장 빨리 울릴 알람)이 늘 맨 위에 오게 쌓는 구조. 배열로 만든 완전 이진 트리다.
- **완전 이진 트리**: 위에서부터 왼쪽부터 빈틈없이 채운, 자식이 최대 둘인 나무 모양. 빈틈이 없어서 배열 칸 번호로 부모·자식을 계산할 수 있다.
- **O(1) / O(log n) / O(n)**: 데이터가 많아질 때 일이 얼마나 늘어나나. O(1) = 늘 같음, O(log n) = 2배가 돼도 한 걸음 더, O(n) = 데이터만큼 늘어남.
- **monotonic 시계**: 컴퓨터 시각을 바꿔도 뒤로 가지 않는 시계. 남은 시간을 셀 때 쓴다.
- **가짜 시계(시계 주입)**: 테스트에서 진짜 시간 대신 끼워 넣는 시계. 「3초 흘러라」 하면 기다리지 않고 바로 3초 뒤가 된다.
- **dict / set / collections**: 파이썬이 원래 주는 사전·집합·자료구조 모음. 이 과제에서는 쓰지 말라고 했다.
- **AST(문법 나무)**: 파이썬이 코드를 읽어 만든 구조도. 검사기가 이걸 보고 금지 자료형을 찾는다.
- **unittest / 테스트**: 프로그램이 맞게 도는지 자동으로 확인하는 코드. `python3 -m unittest` 로 돌린다.
- **Pub/Sub(발행/구독)**: 채널을 구독해 두면 누군가 그 채널에 보낸(발행한) 메시지를 받는 방식. 라디오 채널을 맞춰 두는 것과 비슷하다.
- **큐(FIFO)**: 먼저 들어온 것이 먼저 나가는 줄. Pub/Sub 우편함이 이것이다([STACK_QUEUE_DEQUE.md](STACK_QUEUE_DEQUE.md)).
- **Ctrl + C / Ctrl + D**: 키보드로 프로그램을 멈추는(C) / 입력을 끝내는(D) 단축키. 둘 다 Mini Redis 를 끈다.
