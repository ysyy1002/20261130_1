# 1교시 (09:00–10:00) 화면 → 서버 → DB → 화면: 전체 흐름 한눈에 보기

> 목표: 코드를 자세히 배우는 시간이 **아니다.**
> 버튼 하나를 눌렀을 때 **어떤 파일들을 어떤 순서로 지나가는지**를 보고, 앞으로 배울 과목이 이 그림의 **어디를 채우는지** 안다.
> 데모: `demo_fullstack/` (화면 HTML+JS · FastAPI · SQLite · 로그인 · AI 추천 · CORS)

| 시간 | 내용 |
|---|---|
| 00–05 | 전체 그림과 과목 지도 |
| 05–20 | ① 실행하고 흐름 따라가기: **메뉴 보기** (화면 → Router → Repository → DB → 화면) |
| 20–28 | ② DB 연결된 모습: SQLite 파일, 표, SQL은 Repository에만 |
| 28–38 | ③ 인증 연결된 모습: 로그인 → 토큰 → `Authorization` 헤더 → 401 |
| 38–48 | ④ AI 연결된 모습: DB 메뉴를 근거로 → Claude API → 화면 |
| 48–58 | ⑤ CORS: 왜 브라우저만 막는가 — 직접 막아 보기 |
| 58–60 | 정리 |

---

## 전체 그림

```
 [브라우저 localhost:5500]                        [FastAPI 서버 127.0.0.1:8000]
 ┌──────────────────────┐   ⑥ CORS 확인    ┌────────────────────────────────────────────┐
 │ ① 화면                │ ───────────────▶ │ ② Router     요청 받기        routers/*.py  │
 │ index.html / app.js   │  fetch + JSON    │      │  ⑦ 인증: 토큰 → 누구인지   deps.py      │
 │                       │ ◀─────────────── │ ③ Service    규칙 판단        services/*.py │
 └──────────────────────┘  JSON + 상태코드   │      │                    └─▶ ⑧ Claude API │
                                            │ ④ Repository SQL만 여기      repositories/ │
                                            │      ▼                                     │
                                            │ ⑤ DB  SQLite 파일 cafe.db     db.py         │
                                            └────────────────────────────────────────────┘
```

| 번호 | 부분 | 데모 파일 | 깊게 배우는 과목 |
|---|---|---|---|
| ① | 화면 | `frontend/index.html`, `frontend/app.js` | AX UI 구현 & 프론트엔드 통합 |
| ②③④ | 서버 구조 | `backend/app/routers/`, `services/`, `repositories/` | **AI-Augmented 백엔드 개발 (지금)** |
| ⑤ | DB | `backend/app/db.py` | 서비스 도메인 모델링 & 데이터 아키텍처 |
| ⑥ | CORS | `backend/app/main.py` | AX UI & 프론트엔드 통합 (오늘 개념만) |
| ⑦ | 인증 | `backend/app/deps.py`, `services/auth_service.py` | API 아키텍처 & 인증 보안 설계 |
| ⑧ | AI | `backend/app/services/ai_service.py` | LLM 서비스 엔지니어링 & RAG |
| — | 테스트 · 자동화 | (오늘은 없음) | AI Native 방법론 및 품질 자동화 |

> 오늘은 **②③④가 다른 부분과 어떻게 이어지는지**만 본다. 각 부분의 깊은 내용은 표의 과목에서.

---

## ① 실행하고 흐름 따라가기 (15분)

**터미널 1 — 서버**
```bash
cd demo_fullstack/backend
source ../../.venv/bin/activate
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
**터미널 2 — 화면**
```bash
cd demo_fullstack/frontend
python3 -m http.server 5500
```
브라우저에서 http://localhost:5500 → **메뉴 불러오기**

### 서버 터미널에 찍히는 흐름
```
[2 Router] GET /menus 받음
[4 Repository] SELECT * FROM menus
```
화면의 "요청 기록"에는 `GET /menus → 200 (12ms)`.

### 파일 순서대로 따라가기 — 메뉴 보기
| 순서 | 파일 | 하는 일 |
|---|---|---|
| 1 | `frontend/app.js` `#load-menus` | 버튼 → `fetch("http://127.0.0.1:8000/menus")` |
| 2 | `backend/app/main.py` | CORS 확인 → 라우터로 보냄 |
| 3 | `backend/app/routers/menus.py` | `GET /menus` 받음 |
| 4 | `backend/app/repositories/menu_repo.py` | `SELECT ... FROM menus` |
| 5 | `backend/app/db.py` | `cafe.db` 파일 열기 |
| 6 | 다시 `app.js` | 받은 JSON으로 목록 그리기 |

> 단순 조회는 규칙이 없어서 Service를 건너뛴다. **주문**은 규칙(메뉴가 있나, 합계)이 있어서 Service를 지난다 → ③에서 본다.

**F12 → Network 탭**에서 같은 요청의 주소 · 상태 코드 · 응답 JSON을 확인한다 (교과2 D3에서 본 것과 같다).

---

## ② DB 연결된 모습 (8분)

| 보는 곳 | 포인트 |
|---|---|
| `db.py` `SCHEMA` | 표 4개: `users`, `sessions`, `menus`, `orders` |
| `db.py` `init_db()` | 서버가 켜질 때 표를 만들고, 처음이면 예시 데이터를 넣는다 |
| `backend/cafe.db` | **파일 하나가 DB**. 서버를 껐다 켜도 주문이 남는다 (교과2 키트의 메모리 저장과 비교) |
| `repositories/*.py` | **SQL은 여기에만** 있다 → DB를 PostgreSQL로 바꿔도 Router·Service는 그대로 |

