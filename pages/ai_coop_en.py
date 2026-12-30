"""한미 AI 협력 자료의 화면용 영문 표기. 자료 원본(data/ai_coop_events.json, ai_coop_state.json)은 한국어 그대로 두고 화면과 내려받기 파일만 영어로 바꾼다.

번역은 원문 문자열 전체를 열쇠로 찾는다. 두 곳에서 읽는다.
  1. data/seed/ai_coop/ai_coop_en_20261230.json   2026-12-30 까지의 거래, 제안, 기관, 분야 표기
  2. data/ai_coop_state.json 의 "en"              그 뒤 새로 들어온 글(collect/ai_coop_tasks.py 의 translate_new 가 매일 채운다)
없으면 원문을 그대로 보인다.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
SEED = HERE / "data" / "seed" / "ai_coop" / "ai_coop_en_20261230.json"
STATE = HERE / "data" / "ai_coop_state.json"
GOV = {"미국": "United States", "한국": "South Korea"}
_map: dict | None = None


def table() -> dict:
    global _map
    if _map is None:
        _map = json.loads(SEED.read_text(encoding="utf-8")) if SEED.is_file() else {}
        if STATE.is_file():
            _map = {**json.loads(STATE.read_text(encoding="utf-8")).get("en", {}), **_map}
    return _map


def en(v):
    """문자열, 목록, 사전 안의 한국어를 영문 표기로 바꾼다. 사전의 열쇠는 그대로 둔다."""
    if isinstance(v, str):
        m = re.match(r"^정부\((.+)\)$", v)
        return table().get(v) or (f"Government ({GOV.get(m.group(1), m.group(1))})" if m else v)
    if isinstance(v, list):
        return [en(x) for x in v]
    if isinstance(v, dict):
        return {k: en(x) for k, x in v.items()}
    return v


def usd(v) -> str:
    """억 달러 단위 값 → 영문 금액."""
    return "" if v is None else f"USD {v / 10:g} billion" if v >= 10 else f"USD {v * 100:g} million"
