"""한미 AI 협력 트래커 — 일일 자동 판단 요청. AI 는 아무것도 직접 바꾸지 않는다(연구자 결정 2026-10-22).

  python collect/ai_coop_tasks.py daily    탐지 → Task A/B/C → 제안을 data/ai_coop_state.json 에 쌓는다. 사이트의 "판단 대기" 페이지가 보여 준다
  python collect/ai_coop_tasks.py apply    판단 대기 페이지에서 제출한 결정(GitHub Issue, 보조로 data/ai_coop_decisions.csv)을 사건 파일에 반영한다

세 절
  A. 새 거래 후보   RSS 질의(최근 2일) → 기관 마스터로 1차 필터 → Task A 코딩 → 제안
  B·C. 기존 거래 점검  확정 거래 전부를 매일 검색 → 처음 보는 기사만 모델이 기존 레코드와 비교 → 단계 상향·취소·별개 새 거래면 B(갱신),
                      기사의 사실이 기존 코딩과 다르면 C(재검토). 설명은 세 부분(왜 다시 보나 / 기존 ↔ 검색 결과 / 권장 수정안). (2026-10-23)

제안 id: A-YYYY-MM-DD-nn, B-…, C-…. 승인된 A 는 거래 추가(status=confirmed, coded_by=model, approved_by=researcher),
B 는 같은 레코드의 lifecycle 상향(+ 단계 날짜) 또는 canceled=1, 드물게 별개 새 거래 추가. C 는 필드 정정(CORRECTABLE 에 있는 필드만).
모든 반영은 updates[] 에 근거와 함께 남는다. (스키마 v2, 2026-10-26: 레코드 = 거래, form 폐지)
track 은 승인·정정 때 기관 마스터(data/ai_coop_orgs.csv)의 type 으로 다시 정한다.

비용 상한: 하루 MAX_DAILY_CALLS 회. 상한에 닿으면 남은 작업은 다음 날로.
필요한 환경변수: ANTHROPIC_API_KEY.
결정 경로 두 가지: (1) 사이트 판단 대기 페이지에서 제출한 GitHub Issue(라벨 ai-coop-decision, 본문 한 줄 = 한 결정)
(2) data/ai_coop_decisions.csv — 열 proposal_id, decision(approve|reject|hold), note, date.
승인 의견(note)에 수정 지시가 있으면 모델이 그 지시대로 제안 값을 고친 뒤 반영한다(연구자 의견 우선, 코드북 "0. 준비").
고치지 못하면 반영하지 않고 미결로 남긴다(apply_error — 카드에 보인다). GH_TOKEN 이 있어야 Issue 를 읽는다.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

import collect_ai_coop as cc

HERE = Path(__file__).resolve().parents[1]   # 저장소 루트
DATA = HERE / "data"
STATE = DATA / "ai_coop_state.json"
EVENTS = cc.EVENTS
MAX_DAILY_CALLS = int(os.environ.get("AI_COOP_MAX_DAILY_CALLS", "60"))
MAX_A_ARTICLES = 20      # 하루 Task A 코딩 상한
MAX_FOLLOWUP_ARTICLES_PER_EVENT = 2   # 기존 사건 하나당 하루에 모델에 넘기는 새 기사 수 (검색은 사건 전부, 매일)
DECISIONS = DATA / "ai_coop_decisions.csv"

# 탐지 질의. 한국어는 Google News(KR), 영어는 Google News(US)·Bing.
QUERIES_KO = ["한미 AI 협력", "엔비디아 한국", "오픈AI 한국", "앤트로픽 한국", "마이크로소프트 한국 AI", "구글 한국 AI",
              "삼성전자 미국 AI", "SK하이닉스 엔비디아", "현대차 미국 AI", "네이버 미국 AI", "과기정통부 미국 AI",
              "AI 데이터센터 미국 투자 한국", "반도체 한미 협력", "파운드리 미국 계약", "피지컬 AI 한미", "한미 정상 AI"]
QUERIES_EN = ["Korea AI partnership", "Samsung Nvidia", "SK hynix Nvidia", "Hyundai Nvidia AI", "Korea OpenAI",
              "Korea Anthropic", "Korea Microsoft AI", "Korea AI data center", "Samsung foundry contract", "Korea US chips AI"]


# ------------------------------------------------------------------ 상태


def load_state() -> dict:
    if not STATE.is_file():
        return {"seen": {}, "checked": {}, "proposals": [], "counter": {}}
    state = json.loads(STATE.read_text(encoding="utf-8"))
    checked = state.setdefault("checked", {})   # 2026-10-23 B·C 통합: 사건별 {date, since}
    # 2026-10-23 이전 상태 파일(checked_b: "id" → 날짜, "id:since" → since)을 한 번 옮기고 지운다
    legacy = state.pop("checked_b", {}); state.pop("checked_c", None)
    for key, value in legacy.items():
        eid, _, kind = key.partition(":")
        rec = checked.setdefault(eid, {})
        rec.setdefault("since" if kind == "since" else "date", value)
    state, migrated = cc.migrate_state(state)   # 2026-10-26 스키마 v2(form → lifecycle)
    if migrated:
        save_state(state); print("[state] 제안 목록을 스키마 v2 로 변환")
    return state


def save_state(state: dict) -> None:
    DATA.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")


def load_events() -> dict:
    if not EVENTS.is_file():
        cc.cmd_seed()
    doc, migrated = cc.migrate_doc(json.loads(EVENTS.read_text(encoding="utf-8")))
    if migrated:   # Release 자산이 v1(사건 단위·form)이면 거래 단위·lifecycle 로 바꿔 바로 저장한다(2026-10-26)
        EVENTS.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[events] 사건 파일을 스키마 v2 로 변환 ({len(doc['events'])}건)")
    return doc


def save_events(doc: dict) -> None:
    doc["as_of"] = dt.datetime.now(dt.timezone.utc).isoformat()
    EVENTS.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")


def new_id(state: dict, task: str, today: str) -> str:
    key = f"{task}-{today}"
    state["counter"][key] = state["counter"].get(key, 0) + 1
    return f"{key}-{state['counter'][key]:02d}"


class Budget:
    def __init__(self, limit: int) -> None:
        self.limit, self.used = limit, 0

    def ok(self) -> bool:
        return self.used < self.limit

    def spend(self) -> None:
        self.used += 1


# ------------------------------------------------------------------ 탐지 (Task A 후보)


def _rss(url: str, params: dict) -> list[dict]:
    import feedparser
    import requests
    try:
        r = requests.get(url, params=params, headers={"User-Agent": cc.UA}, timeout=30)
        return [{"link": e.get("link", ""), "title": e.get("title", ""), "summary": re.sub(r"<[^>]+>", " ", e.get("summary", "") or "")[:400],
                 "published": e.get("published_parsed")} for e in feedparser.parse(r.text).entries]
    except requests.RequestException:
        return []


def discover(window_days: int = 2) -> list[dict]:
    """최근 window_days 의 후보 기사. 제목·요약에 한국 측 기관과 미국 측 기관이 각각 하나 이상 있어야 통과."""
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=window_days)
    out, seen = [], set()
    def add(items, engine):
        for it in items:
            pub = it.get("published")
            if pub and dt.datetime(*pub[:6], tzinfo=dt.timezone.utc) < since:
                continue
            link = it["link"]
            if engine == "google":
                link = cc._decode_gnews(link) or ""
            if not link or link in seen or any(d in link for d in cc.PAYWALL_DOMAINS):
                continue
            seen.add(link)
            out.append({"url": link, "title": it["title"], "summary": it["summary"], "engine": engine,
                        "published": dt.datetime(*pub[:6]).date().isoformat() if pub else None})
    for q in QUERIES_KO:
        add(_rss("https://news.google.com/rss/search", {"q": f"{q} when:{window_days}d", "hl": "ko", "gl": "KR", "ceid": "KR:ko"}), "google")
        time.sleep(0.3)
    for q in QUERIES_EN:
        add(_rss("https://news.google.com/rss/search", {"q": f"{q} when:{window_days}d", "hl": "en-US", "gl": "US", "ceid": "US:en"}), "google")
        add(_rss("https://www.bing.com/news/search", {"q": q, "format": "rss"}), "bing")
        time.sleep(0.3)
    return out


def mentions(text: str) -> tuple[set[str], set[str]]:
    """텍스트에 등장하는 기관(표준 표기) — 미국 측, 한국 측."""
    if cc._ORGS is None:
        cc._ORGS = cc.load_orgs()
    t = cc.norm(text)
    us, kr = set(), set()
    for alias, entry in cc._ORGS.items():
        if len(alias) >= 2 and alias in t:
            (us if entry["country"] == "US" else kr).add(entry["canonical"])
    if re.search(r"한미|韓美|korea.{0,12}(u\.?s\.?|united states|america)", text, re.I):
        us.add("정부(미국)" if "정부" in text or "government" in text.lower() else "(미국 측)")
        kr.add("정부(한국)" if "정부" in text or "government" in text.lower() else "(한국 측)")
    return us, kr


def prefilter(cands: list[dict]) -> list[dict]:
    keep = []
    for c in cands:
        us, kr = mentions(c["title"] + " " + c["summary"])
        if us and kr and re.search(r"AI|인공지능|반도체|데이터센터|로봇|자율주행|파운드리|GPU|HBM|chip|semiconductor|data center|robot", c["title"] + " " + c["summary"], re.I):
            c["hint_us"], c["hint_kr"] = sorted(us), sorted(kr)
            keep.append(c)
    return keep


def dedup_candidates(cands: list[dict], days: int = 3) -> list[dict]:
    """검색 단계의 중복 제거 — 코딩 전에 같은 거래를 다룬 기사를 하나로 합친다(연구자 지시 2026-10-22: 검색 과정의 일부).

    기준은 코딩 뒤의 _same_deal 과 같다: 제목·요약에서 찾은 양측 기관이 각각 Jaccard ≥ 0.5 로 겹치고 보도일이 ±days 안.
    기관 목록에 없는 자리표시("(미국 측)" 등)만 있는 기사는 비교 근거가 없으므로 합치지 않는다.
    대표 기사는 가장 먼저 보도된 것. 나머지는 대표의 others 에 남아 제안의 '다른 기사' 로 보인다.
    """
    groups: list[dict] = []
    for c in sorted(cands, key=lambda x: x.get("published") or "9999-99-99"):
        us = [x for x in c.get("hint_us", []) if not x.startswith("(")]
        kr = [x for x in c.get("hint_kr", []) if not x.startswith("(")]
        key = {"us_parties": us, "kr_parties": kr, "date": c.get("published")}
        home = next((g for g in groups if us and kr and _same_deal(g["_key"], key, days)), None)
        if home is not None:
            home.setdefault("others", []).append({"url": c["url"], "title": c["title"]})
            continue
        c["_key"] = key
        groups.append(c)
    if len(groups) != len(cands):
        print(f"[A] 검색 단계 중복 제거: {len(cands)}건 -> {len(groups)}건")
    return groups


# ------------------------------------------------------------------ Task A


def task_a(client, system: str, state: dict, events: list[dict], budget: Budget, today: str, cands: list[dict]) -> list[dict]:
    fresh = dedup_candidates([c for c in cands if c["url"] not in state["seen"]])
    print(f"[A] 후보 {len(cands)}건, 처음 보는 것(중복 제거 뒤) {len(fresh)}건")
    proposals = []
    for c in fresh[:MAX_A_ARTICLES]:
        state["seen"][c["url"]] = today
        for o in c.get("others", []):
            state["seen"][o["url"]] = today
        if not budget.ok():
            print("  호출 상한 — 나머지는 내일"); break
        inp = cc.resolve_input(c["title"], None, c["url"], c["summary"])
        meta = dict(inp.get("meta") or {}); meta["url"] = inp["url"] or c["url"]
        try:
            pred, usage = cc.code_article(client, system, meta, cc.clip(inp["text"]), "medium", kind=inp["kind"])
        except Exception as exc:  # noqa: BLE001 — 한 기사 실패가 하루를 멈추지 않게
            print(f"  [A 오류] {c['title'][:40]} — {str(exc)[:100]}"); continue
        budget.spend()
        for ev in pred.get("events") or []:
            ev["us_parties"], unk_us = cc.canonical_parties(ev.get("us_parties", []))
            ev["kr_parties"], unk_kr = cc.canonical_parties(ev.get("kr_parties", []))
            if not ev["us_parties"] or not ev["kr_parties"]:
                continue
            if inp["kind"] == "title":
                ev["confidence"] = min(ev.get("confidence", 0.5), 0.5)
            dup = find_similar(events, ev)
            proposals.append({
                "id": new_id(state, "A", today), "task": "A", "created": today, "status": "proposed",
                "payload": ev, "possible_duplicate_of": dup["id"] if dup else None,
                "unknown_orgs": unk_us + unk_kr,
                "extra_sources": [{"url": o["url"], "title": o["title"], "lifecycle": None, "confidence": None} for o in c.get("others", [])],
                "evidence": {"url": inp["url"] or c["url"], "via": inp["via"], "kind": inp["kind"], "chars": inp["chars"],
                             "sha256": inp["sha256"], "excerpt": inp["text"][:500], "article_url": inp.get("article_url")},
            })
    return dedup_proposals(proposals, [q for q in state["proposals"] if q["task"] == "A" and q["status"] == "proposed"])


def _same_deal(a: dict, b: dict, days: int = 3) -> bool:
    """같은 거래인가: 양측 주체 집합이 겹치고(Jaccard ≥ 0.5) 날짜가 ±days 안."""
    try:
        da, db = dt.date.fromisoformat((a.get("date") or "")[:10]), dt.date.fromisoformat((b.get("date") or "")[:10])
        if abs((da - db).days) > days:
            return False
    except ValueError:
        pass  # 날짜가 없으면 주체만으로 본다
    return cc.jaccard(a.get("us_parties", []), b.get("us_parties", [])) >= 0.5 and cc.jaccard(a.get("kr_parties", []), b.get("kr_parties", [])) >= 0.5


def dedup_proposals(new: list[dict], pending_old: list[dict]) -> list[dict]:
    """코딩 뒤의 중복 제거(안전망). 검색 단계(dedup_candidates)에서 못 거른 같은 거래 — 기사 표기가 달라 기관 목록으로는
    못 잡았지만 모델이 같은 주체로 코딩한 경우 — 를 거래 단위로 하나로 합친다. 확신도 높은 것이 대표, 나머지는 extra_sources.
    이미 미결인 이전 제안과 같은 거래면 그쪽에 출처만 보탠다."""
    kept: list[dict] = []
    into_old = 0
    for p in sorted(new, key=lambda x: -(x["payload"].get("confidence") or 0)):
        home = next((q for q in pending_old if _same_deal(q["payload"], p["payload"])), None)
        if home is not None:
            into_old += 1
        else:
            home = next((q for q in kept if _same_deal(q["payload"], p["payload"])), None)
        if home is None:
            p.setdefault("extra_sources", [])
            kept.append(p)
            continue
        home.setdefault("extra_sources", []).append({"url": p["evidence"]["url"], "title": p["payload"].get("title"),
                                                     "lifecycle": p["payload"].get("lifecycle"), "confidence": p["payload"].get("confidence")})
        home["extra_sources"].extend(p.get("extra_sources", []))
        # 다른 기사가 다른 단계로 판정했으면 메모에 남긴다(바꾸지는 않는다)
        if p["payload"].get("lifecycle") != home["payload"].get("lifecycle"):
            home.setdefault("lifecycle_variants", []).append(p["payload"].get("lifecycle"))
    if len(kept) != len(new):
        print(f"[A] 중복 제거: {len(new)}건 -> {len(kept)}건 (이전 미결에 합쳐진 것 {into_old}건)")
    return kept


def find_similar(events: list[dict], ev: dict, days: int = 10) -> dict | None:
    """같은 거래로 보이는 기존 사건(주체 겹침 + 날짜 근접)."""
    if not ev.get("date"):
        return None
    try:
        d = dt.date.fromisoformat(ev["date"][:10])
    except ValueError:
        return None
    best = None
    for e in events:
        try:
            ed = dt.date.fromisoformat(e["date"][:10])
        except ValueError:
            continue
        if abs((ed - d).days) > days:
            continue
        if cc.jaccard(e["us_parties"], ev["us_parties"]) >= 0.5 and cc.jaccard(e["kr_parties"], ev["kr_parties"]) >= 0.5:
            best = e
            break
    return best


# ------------------------------------------------------------------ 기존 거래 점검 — Task B·C 공통 (연구자 결정 2026-10-23, v2 2026-10-26)
# 기존 거래 전부를 매일 검색한다(검색은 모델 호출이 아니다). 처음 보는 기사가 있을 때만 모델이 기존 레코드와 기사의 관계를
# 판정하고, 그 결과로 B(갱신: 단계 상향·취소·별개 새 거래)와 C(재검토: 기사의 사실이 기존 코딩과 다름)로 나뉜다.
# 예전처럼 원 기사를 다시 코딩해 해석 차이로 기존 값을 뒤집자고 하는 일(구 Task C)은 하지 않는다.


FOLLOW_SYSTEM = """당신은 한미 AI 협력 거래 데이터베이스의 점검 보조자다. 연구자가 확정한 기존 거래 레코드 하나와, 그 거래에 대해 새로 검색된 기사 하나를 받는다. 기사에 없는 사실을 만들지 않는다.

