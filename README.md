# SKL Economic Security Tracker

사이트: https://lskyonsei-jpg.github.io/skl-economic-security-tracker/
저장소: https://github.com/lskyonsei-jpg/skl-economic-security-tracker

사람이 실행하는 것은 없다. GitHub Actions 가 매일 06:00 KST 에 자료를 받아 분류하고 사이트를 다시 배포한다.

## 폴더

자료는 `collect/` → `data/` → `pages/` → 사이트 순서로 흐른다.

| 폴더 | 내용 | 고칠 때 |
|---|---|---|
| `collect/` | 자료 수집과 계산. GTA `collect_gta.py`, 기준자료 `collect_reference.py`, AI 협력 `collect_ai_coop.py`와 `ai_coop_tasks.py`, 해저케이블 계산 `subsea_panel_prep.py` | 자료의 출처, 분류, 산식을 바꿀 때 |
| `data/` | 사이트가 읽는 고정 자료. `seed/ai_coop`, `seed/subsea`, `seed/research_security`. 연구자가 고치는 표는 `ai_coop_orgs.csv`(기관 표기), `ai_coop_decisions.csv`(판단) | 자료 값을 바꿀 때 |
| `pages/` | 화면 만들기. 공통 틀 `publish_site.py`와 `figure.py`, 패널별 `ip_risk_site.py`, `ai_coop_site.py`, `subsea_site.py`, `research_security_site.py`. 영문 표기 `ai_coop_en.py`, `report_en.py` | 화면의 구성, 그림, 글을 바꿀 때 |
| `assets/` | 디자인. `site.css`(공통), `landing.css`(첫 화면), `voyage/`(첫 화면의 3차원 장면), `figure.js`(그림 내려받기), `img/`(사진) | 색, 글꼴, 사진을 바꿀 때 |
| `tools/` | 재현 도구. 보관함 내려받기 `fetch_state.py`, 첫 화면 장면의 묶음, 정지 사진, 속도 측정 `scene/` | 장면을 고치거나 다른 컴퓨터에서 빌드할 때 |
| `functions/` | 비공개 사이트 로그인. Cloudflare 규칙 때문에 이름과 위치를 바꿀 수 없다 | 로그인을 바꿀 때 |
| `문서/` | 코드북 2종과 영문본(`_en.md`), 디자인 기준, 패널 2 설계, 재현 절차 | 산식 설명과 기준을 바꿀 때 |
| `archive/` | 지금 사이트가 쓰지 않는 이전 자료와 계산(기록용) | 고치지 않는다 |
| `.github/workflows/` | 매일 자동 실행(`pipeline.yml`) | 일정과 순서를 바꿀 때 |

새 파일의 위치: 고정 자료는 `data/seed/<패널>/<이름>_YYYYMMDD`, 더 쓰지 않는 자료는 `archive/<패널>/`. 저장소 첫 화면에는 README 와 CLAUDE.md 만 둔다.

## 사이트

| 화면 | 내용 | 코드 |
|---|---|---|
| `index.html` | 비공개 사이트의 첫 화면은 스크롤에 따라 해저케이블선, 로켓 발사, 위성군, 밤의 지구, 태평양 하강과 로켓 회수, 연구실로 이어지는 3차원 장면이고, 구간마다 프로젝트 박스가 뜬다. 공개 사이트는 전폭 사진 한 화면이다 (2026-12-30, `assets/landing.css`, `assets/voyage/`) | `pages/publish_site.py`, `assets/voyage/voyage.js` |
| `projects.html` | 프로젝트 목록(비공개 사이트). `publish_site.PANELS` 에 한 줄을 넣으면 목록에 한 줄이 는다 | `pages/publish_site.py` |
| `newindustrialpolicy.html` 패널 1 | Distortive Industrial Policy Tracker — GTA(매일 API) × BSV ideal point × IMF DOTS·WDI. 산점도·회귀, 블록 구성 (지도·순위·추이·HS 필터는 2026-10-22 삭제) | `pages/ip_risk_site.py`(자료) + `pages/ip_risk_template.html`(패널 CSS·본문·스크립트) |
| `aicooperation.html` 패널 2 | 한미 AI 협력 트래커 Dashboard — 거래 타임라인(단계별 날짜, 같은 거래는 선으로 연결, 점 클릭 → 거래 목록의 그 행), 단계(lifecycle)별 건수, 이행 사다리(첫 관측 단계 → 현재 단계), 분야×단계, 주체 조합 | `pages/ai_coop_site.py` |
| `records.html` | 거래 목록(레코드 1개 = 거래 1건, 스키마 v2 2026-10-26) — 열 이름은 변수명 그대로(lifecycle·canceled 포함). title 클릭 → 나머지 변수(단계별 날짜·summary·note·merged_from·updates·sources 등), 기관명 클릭 → 그 기관의 현황. `aicooperation_events.xlsx`(레코드 전체, rejected 제외) 다운로드 | `pages/ai_coop_site.py` |
| `review.html` | 판단 대기 — 자동 제안(A 새 사건·B 갱신·C 재검토)에 승인·기각·보류를 적어 GitHub Issue 로 제출 | `pages/ai_coop_site.py` |
| `subseacables.html` 패널 3 | 해저케이블의 안보화(2026-12-23 한 쪽으로 통합). 전 세계 구조도(2001~2018, 2019~2030 비교), 중국의 연결 변화(2010~2013, 2014~2017), 통신 수요와 용량(미국, 중국), 지리적 거리와 용량, 주요 시점. | `collect/subsea_panel_prep.py`(계산), `pages/subsea_site.py`(화면) |
| `researchsecurity.html` 패널 5 | Research Security(2026-12-21 추가, 2026-12-30 재구성). Upstream Extension of Economic Security(앞단 이동), Alignment and Emulation, 국가 비교(Threat, Strategy, and Governance) |
| `6gcompetition.html` 패널 7, `reconnectiondynamics.html` 패널 6, `mic20.html` 패널 8 | 내용이 아직 없는 프로젝트의 페이지. 이름, 부제, 하위 항목과 TBD 만 싣는다(2026-12-31) | `pages/publish_site.py` (`TBD`, `render_tbd`) |
| `data.html` | 사이트 JSON, 저장소, 연결된 API 목록, GTA 변경 리포트 목록 | `pages/publish_site.py` (`APIS`) |
| `admin.html`, `admindesign.html`, `codebook.html` | Admin(비공개 사이트, SKL 계정만). 계정 관리, 색 코드와 레퍼런스 사진, Codebook(영문본 `문서/코드북_패널_en.md`, `문서/코드북_en.md`). 공개 사이트에는 만들지 않는다 | `pages/publish_site.py` (`render_admin`), `functions/_middleware.js` (`OWNER_PAGES`) |
| `r/*.html` | GTA 변경 리포트 | `pages/publish_site.py` |