시연: 주문을 하나 하고 → 서버 끄고 켜기 → **내 주문**에 그대로 있다.

> 표 설계(ERD), 정규화, 조회 성능은 교과3에서.

---

## ③ 인증 연결된 모습 (10분)

```
로그인 버튼 → POST /auth/login {username, password}
   → auth_service: DB의 비밀번호 해시와 비교 → 맞으면 토큰 발급, sessions 표에 저장
   → 화면이 토큰을 기억
주문 버튼 → POST /orders + 헤더 Authorization: Bearer <토큰>
   → deps.current_user: 토큰으로 누구인지 찾기 → 없거나 틀리면 401
   → order_service → order_repo → DB
```

| 시연 | 결과 |
|---|---|
| 로그인 안 하고 **주문하기** | `401 UNAUTHORIZED` "로그인이 필요합니다" |
| 비밀번호 틀리게 로그인 | `401 LOGIN_FAILED` |
| `demo` / `demo1234` 로그인 후 주문 | `201` + 서버 로그 `로그인 확인 통과 user_id=1` |

서버 로그를 보면 **비밀번호와 토큰 값은 찍히지 않는다** (교과2 D5 로그 규칙).

> **맛보기까지만.** 비밀번호 해시, 토큰 만료, JWT, 권한(관리자/회원) 설계는 **API 아키텍처 & 인증 보안 설계**에서.

---

## ④ AI 연결된 모습 (10분)

```
추천받기 → POST /ai/recommend {mood}   (로그인 필요: AI 호출은 돈이 든다)
   → ai_service: menu_repo로 DB 메뉴를 읽어 프롬프트에 근거로 넣는다
   → Claude API 호출 (키는 .env의 ANTHROPIC_API_KEY, 30초 타임아웃)
   → 화면에 [claude] 추천 문장
```

- `.env`에 키가 없으면 `[mock] (예시 응답)`이 나온다 → **키 없이도 흐름은 같다.**
- 키가 있으면: `pip install -r requirements-ai.txt` 후 서버 재시작 → `[claude]` 응답, 서버 로그에 `사용 토큰 input=… output=…`
- 프롬프트가 "**메뉴 목록에 있는 것만 근거로**"라고 말하는 이유: 교과2 D4의 환각 방지

| 보는 곳 | 포인트 |
|---|---|
| `ai_service._prompt()` | DB 데이터를 근거로 넣는 프롬프트 |
| `ai_service._call_claude()` | 외부 API 호출 · 타임아웃 · 에러 시 `502 AI_UNAVAILABLE` |
| `routers/ai.py` | 로그인한 사람만 (비용 보호) |

> **맛보기까지만.** 프롬프트 설계, 문서를 근거로 답하는 RAG, 품질 평가는 **LLM 서비스 엔지니어링 & RAG**에서.

---

## ⑤ CORS: 직접 막아 보기 (10분)

### 정의
| 용어 | 뜻 |
|---|---|
| 출처 (Origin) | 프로토콜 + 주소 + 포트. `http://localhost:5500`과 `http://127.0.0.1:8000`은 **다른 출처** |
| CORS | 다른 출처의 화면이 서버를 부를 때, **서버가 "이 출처는 괜찮다"고 허락**하는 규칙 |
| 사전 요청 (preflight) | 브라우저가 본 요청 전에 `OPTIONS`로 먼저 물어봄 (`Authorization` 헤더를 쓸 때 등) |

### 시연
1. 지금은 잘 된다 → `main.py`의 `allow_origins`에 `.env`의 `ALLOWED_ORIGINS`(5500)가 들어 있기 때문
2. `.env`에서 `ALLOWED_ORIGINS=http://localhost:3000` 으로 바꾸고 서버 재시작
3. 화면에서 **메뉴 불러오기** → 실패. F12 Console:
   `... has been blocked by CORS policy: No 'Access-Control-Allow-Origin' header ...`
4. **그런데** 같은 요청을 터미널에서 보내면 된다:
   ```bash
   curl http://127.0.0.1:8000/menus
   ```
   `/docs`에서도 된다 (같은 출처이므로).
5. 원래 값으로 되돌리고 재시작 → 다시 된다

### 기억할 것
- CORS는 **브라우저가 사용자를 보호하려고** 지키는 규칙이다. 서버 자체를 지키는 보안 장치가 아니다 (curl은 그냥 된다).
- 그래서 서버 보호는 **인증(③)**이 한다. CORS는 "어느 화면에서 부를 수 있나"를 정한다.
- `allow_origins=["*"]`(전부 허용)는 편하지만, 로그인 토큰을 쓰는 서비스에서는 허용할 주소를 적는다.

---

## 정리 (2분)
- [ ] 버튼 → `app.js` → Router → (Service) → Repository → DB → 화면 순서를 말할 수 있다
- [ ] 인증은 "토큰을 헤더에 붙이고, 서버가 그 토큰으로 누구인지 찾는 것"이라고 말할 수 있다
- [ ] AI 기능도 "DB 데이터를 근거로 넣어 외부 API를 부르는 Service"일 뿐임을 안다
- [ ] CORS에 막혔을 때 curl은 되는 이유를 말할 수 있다

## 프로젝트에서는 이렇게 쓰여요
- **세미 · 시장 데이터 대시보드** — 대시보드 화면(①)이 API(②)를 부르고, 수집한 데이터(⑤)를 근거로 AI 인사이트(⑧)를 만든다. 오늘 그림 그대로다.
- **기본 · 풀스택 스타터킷** — 로그인(⑦), CORS(⑥), 계층 구조(②③④)가 기본으로 들어 있다.