레코드 하나는 거래 하나다. 같은 거래가 다음 단계로 가면 새 레코드를 만들지 않고 그 레코드의 lifecycle 을 올린다. 기존 코딩은 연구자가 확정한 것이다. 바꾸자고 제안하는 것은 기사에 명시된 사실이 기존 값과 다를 때뿐이며, 그때는 근거 문장을 그대로 인용한다. 같은 사실을 다르게 해석할 여지(예: 금액의 범위를 총액으로 볼지 한쪽 출자분으로 볼지)만으로는 correction 을 내지 않는다. 그런 경우는 relation 을 same_event 로 두고 found 에 두 해석을 적는다.

[관계 — 하나만 고른다]
- unrelated: 다른 거래이거나 관련이 없다.
- same_event: 같은 거래의 같은 단계에 대한 추가 보도. 새 사실이 없다. 계획·예정·목표("2027년 양산 예정")만 전하는 기사도 여기다.
- stage: 같은 거래가 기존 lifecycle 보다 높은 단계에 실제로 도달했다(Signed → Contracted → Operating → Completed). lifecycle 에 새 단계, stage_date 에 그 단계에 도달한 발표일(YYYY-MM-DD)을 적는다. 연구자에게는 "갱신"으로 보인다.
- canceled: 거래의 철회·취소·무산·관계 종료. canceled 를 true 로, stage_date 에 보도일을 적는다. 지연·축소는 취소가 아니다(same_event + found 에 기록).
- new_deal: 같은 당사자들의 별개 새 거래(추가 투자, 다른 제품·시설의 계약). 기존 거래의 다음 단계가 아닐 때만. new_event 에 새 거래를 채운다. 연구자에게는 "갱신(새 거래 추가)"로 보인다.
- correction: 기존 레코드의 사실(금액·날짜·주체·단계·단계 날짜·track·분야)이 기사와 다르다. updates 에 field/old/new/evidence 를 적는다. 연구자에게는 "재검토"로 보인다.