랜딩을 뺀 모든 페이지의 틀(내비·히어로·Last update·푸터)은 `publish_site.page()` 하나가 만든다. 랜딩은 `render_index()` 가 같은 nav()·footer() 로 직접 쓴다. 패널 모듈은 JSON 과 본문만 만들고 페이지 사양을 돌려준다(2026-10-23, 패널 1 만 손으로 쓴 내비를 들고 있다가 어긋난 일 이후).

화면 글자는 본문 15pt·보조 13pt, 서체는 제목 Istok Web, 본문 Pretendard(2026-12-29 개편, `문서/20261022_디자인시스템.md`). SVG 차트 글자는 viewBox 단위 21px 로 따로 둔다(`assets/site.css`, 연구자 지시 2026-10-22). 주체 표기 `정부(미국)` 은 자료 표준이고 화면에서만 `미국(정부)` 로 보인다(`ai_coop_site.disp`).
2026-10-22 반도체 지도·석유·태양광·석유 검증 화면과 Comtrade 수집은 삭제했다(git 이력에 남아 있다).

## 비공개 사이트 로그인

- 주소 https://skl-tracker-private.pages.dev (Cloudflare Pages `skl-tracker-private`, 패널 1, 3, 5, 6). 로그인은 아이디와 비밀번호(`functions/_middleware.js`, 2026-12-18). 사이트 이름 앞의 머리글자는 로그인한 계정에 따라 바뀐다(`INITIALS`, 없는 계정은 SKL, 2026-12-30).
- Admin: SKL 계정만 열 수 있다(`OWNER`, 아이디의 SHA-256). 다른 계정과 로그인하지 않은 접속은 서버에서 막고 메뉴와 링크도 보내지 않는다. 레퍼런스 사진은 저장소에 두지 않고 KV(`ref:<id>`)에 둔다.
- 계정: SKL 이 `/admin` 에서 만들고, 비밀번호를 다시 정하고, 지운다. 각자 `/account` 에서 비밀번호 변경과 로그아웃. 비밀번호가 바뀌거나 계정이 지워지면 기존 로그인은 끊긴다.
- 저장: KV `skl-private-users`(바인딩 `USERS`, PBKDF2 해시), 세션 서명 비밀값 `SESSION_SECRET`(Pages 설정의 Secret). 둘 중 하나가 없으면 사이트가 닫힌다. Functions 무료 한도를 넘으면 열지 않고 닫힌다(Fail closed).
- 같은 아이디로 15분 안에 8번 틀리면 15분 동안 막는다.
- 배포별 미리보기 주소(`*.skl-tracker-private.pages.dev`)는 예전 배포가 로그인 없이 열리지 않게 Cloudflare Access(이메일 코드, 연구자 계정만)로 막아 둔다.

## 파이프라인 (`.github/workflows/pipeline.yml`)

패널 1과 패널 2는 독립된 작업(job)으로 병렬로 돈다. 한쪽이 실패해도 다른 쪽과 사이트 배포는 진행된다(실패한 패널은 어제 자료 그대로).

