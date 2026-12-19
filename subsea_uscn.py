"""패널 3(미-중) 이식 그림: 영-미 패널(subsea_history)의 국적 비중, 중개 중심성, 해역 구성, 시기별 지도를 미국 대 중국으로 그린다(2026-12-19).

자료: data/seed/subsea_uscn_20261219.json
- 대상: 망 그림(subsea_pacific 시드)과 같은 79건(2000~2026 개통 + TeleGeography 2026년 12월 지도의 계획 케이블).
- cables: TeleGeography 착지국(홍콩, 마카오 = 중국, 괌 등 = 미국), 소유사(owners)와 본사 국적(own_iso, 미확인 = null), 공급사(suppliers)와
  국적(sup_iso), IHO 해역 묶음별 경로 km(group_km), 가장 긴 묶음(main_group), 태평양 횡단 여부(transpacific).
- dec: 개통 5년 코호트(2000~2004 … 2025~2030)별 미국과 중국 비중(운영사, 제조사, 착지), 해역 구성(bas), 태평양 횡단 수(tro).
- cent: 국가 단위 망(같은 케이블에 함께 착지한 두 나라를 잇는 선)의 정규화 매개 중심성, 그 해까지 최근 W년(20, 25, 30) 개통분.
- snaps: 망 그림의 세 시기별 국가 단위 연결선과 연결 수. cen: 대표 좌표(미국 = 캘리포니아).
그림 함수는 subsea_history 의 것을 그대로 쓴다(방법 전파).
"""
from __future__ import annotations

import json
from pathlib import Path

import subsea_history as hi

SEED = Path(__file__).parent / "data" / "seed" / "subsea_uscn_20261219.json"
US, CN, BOTH, GRAY = hi.US, hi.GB, hi.BOTH, hi.GRAY   # 미국 파랑, 경쟁국 빨강(영-미 패널의 영국 색과 같은 자리)
KO = {"USA": "미국", "CHN": "중국", "JPN": "일본", "KOR": "한국", "TWN": "대만", "PHL": "필리핀", "SGP": "싱가포르", "IDN": "인도네시아",
      "MYS": "말레이시아", "VNM": "베트남", "THA": "태국", "AUS": "호주", "NZL": "뉴질랜드", "BRN": "브루나이", "FJI": "피지", "PNG": "파푸아뉴기니",
      "PLW": "팔라우", "TLS": "동티모르", "KHM": "캄보디아", "FSM": "미크로네시아", "TON": "통가", "KIR": "키리바시", "CAN": "캐나다", "MEX": "멕시코",
      "SLB": "솔로몬제도", "FRA": "프랑스"}
GCOL = {"G1": "#c05621", "G2": "#d69e2e", "G3": "#319795", "G4": "#2a4365", "G5": "#805ad5", "G6": "#a3bffa", "G7": "#68d391", "G8": "#cbd5e0"}
GSHORT = {"G1": "남중국해", "G2": "동중국해와 동해", "G3": "필리핀해", "G4": "태평양", "G5": "인도네시아 해역",
          "G6": "말라카와 태국만", "G7": "오세아니아 연해", "G8": "기타"}   # 해역 구성은 코드북


def load(path: Path = SEED) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def fig_shares(d: dict) -> str:
    return hi.fig_shares(d, a=("USA", US, "미국"), b=("CHN", CN, "중국"), span=(2000, 2031), ticks=(2000, 2010, 2020),
                         step=5, pike=False, land_title="착지", rows=d["dec"])


def fig_cent(d: dict) -> str:
    return hi.fig_cent(d, a=("u", US, "미국"), b=("c", CN, "중국"), span=(2004, 2030), tick=2, vmax=0.7, main_w=25,
                       note="선: 최근 25년 개통분, 띠: 20~30년", marks=())


def fig_basin(d: dict) -> str:
    basins = [(g["id"], GSHORT[g["id"]], GCOL[g["id"]]) for g in d["groups"]]
    return hi.fig_basin(d, basins=basins, rows=d["dec"], top_note="막대 위 숫자: 태평양 횡단 케이블 수(미국 본토, 알래스카, 하와이와 아시아를 잇는 것)",
                        top_label=lambda r: str(r["tro"]), x_label=lambda r: f'{r["d"]}~{r["d"] + (5 if r["d"] == 2025 else 4)}')


def fig_maps(d: dict, land: list) -> str:
    dd = dict(d, land=land)

    def title(sn):
        return f'시기 {sn["label"]}: {sn["y0"]}~{sn["y1"]}년 개통' + (" 및 계획" if sn["plan"] else "")

    def foot(sn):
        top = sorted(sn["nodes"], key=lambda n: -n["d"])[:3]
        return f'케이블 {sn["nc"]}건, 상위 ' + ", ".join(f'{n["k"]} {n["d"]}' for n in top)   # 영-미 지도와 같은 표기(ISO3)

    return hi.fig_maps_region(dd, lon=(92, 248), lat=(-48, 50), cols=3, colors={"U": US, "C": CN, "B": BOTH, "O": GRAY},
                              legend=[("line", US, "미국 착지"), ("line", CN, "중국 착지"), ("line", BOTH, "미중 직결"), ("line", GRAY, "기타")],
                              node_color=lambda k: US if k == "USA" else CN if k == "CHN" else "#4a5568", title_of=title, foot_of=foot)