[설명 세 부분 — 연구자가 읽는 글이다. 각각 2~3문장의 완결된 문장으로 쓴다]
- reason: 왜 이 거래를 다시 보게 됐는가. 어떤 기사가 새로 나왔고, 기존 코딩의 어느 부분과 관계되는가.
- found: 검색된 기사가 말하는 사실. 기존 레코드와 같은 점과 다른 점을 구분하고, 다른 점은 기사 문장을 인용한다.
- recommendation: 권장 수정안. 어느 단계로 올릴지와 그 날짜, 취소 여부, 또는 어느 필드를 무엇에서 무엇으로 바꿀지와 그 이유. 바꿀 것이 없으면 "수정 불필요"와 이유.

[lifecycle 단계 — 코딩 규칙과 같다. 올라가기만 한다]
- Rumour: 양측이 서명한 문서가 없다(공동성명·회담·투자 계획 발표·"추진 중").
- Signed: 양측이 서명한 비구속 문서(MOU·LOI·업무협약·양해각서·기본합의), 문서 종류가 특정되지 않은 공동 발표 파트너십.
- Contracted: 구속력 있는 문서 체결(계약·인수 계약·지분 투자·합작법인·장기 공급·라이선스·본계약·협약 체결). 금액이 없어도 인정.
- Operating: 이행이 실제로 시작됨(자금 집행·착공·양산 개시·제품 출시·공급 개시).
- Completed: 약속한 산출이 완결됨(인수 종결·준공·가동 개시·투자금 전액 집행·납품 완료). 끝이 없는 공급·파트너십은 Operating 에 머문다.
- 단계 상향은 1차 출처(보도자료·공시·정부 문서)이거나 기사가 그 사실을 명시할 때만. 문면으로 가릴 수 없으면 올리지 않는다.
- track: 정부-정부 / 정부-민간 / 민간-민간. 당사자만 보고 판정한다.
- amount_usd_bn: 거래금액만, 억 달러. 기업가치·패키지 총액·투자 계획 총액은 금액이 아니다. 단계가 오르며 금액이 확정되면 updates 에 적는다.
"""

FOLLOW_SCHEMA = {
    "type": "object",
    "properties": {
        "relation": {"type": "string", "enum": ["unrelated", "same_event", "stage", "canceled", "new_deal", "correction"]},
        "reason": {"type": "string"},
        "found": {"type": "string"},
        "recommendation": {"type": "string"},
        "new_event": {"anyOf": [cc.EVENT_SCHEMA, {"type": "null"}]},
        "updates": {"type": "array", "items": {"type": "object", "properties": {
            "field": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}, "evidence": {"type": "string"}},
            "required": ["field", "old", "new", "evidence"], "additionalProperties": False}},
        "lifecycle": {"anyOf": [{"type": "string", "enum": cc.LIFECYCLES}, {"type": "null"}]},
        "stage_date": {"anyOf": [{"type": "string"}, {"type": "null"}], "description": "단계 도달일 또는 취소 보도일 YYYY-MM-DD"},
        "canceled": {"type": "boolean"},
        "evidence": {"type": "string"},
        "confidence": {"type": "number"},
    },
    "required": ["relation", "reason", "found", "recommendation", "new_event", "updates", "lifecycle", "stage_date", "canceled", "evidence", "confidence"],
    "additionalProperties": False,
}


def classify_follow(client, event: dict, meta: dict, body: str) -> tuple[dict, dict]:
    """기존 레코드 + 새 기사 → 관계 판정과 설명 세 부분."""
    record = {k: event.get(k) for k in ("id", "date", "title", "us_parties", "kr_parties", "track", "lifecycle", "canceled",
                                        *cc.STAGE_DATE.values(), "sectors", "amount_usd_bn", "summary")}
    record["note"] = (event.get("note") or "")[:300]
    user = (f"[기존 사건 — 연구자 확정 코딩]\n{json.dumps(record, ensure_ascii=False)}\n\n[새로 검색된 기사]\nURL: {meta.get('url', '')}\n"
            f"게재일(참고): {meta.get('published', '')}\n제목: {meta.get('title', '')}\n\n[본문]\n{body}")
    response = client.messages.create(
        model=cc.MODEL, max_tokens=8000,
        system=[{"type": "text", "text": FOLLOW_SYSTEM, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user}],
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": FOLLOW_SCHEMA}},
    )
    usage = {"input": response.usage.input_tokens, "output": response.usage.output_tokens}
    if response.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"응답 중단: {response.stop_reason}")
    text = next(b.text for b in response.content if b.type == "text")
    return json.loads(text), usage


def _record_line(e: dict) -> str:
    return (f"{e.get('date')} · {e.get('lifecycle')}{' · 취소' if e.get('canceled') else ''} · {e.get('track')} · {', '.join(e.get('sectors') or [])} · "
            f"금액 {e.get('amount_usd_bn')}")


# C 재검토가 고칠 수 있는 필드(코드북: 금액·날짜·주체·단계·단계 날짜·track·분야). 모델이 낸 다른 키는 버린다.
CORRECTABLE = ("date", "title", "lifecycle", "canceled", *cc.STAGE_DATE.values(), "date_canceled", "track", "sectors", "us_parties", "kr_parties",
               "amount_usd_bn", "amount_krw_bn", "amount_is_estimate", "summary")


def _coerce(field: str, value):
    """모델 출력은 문자열이다. 숫자·목록 필드는 거래 레코드의 자료형으로 되돌린다."""
    if value in (None, "", "null", "None"):
        return None
    if field in ("amount_usd_bn", "amount_krw_bn", "confidence"):
        try:
            return float(value)
        except (TypeError, ValueError):
            return value
    if field == "amount_is_estimate":
        return str(value).lower() in ("true", "1", "yes", "예")
    if field == "canceled":
        return 1 if str(value).lower() in ("true", "1", "yes", "예") else 0
    if field == "lifecycle":
        return value if value in cc.LIFECYCLES else cc.FORM_TO_LIFECYCLE.get(value, value)
    if field == "sectors" and isinstance(value, str):
        return [s.strip() for s in re.split(r"[,、·/]", value) if s.strip()]
    if field in ("us_parties", "kr_parties"):
        names = value if isinstance(value, list) else [s.strip() for s in re.split(r"[,、·/]", value) if s.strip()]
        return cc.canonical_parties(names)[0]
    return value


def _already_pending(state: dict, target_id: str, task: str) -> bool:
    return any(q["status"] == "proposed" and q["task"] == task and q.get("target_id") == target_id for q in state["proposals"])


def _followup_proposal(state: dict, e: dict, rel: dict, url: str, body: str, today: str) -> dict | None:
    """관계 판정 결과를 B(갱신) 또는 C(재검토) 제안으로 만든다. 설명 세 부분(explain)을 함께 담는다."""
    relation = rel.get("relation")
    if relation in ("unrelated", "same_event"):
        return None
    explain = {"reason": rel.get("reason", ""), "existing": _record_line(e), "found": rel.get("found", ""),
               "recommendation": rel.get("recommendation", "")}
    evidence = {"url": url, "excerpt": (rel.get("evidence") or "")[:500] or body[:500],
                "sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(), "chars": len(body)}
    base = {"created": today, "status": "proposed", "target_id": e["id"], "target_title": e["title"], "relation": relation,
            "explain": explain, "confidence": rel.get("confidence"), "note": rel.get("recommendation", ""), "evidence": evidence}
    if relation == "correction":
        diffs = [{"field": u["field"], "old": e.get(u["field"], u.get("old")), "new": _coerce(u["field"], u["new"]), "reason": u.get("evidence", "")}
                 for u in rel.get("updates", []) if u.get("field") in CORRECTABLE]
        diffs = [d for d in diffs if d["old"] != d["new"] and str(d["old"]) != str(d["new"])]
        if not diffs or _already_pending(state, e["id"], "C"):
            return None
        return dict(base, id=new_id(state, "C", today), task="C", payload={"diffs": diffs})
    new_event = rel.get("new_event") if relation == "new_deal" else None
    if new_event:
        new_event["us_parties"], _ = cc.canonical_parties(new_event.get("us_parties", []))
        new_event["kr_parties"], _ = cc.canonical_parties(new_event.get("kr_parties", []))
    # 단계 상향: 기존보다 높은 단계만. 같거나 낮으면 제안하지 않는다(내리는 것은 correction 의 몫)
    lifecycle = rel.get("lifecycle") if relation == "stage" else None
    if lifecycle and cc.LIFECYCLES.index(lifecycle) <= cc.LIFECYCLES.index(e.get("lifecycle") or "Rumour"):
        lifecycle = None
    canceled = bool(rel.get("canceled")) if relation == "canceled" and not e.get("canceled") else False
    stage_date = (rel.get("stage_date") or "")[:10] or None
    if not new_event and not lifecycle and not canceled:
        return None
    if _already_pending(state, e["id"], "B"):
        return None
    return dict(base, id=new_id(state, "B", today), task="B",
                payload={"new_event": new_event, "updates": [], "lifecycle": lifecycle, "stage_date": stage_date, "canceled": int(canceled)})


def _since_for(state: dict, e: dict) -> str:
    return state["checked"].get(e["id"], {}).get("since") or e["date"]


def _search_since(query: str, since: str) -> list[dict]:
    """사건일(또는 마지막 점검일) 이후의 후속 기사 후보. Google News 한국어·영어."""
    out = []
    q = re.sub(r"[\"'()\[\]–—·,]", " ", query)
    out += [dict(x, engine="google") for x in _rss("https://news.google.com/rss/search", {"q": f"{q} after:{since}", "hl": "ko", "gl": "KR", "ceid": "KR:ko"})[:6]]
    out += [dict(x, engine="google") for x in _rss("https://news.google.com/rss/search", {"q": f"{q} after:{since}", "hl": "en-US", "gl": "US", "ceid": "US:en"})[:4]]
    return out


def task_followup(client, state: dict, events: list[dict], budget: Budget, today: str) -> list[dict]:
    """기존 사건 전부를 검색하고, 처음 보는 기사가 있는 사건만 모델로 판정한다. 결과는 B(갱신) 또는 C(재검토)."""
    targets = [e for e in events if e.get("status") == "confirmed"]
    targets.sort(key=lambda e: (state["checked"].get(e["id"], {}).get("date", "0000-00-00"), e["date"]))
    print(f"[B·C] 기존 사건 {len(targets)}건 검색")
    proposals: list[dict] = []
    overlap_since = (dt.date.fromisoformat(today) - dt.timedelta(days=1)).isoformat()
    stats = {"searched": 0, "articles": 0, "judged": 0}
    for e in targets:
        since = _since_for(state, e)
        query = " ".join(e["us_parties"][:2] + e["kr_parties"][:2]) + " " + re.sub(r"[()（）–—,·]", " ", e["title"])[:40]
        cands = _search_since(query, since)
        stats["searched"] += 1
        time.sleep(0.3)
        n, stopped = 0, False
        for c in cands:
            if n >= MAX_FOLLOWUP_ARTICLES_PER_EVENT:
                break
            if not budget.ok():
                stopped = True
                break
            url = cc._decode_gnews(c["link"]) if c["engine"] == "google" else c["link"]
            if not url or url in state["seen"] or any(d in url for d in cc.PAYWALL_DOMAINS) or url == (e.get("sources") or [{}])[0].get("url"):
                continue
            body, meta = cc.fetch_body(url)
            if len(body) < 300:
                continue
            state["seen"][url] = today
            stats["articles"] += 1
            meta["url"] = url
            try:
                rel, _ = classify_follow(client, e, meta, cc.clip(body))
            except Exception as exc:  # noqa: BLE001 — 한 기사 실패가 하루를 멈추지 않게
                print(f"  [B·C 오류] {e['title'][:30]} — {str(exc)[:100]}"); continue
            budget.spend(); n += 1; stats["judged"] += 1
            p = _followup_proposal(state, e, rel, url, body, today)
            if p:
                proposals.append(p)
                print(f"  [{p['task']}] {e['title'][:30]} — {rel.get('relation')}")
        if stopped:
            print("  호출 상한 — 나머지 사건은 내일"); break
        state["checked"][e["id"]] = {"date": today, "since": overlap_since}
    print(f"[B·C] 검색 {stats['searched']}건 · 새 기사 {stats['articles']}건 · 판정 {stats['judged']}회 · 제안 B {sum(p['task']=='B' for p in proposals)} / C {sum(p['task']=='C' for p in proposals)}")
    return proposals


# ------------------------------------------------------------------ 결정 반영 (코드북 "0. 준비")


DECISION_WORDS = {"approve": "approved", "승인": "approved", "reject": "rejected", "기각": "rejected", "hold": "hold", "보류": "hold",
                  "other": "hold", "기타": "hold"}   # 기타 = 의견만 남기고 보류
DECISION_LINE = re.compile(r"^[-*]?\s*([ABC]-\d{4}-\d{2}-\d{2}-\d{2}|[ABC]-\d{8}-\d{2})\s*[:：]\s*(approve|reject|hold|other|승인|기각|보류|기타)\s*(?:\|\s*(?:의견|Comment)\s*[:：]\s*(.*))?\s*$", re.I | re.M)


def read_decisions() -> dict[str, dict]:
    """CSV 결정. {pid: {decision, note, date, source}}"""
    import csv
    if not DECISIONS.is_file():
        return {}
    out = {}
    with DECISIONS.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            pid = (r.get("proposal_id") or "").strip()
            d = DECISION_WORDS.get((r.get("decision") or "").strip().lower())
            if pid and d:
                out[pid] = {"decision": d, "note": (r.get("note") or "").strip(), "date": (r.get("date") or "").strip(), "source": "csv"}
    return out


def _gh():
    import requests
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        return None, None
    sess = requests.Session()
    sess.headers.update({"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    return sess, repo


def read_issue_decisions() -> tuple[dict[str, dict], list[dict]]:
    """사이트에서 제출한 Issue(라벨 ai-coop-decision). 저장소 소유자·협력자가 쓴 것만 인정한다."""
    sess, repo = _gh()
    if not sess:
        return {}, []
    issues = sess.get(f"https://api.github.com/repos/{repo}/issues", params={"labels": "ai-coop-decision", "state": "open", "per_page": 50}, timeout=30).json()
    out, used = {}, []
    for issue in issues if isinstance(issues, list) else []:
        if issue.get("author_association") not in ("OWNER", "MEMBER", "COLLABORATOR"):
            continue
        n = 0
        for m in DECISION_LINE.finditer(issue.get("body") or ""):
            out[m.group(1)] = {"decision": DECISION_WORDS[m.group(2).lower()], "note": (m.group(3) or "").strip(),
                               "date": (issue.get("created_at") or "")[:10], "source": f"issue#{issue['number']}"}
            n += 1
        if n:
            used.append(issue)
    return out, used


D_SYSTEM = """당신은 한미 AI 협력 사건 데이터베이스의 보조자다. 모델이 낸 제안(사건 코딩)과 연구자의 의견을 받아, 의견에 담긴 수정 지시를 사건 값에 반영한 결과를 돌려준다.
규칙: 연구자 의견이 모델 판정보다 우선한다. 의견이 언급하지 않은 필드는 바꾸지 않는다. 의견이 "맞다", "승인" 처럼 수정 지시가 아니면 아무것도 바꾸지 않는다.
lifecycle 은 Rumour/Signed/Contracted/Operating/Completed(거래가 도달한 단계), canceled 는 true/false, track 은 정부-정부/정부-민간/민간-민간, 분야는 정해진 목록, 금액은 억 달러 숫자. 바꾼 필드마다 changes 에 field/old/new 를 적는다."""

D_SCHEMA = {
    "type": "object",
    "properties": {
        "event": cc.EVENT_SCHEMA,
        "changes": {"type": "array", "items": {"type": "object", "properties": {"field": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}},
                                               "required": ["field", "old", "new"], "additionalProperties": False}},
        "note": {"type": "string"},
    },
    "required": ["event", "changes", "note"],
    "additionalProperties": False,
}


class ReviseError(RuntimeError):
    """의견 반영(revise_with_note) 실패. 원안을 그대로 승인하지 않고 제안을 미결로 남긴다."""


def revise_with_note(event: dict, note: str) -> tuple[dict, list[dict]]:
    """코드북 0단계: 승인 의견에 수정 지시가 있으면 모델이 그 지시대로 제안 값을 고친다(연구자 의견 우선).
    실패하면 ReviseError — 의견이 빠진 원안이 조용히 확정되지 않게."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise ReviseError("ANTHROPIC_API_KEY 없음")
    import anthropic
    client = anthropic.Anthropic()
    base = {k: event.get(k) for k in cc.EVENT_SCHEMA["properties"]}
    for k, v in cc.EVENT_SCHEMA["properties"].items():
        if base.get(k) is None and v.get("type") == "array":
            base[k] = []
        if base.get(k) is None and v.get("type") == "string":
            base[k] = ""
        if base.get(k) is None and v.get("type") == "boolean":
            base[k] = False
        if base.get(k) is None and v.get("type") == "number":
            base[k] = 0.5
        if base.get(k) is None and v.get("type") == "integer":
            base[k] = 2
    user = f"[제안]\n{json.dumps(base, ensure_ascii=False)}\n\n[연구자 의견]\n{note}"
    try:
        r = client.messages.create(model=cc.MODEL, max_tokens=6000, system=D_SYSTEM, messages=[{"role": "user", "content": user}],
                                   output_config={"effort": "medium", "format": {"type": "json_schema", "schema": D_SCHEMA}})
        if r.stop_reason in ("refusal", "max_tokens"):
            raise ReviseError(f"응답 중단: {r.stop_reason}")
        out = json.loads(next(b.text for b in r.content if b.type == "text"))
    except ReviseError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise ReviseError(str(exc)[:120]) from exc
    ev = dict(event); ev.update(out["event"])
    ev["us_parties"], _ = cc.canonical_parties(ev.get("us_parties", [])); ev["kr_parties"], _ = cc.canonical_parties(ev.get("kr_parties", []))
    return ev, out.get("changes", [])