- **plan** — 예약 실행이면 매일 incremental, 일요일(한국 시간) full, 매월 4일 기준자료. 수동 실행이면 입력값. 코드 push 면 둘 다 건너뛰고 빌드만.
- **panel1** (산업정책): 보관함(Release `state`)에서 GTA 자료 내려받기 → `collect/collect_gta.py`(GTA API 수집, BERT 분류, 변경 리포트; 멈춤 조건 `guard()`) → 매월 4일 `collect/collect_reference.py` → 바뀐 자산만 보관함에 올림
- **panel2** (한미 AI 협력): 보관함에서 사건·제안 파일 내려받기 → `collect/ai_coop_tasks.py apply`(연구자 결정 반영) → 반영 결과 올림 → `daily`(검색·중복 제거·코딩·제안) → 사건·제안 파일 올림. 단계별 설명은 코드북 "업데이트 Agent 작동 순서"
- **site** (둘 다 끝난 뒤, 실패해도): 보관함 전부 내려받기 → `pages/publish_site.py` → GitHub Pages 배포(마지막 배포와 같은 커밋이면 `.deploy_stamp` 커밋을 만들고 그 커밋으로 배포 실행을 새로 띄운다 — Pages 가 같은 SHA 재배포를 무시하기 때문) → 아티팩트·30일 지난 실행 기록 정리 → 메일(`MAIL_USER`·`MAIL_PASS` 있을 때: 예약 실행 결과와 모든 실패, 수동 실행의 `mail` 입력이나 커밋 메시지 `[mail]` 로도)

코드만 push 하면 자료 갱신 없이 빌드·배포만 한다. `문서/` 는 코드북(`코드북_패널.md`, `코드북.md`와 각 영문본 `_en.md`)만 빌드를 일으킨다. 수동 실행(Actions → pipeline → Run workflow)에서 패널 1 GTA 모드·기준자료, 패널 2 일일 실행, 메일 여부를 따로 고른다.

## 비밀값 (Settings → Secrets and variables → Actions)

| 이름 | 용도 | 없으면 |
|---|---|---|
| `GTA_API_KEY` | GTA 수집 | 파이프라인 실패 |
| `ANTHROPIC_API_KEY` | 패널 2 자동 코딩(Claude Opus 5.5, effort medium) | panel2 작업 전체(결정 반영 포함) 건너뜀 |
| `MAIL_USER` + `MAIL_PASS` | 매일 예약 실행 결과와 실패를 Gmail 로 보냄(자기 자신에게). `MAIL_USER` = Gmail 주소, `MAIL_PASS` = Google 계정 [앱 비밀번호](https://myaccount.google.com/apppasswords) 16자리(2단계 인증 필요) | 메일 단계 건너뜀 |
| `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` | 비공개 사이트 배포 | 비공개 사이트 배포 건너뜀 |

연결된 API 전체 목록은 사이트 `data.html`(코드는 `pages/publish_site.py` 의 `APIS`). 패널 2 설계는 `문서/20261022_설계_한미AI협력트래커_자동화.md`.

## 상태 보관

무거운 파일은 git 에 넣지 않는다. Release `state` 가 유일한 상태 저장소이고 워크플로가 매 실행 뒤 덮어쓴다. 사라지면 BERT 재분류에 약 4시간이 든다.

## 디자인

`assets/site.css` 하나가 토큰과 구성요소를 정한다. 규칙은 `문서/20261022_디자인시스템.md`.

## 데이터 해석

- `D_IP_bert_3 == 1` 은 산업정책 후보군이다. 확정 라벨이 아니다.
- GTA Red/Amber 는 외국 상업이익에 해로운 조치, Green 은 비차별적 자유화. 환경 분류가 아니다.
- `Affected Jurisdiction` 은 수혜국이 아니라 상업적 이해가 영향받는 국가다.
- 분석 단위는 intervention. 열 정의와 GTA 가 공지 없이 바꾸는 것들은 `문서/코드북.md`, 화면 산식은 `문서/코드북_패널.md`. 화면에는 영문본(`_en.md`)이 실리므로 두 언어본을 함께 고친다.
- 화면은 모두 영어다(2026-12-30). AI 협력 자료 원본은 한국어이고 화면 표기는 `pages/ai_coop_en.py`가 바꾼다. 2026-12-30까지의 번역은 `data/seed/ai_coop/ai_coop_en_20261230.json`, 그 뒤는 `ai_coop_tasks.py daily`가 하루 최대 4회 호출로 번역해 `ai_coop_state.json`의 `en`에 쌓는다. 번역이 없으면 원문이 보인다. GTA 변경 리포트의 고정 문구는 `pages/report_en.py`가 바꾼다.

## 재현

복제한 저장소에서 사이트와 첫 화면 장면을 다시 만드는 절차, 복제되지 않는 항목은 `문서/재현절차.md` 에 있다.