def apply_proposal(p: dict, doc: dict, today: str, note: str = "") -> str:
    """승인된 제안을 사건 파일에 반영한다. 의견에 수정 지시가 있으면 먼저 revise_with_note 로 고친다(실패하면 ReviseError, 반영 안 함)."""
    events = doc["events"]
    by_id = {e["id"]: e for e in events}
    changed_by_note: list[dict] = []
    if note and p["task"] == "A":
        p["payload"], changed_by_note = revise_with_note(p["payload"], note)
    if note and p["task"] == "B" and p["payload"].get("new_event"):
        p["payload"]["new_event"], changed_by_note = revise_with_note(p["payload"]["new_event"], note)
    def stamp(ev: dict, src: dict | None) -> dict:
        ev = dict(ev)
        ev.setdefault("id", f"{(ev.get('date') or today).replace('-', '')}-{hashlib.sha1((ev.get('date', '') + ev.get('title', '')).encode()).hexdigest()[:8]}")
        # track 은 기관 마스터의 type 으로 기계적으로 정한다(코드북). 마스터에 없는 기관뿐이면 모델 값을 둔다.
        ev["track"] = cc.derive_track(ev.get("us_parties", []), ev.get("kr_parties", [])) or ev.get("track")
        lifecycle = ev.get("lifecycle") if ev.get("lifecycle") in cc.LIFECYCLES else "Rumour"
        stages = {col: None for col in cc.STAGE_DATE.values()}
        stages[cc.STAGE_DATE[lifecycle]] = ev.get("date") or today   # 첫 관측 단계의 날짜 = 거래의 date
        ev.update({"schema_version": cc.SCHEMA_VERSION, "status": "confirmed", "coded_by": cc.MODEL, "approved_by": "researcher", "approved_on": today,
                   "administration": cc.administration(ev.get("date") or today), "lifecycle": lifecycle, **stages,
                   "canceled": 1 if ev.get("canceled") in (True, 1, "1", "true") else 0, "date_canceled": (ev.get("date") if ev.get("canceled") in (True, 1, "1", "true") else None),
                   "merged_from": [], "updates": [],
                   # 1순위 출처(공식 문서·보도자료면 그것) + 기사(보조). 연구자 지시 2026-10-24
                   "sources": ([{"url": src["url"], "grade": ev.get("source_grade")}]
                               + ([{"url": src["article_url"], "grade": 2}] if src.get("article_url") and src["article_url"] != src["url"] else [])) if src else [],
                   "proposal_id": p["id"]})
        for k in ("summary", "note"):
            ev.setdefault(k, "")
        ev.pop("prior_event_hint", None); ev.pop("form", None)
        return ev
    if p["task"] == "A":
        ev = stamp(p["payload"], p["evidence"])
        if note:
            ev["researcher_note"] = note
            for ch in changed_by_note:
                ev["updates"].append({"date": today, "field": ch["field"], "old": ch["old"], "new": ch["new"], "evidence": "연구자 의견: " + note, "proposal_id": p["id"]})
        if ev["id"] in by_id:
            return f"{p['id']}: 같은 id 의 사건이 이미 있음 — 건너뜀"
        events.append(ev)
        return f"{p['id']}: 사건 추가 {ev['title']}" + (f" (의견 반영 {len(changed_by_note)}개 필드)" if changed_by_note else "")
    target = by_id.get(p["target_id"])
    if not target:
        return f"{p['id']}: 대상 사건 {p['target_id']} 없음"
    if note:
        target["researcher_note"] = ((target.get("researcher_note") or "") + f" [{today}] " + note).strip()
    if p["task"] == "B":
        pl, done = p["payload"], []
        stage_date = (pl.get("stage_date") or today)[:10]
        if pl.get("new_event"):   # 같은 당사자의 별개 새 거래
            ev = stamp(pl["new_event"], p["evidence"]); ev["related_to"] = target["id"]
            events.append(ev); done.append(f"새 거래 추가 {ev['title']}")
        new_stage = pl.get("lifecycle")
        if new_stage in cc.LIFECYCLES and cc.LIFECYCLES.index(new_stage) > cc.LIFECYCLES.index(target.get("lifecycle") or "Rumour"):
            target.setdefault("updates", []).append({"date": today, "field": "lifecycle", "old": target.get("lifecycle"), "new": new_stage,
                                                     "stage_date": stage_date, "url": p["evidence"]["url"], "proposal_id": p["id"]})
            target["lifecycle"] = new_stage; target[cc.STAGE_DATE[new_stage]] = stage_date
            target["sources"] = (target.get("sources") or []) + [{"url": p["evidence"]["url"], "grade": None}]
            done.append(f"lifecycle={new_stage} ({stage_date})")
        if pl.get("canceled") and not target.get("canceled"):
            target.setdefault("updates", []).append({"date": today, "field": "canceled", "old": 0, "new": 1, "stage_date": stage_date, "url": p["evidence"]["url"], "proposal_id": p["id"]})
            target["canceled"] = 1; target["date_canceled"] = stage_date; done.append(f"canceled=1 ({stage_date})")
        return f"{p['id']}: " + ", ".join(done or ["반영할 내용 없음"])
    if p["task"] == "C":
        done = []
        for d in p["payload"]["diffs"]:
            if d["field"] not in CORRECTABLE:
                continue
            old = target.get(d["field"]); target[d["field"]] = d["new"]
            target.setdefault("updates", []).append({"date": today, "field": d["field"], "old": old, "new": d["new"], "evidence": d.get("reason", ""), "url": p["evidence"]["url"], "proposal_id": p["id"]})
            done.append(f"{d['field']}: {old} → {d['new']}")
            if d["field"] == "lifecycle" and d["new"] in cc.LIFECYCLES and not target.get(cc.STAGE_DATE[d["new"]]):
                target[cc.STAGE_DATE[d["new"]]] = target.get("date")   # 단계 정정이면 그 단계의 날짜도 있어야 한다
        if any(d["field"] in cc.STAGE_DATE.values() for d in p["payload"]["diffs"]):
            dates = [target.get(c) for c in cc.STAGE_DATE.values() if target.get(c)]
            if dates and min(dates) != target.get("date"):
                target["date"] = min(dates); target["administration"] = cc.administration(target["date"])
        if any(d["field"] in ("us_parties", "kr_parties") for d in p["payload"]["diffs"]):
            track = cc.derive_track(target.get("us_parties", []), target.get("kr_parties", []))   # 주체가 바뀌면 track 도 마스터로 다시
            if track and track != target.get("track"):
                target.setdefault("updates", []).append({"date": today, "field": "track", "old": target.get("track"), "new": track, "evidence": "주체 정정에 따라 기관 마스터 type 으로 다시 정함", "proposal_id": p["id"]})
                target["track"] = track; done.append(f"track → {track}")
        return f"{p['id']}: " + ", ".join(done or ["반영할 내용 없음"])
    return f"{p['id']}: 알 수 없는 task"


def cmd_apply(today: str) -> int:
    state = load_state(); doc = load_events()
    # 미결 A 제안 중 같은 거래는 하나로 합친다(예전 실행이 남긴 중복 정리)
    pending_a = [p for p in state["proposals"] if p["task"] == "A" and p["status"] == "proposed"]
    kept_ids = {k["id"] for k in dedup_proposals(pending_a, [])}
    merged = 0
    for p in pending_a:
        if p["id"] not in kept_ids:
            p["status"] = "merged"; merged += 1
    if merged:
        save_state(state); print(f"[apply] 중복 제안 {merged}건을 대표 제안에 합침")
    pending = {p["id"]: p for p in state["proposals"] if p["status"] == "proposed"}
    decisions = read_decisions()
    issue_decisions, issues = read_issue_decisions()
    decisions.update(issue_decisions)
    lines = []
    for pid, d in decisions.items():
        p = pending.get(pid)
        if not p:
            continue
        p.pop("apply_error", None)
        if d["decision"] == "hold":
            if d["note"]:
                p["hold_note"] = d["note"]
            lines.append(f"{pid}: 보류" + (f" ({d['note'][:60]})" if d["note"] else "")); continue
        if d["decision"] == "approved":
            try:
                lines.append(apply_proposal(p, doc, today, note=d["note"])); p["status"] = "applied"
            except ReviseError as exc:   # 의견을 반영하지 못함 — 원안을 확정하지 않고 미결로 남긴다. 카드에 사유가 보인다
                p["apply_error"] = f"{today} The comment could not be applied and the item remains pending ({exc}). Submit again or approve without a comment"
                lines.append(f"{pid}: 반영 실패 — 의견 반영 오류 ({str(exc)[:60]}), 미결로 남김"); continue
        else:
            lines.append(f"{pid}: 기각" + (f" ({d['note'][:60]})" if d["note"] else "")); p["status"] = "rejected"
        p["decided"] = d["date"] or today; p["decision_note"] = d["note"]; p["decision_source"] = d["source"]
    if lines:
        save_events(doc); save_state(state)
        print("[apply] " + "; ".join(lines))
    else:
        print(f"[apply] 반영할 결정 없음 (미결 {len(pending)}건)")
    sess, repo = _gh()
    if sess:
        for issue in issues:
            mine = [l for l in lines if any(l.startswith(pid) for pid, d in issue_decisions.items() if d["source"] == f"issue#{issue['number']}")]
            body = f"반영 결과 ({today})\n\n" + ("\n".join(f"- {l}" for l in mine) if mine else "- 해당 제안이 미결 목록에 없어 반영할 것이 없었습니다.")
            sess.post(issue["comments_url"], json={"body": body}, timeout=30)
            sess.patch(issue["url"], json={"state": "closed"}, timeout=30)
    return 0


# ------------------------------------------------------------------ 화면용 영문 표기 (2026-12-30)

T_SYSTEM = """You translate Korean database entries on Korea-U.S. AI cooperation deals into English for an academic research website.
Rules: keep every number, date, name, stage value (Rumour, Signed, Contracted, Operating, Completed) and degree of certainty exactly as in the source. Do not add, omit or strengthen claims. Use plain academic English, no slogans, no em dashes. Amounts: 1억 달러 = USD 100 million, 10억 달러 = USD 1 billion, 1조 원 = KRW 1 trillion.
Deal titles follow the pattern "Party A–Party B, noun phrase (amount)". Use official English names of organisations. Mark a quotation translated from a Korean article with (translated).
Return one item for each input item with the same i."""

T_SCHEMA = {
    "type": "object",
    "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {"i": {"type": "integer"}, "en": {"type": "string"}},
                                                        "required": ["i", "en"], "additionalProperties": False}}},
    "required": ["items"],
    "additionalProperties": False,
}
SEED_EN = DATA / "seed" / "ai_coop" / "ai_coop_en_20261230.json"
MAX_T_CALLS = 4          # 하루 번역 호출 상한. 남은 글은 다음 날 옮기고 그때까지 화면에 원문이 보인다
T_CHARS = 6000           # 한 번에 보내는 원문 글자 수
HANGUL = re.compile("[가-힣]")


def screen_strings(state: dict, events: list[dict]) -> list[str]:
    """화면에 보이는 한국어 문자열. 원문 발췌와 다른 기사 제목은 원어로 보이므로 뺀다."""
    out: dict[str, None] = {}

    def walk(o):
        if isinstance(o, str):
            if HANGUL.search(o):
                out[o] = None
        elif isinstance(o, list):
            for x in o:
                walk(x)
        elif isinstance(o, dict):
            for k, x in o.items():
                if k not in ("excerpt", "extra_sources", "evidence_text", "sources"):
                    walk(x)

    for e in events:
        if e.get("status") != "rejected":
            walk({k: e.get(k) for k in ("title", "summary", "note", "us_parties", "kr_parties", "sectors", "track", "administration")})
            for u in e.get("updates") or []:
                walk({k: u.get(k) for k in ("old", "new", "evidence")})
    for p in state["proposals"]:
        if p["status"] == "proposed":
            walk({k: v for k, v in p.items() if k != "evidence"})
    return list(out)


def translate_new(client, state: dict, events: list[dict]) -> int:
    """영문 표기가 없는 글을 옮겨 state["en"] 에 쌓는다. 실패해도 일일 실행은 계속한다. 코딩과 제안에는 쓰지 않는다."""
    done = state.setdefault("en", {})
    seed = json.loads(SEED_EN.read_text(encoding="utf-8")) if SEED_EN.is_file() else {}
    todo = [s for s in screen_strings(state, events) if s not in seed and s not in done and not re.match(r"^정부\(.+\)$", s)]
    n = 0
    for _ in range(MAX_T_CALLS):
        batch: list[str] = []
        while todo and (not batch or sum(map(len, batch)) + len(todo[0]) <= T_CHARS):
            batch.append(todo.pop(0))
        if not batch:
            break
        try:
            r = client.messages.create(model=cc.MODEL, max_tokens=16000, system=T_SYSTEM,
                                       messages=[{"role": "user", "content": json.dumps([{"i": i, "ko": s} for i, s in enumerate(batch)], ensure_ascii=False)}],
                                       output_config={"effort": "low", "format": {"type": "json_schema", "schema": T_SCHEMA}})
            if r.stop_reason in ("refusal", "max_tokens"):
                raise RuntimeError(f"응답 중단: {r.stop_reason}")
            items = json.loads(next(b.text for b in r.content if b.type == "text"))["items"]
        except Exception as exc:  # noqa: BLE001  번역 실패는 화면에 원문을 보이는 것으로 끝난다
            print(f"[translate] 실패: {str(exc)[:120]}"); break
        for it in items:
            if 0 <= it["i"] < len(batch) and it["en"].strip():
                done[batch[it["i"]]] = it["en"].strip(); n += 1
    print(f"[translate] {n}건 옮김, 남은 {len(todo)}건")
    return n


# ------------------------------------------------------------------ daily


def cmd_daily(today: str) -> int:
    import anthropic
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("[daily] ANTHROPIC_API_KEY 없음"); return 1
    state = load_state(); doc = load_events(); events = doc["events"]
    system = cc.build_system(events)
    client = anthropic.Anthropic()
    budget = Budget(MAX_DAILY_CALLS)
    cands = prefilter(discover())
    props = task_a(client, system, state, events, budget, today, cands)
    props += task_followup(client, state, events, budget, today)
    state["proposals"] += props
    save_state(state)
    if translate_new(client, state, events):
        save_state(state)
    pending_total = sum(1 for p in state["proposals"] if p["status"] == "proposed")
    n = {k: sum(p["task"] == k for p in props) for k in "ABC"}
    line = f"제안 A {n['A']} · B {n['B']} · C {n['C']} · 호출 {budget.used}회 · 누적 미결 {pending_total}건"
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(f"## 패널 2 — 일일 판단 요청 {today}\n\n- {line}\n- 판단 대기: {os.environ.get('SITE_URL', '')}/review.html\n")
    if os.environ.get("GITHUB_OUTPUT"):   # 워크플로의 메일 본문
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"line={line}\n")
    print(f"[daily] {line}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["daily", "apply"])
    p.add_argument("--date", default=dt.date.today().isoformat())
    a = p.parse_args()
    if a.cmd == "apply":
        return cmd_apply(a.date)
    return cmd_daily(a.date)


if __name__ == "__main__":
    sys.exit(main())
