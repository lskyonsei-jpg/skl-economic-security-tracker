"""패널 3: 해저케이블 밸류체인 전 주기 디커플링 지표와 그림.

자료: data/seed/subsea_chain_20261217.json(케이블별 착지국·소유·공급·경로 태그),
      data/seed/subsea_pacific_20261217.json(태평양 45건 설계 용량·시기).
'병목' = 중국·홍콩 착지 또는 남중국해 9단선 근사 범위 통과(중국 관할 주장 해역). 루손해협 같은 자연 병목은 따로 센다.
"""
from __future__ import annotations
import html, json, re
from pathlib import Path

ROOT = Path(__file__).parent / "data" / "seed"
SEED = ROOT / "subsea_chain_20261217.json"
PAC = ROOT / "subsea_pacific_20261217.json"
FONT = "'Malgun Gothic','Noto Sans KR','Apple SD Gothic Neo',sans-serif"
C1, C2 = "#a0aec0", "#2b6cb0"          # 시기 1, 시기 2
TYC = {"병목": "#e15759", "리던던시": "#9cb3d4", "인디펜던스": "#2b6cb0"}
NODES = ["미국", "중국", "일본", "한국", "대만", "필리핀", "싱가포르", "인도네시아", "말레이시아", "베트남", "태국", "호주"]


def load() -> tuple[dict, dict]:
    return json.loads(SEED.read_text(encoding="utf-8")), json.loads(PAC.read_text(encoding="utf-8"))


def bott(c: dict) -> bool:
    return c["cn_land"] or c["scs"]


def pairs(c: dict) -> set:
    m = [x for x in c["major"] if x in NODES]
    return {(a, b) for i, a in enumerate(m) for b in m[i + 1:]}


def pac_rows(chain: dict, pac: dict) -> list[dict]:
    by = {c["name"]: c for c in chain["cables"]}
    rows = []
    for p in pac["cables"]:
        c = by[p["name"]]
        a1, z1 = pac["periods"]["1"]
        rows.append({**c, "tbps": p["tbps"], "period": "1" if a1 <= p["rfs"] <= z1 else "2",
                     "us_land": "미국" in c["major"]})
    return rows


def typology(chain: dict, rows: list[dict], pac: dict) -> None:
    """병목 / 리던던시(이미 병목 없이 이어진 국가쌍만 보강) / 인디펜던스(병목 없는 직결이 없던 국가쌍을 새로 엶)."""
    for r in rows:
        a = pac["periods"][r["period"]][0]
        base = set()
        for c in chain["cables"]:
            if not c["planned"] and c["rfs"] and c["rfs"] < a and not bott(c):
                base |= pairs(c)
        r["new_pairs"] = sorted(pairs(r) - base)
        r["typ"] = "병목" if bott(r) else ("인디펜던스" if r["new_pairs"] else "리던던시")


def share(rows, f):
    n = sum(1 for r in rows if f(r))
    cw = [r for r in rows if r["tbps"] is not None]
    tot = sum(r["tbps"] for r in cw)
    w = sum(r["tbps"] for r in cw if f(r))
    return {"n": n, "N": len(rows), "w": round(w, 1), "W": round(tot, 1), "pn": n / len(rows) if rows else 0, "pw": w / tot if tot else 0}


def metrics() -> dict:
    chain, pac = load()
    rows = pac_rows(chain, pac)
    typology(chain, rows, pac)
    out = {"periods": pac["periods"], "rows": rows, "own": {}, "typ": {}, "sup": {}}
    for p in ("1", "2"):
        R = [r for r in rows if r["period"] == p]
        U = [r for r in R if r["us_land"]]
        out["own"][p] = {"cn_us": share(U, lambda r: r["cn_own"]), "cn_all": share(R, lambda r: r["cn_own"]),
                         "solo": share(R, lambda r: r["n_owners"] == 1), "big": share(R, lambda r: r["big"]),
                         "cons5": share(R, lambda r: r["n_owners"] >= 5)}
        out["typ"][p] = {t: share(R, lambda r, t=t: r["typ"] == t) for t in TYC}
        out["typ_us"] = out.get("typ_us", {})
        out["typ_us"][p] = {t: share(U, lambda r, t=t: r["typ"] == t) for t in TYC}
        out["sup"][p] = {"hmn_us": share(U, lambda r: r["sup_cn"]), "hmn_all": share(R, lambda r: r["sup_cn"]),
                         "cn_built_west": share([r for r in R if r["cn_land"]], lambda r: bool(r["suppliers"]) and not r["sup_cn"])}
    us = [r for r in rows if r["us_land"]]
    out["stock_us"] = share(us, lambda r: r["cn_land"])           # 2008년 이후 개통, 운용 중 미국 착지 케이블
    cur = [c for c in chain["cables"] if c["src"] == "cur" and not c["planned"] and c["rfs"] and c["rfs"] <= 2026]
    expo = {}
    for v in NODES:
        cs = [c for c in cur if v in c["major"]]
        e = [c for c in cs if bott(c)]
        expo[v] = {"n": len(cs), "e": len(e), "p": len(e) / len(cs) if cs else 0, "new": sum(1 for c in cs if c["rfs"] >= 2019)}
    out["expo"] = expo
    out["korea"] = sorted([c for c in cur if "한국" in c["major"]], key=lambda c: c["rfs"])
    out["korea_plan"] = sorted([c for c in chain["cables"] if c["planned"] and "한국" in c["major"]], key=lambda c: c["rfs"] or 0)
    return out


# ---------- 그림 ----------
def _svg(W, H, body, title=None):
    inner = "".join(body)
    if title:
        inner = f'<text x="24" y="34" font-size="22" font-weight="700" fill="#1a202c">{html.escape(title)}</text>' + inner
    inner = re.sub(r'font-size="([0-9.]+)"', r'style="font-size:\1px"', inner)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'style="font-family:{FONT};letter-spacing:0;background:#fff;max-width:100%;height:auto;display:block">'
            f'<rect width="{W}" height="{H}" fill="#fff"/>{inner}</svg>')


def _t(x, y, s, size=15, fill="#2d3748", anchor="start", weight=400):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{html.escape(str(s))}</text>'


def fig_owner(m: dict, title=None) -> str:
    """1단계: 시기 1 → 시기 2 용량 비중(아령 그림). 괄호는 건수."""
    items = [("미국 착지 케이블의 중국계 소유 참여", "cn_us"), ("전체 케이블의 중국계 소유 참여", "cn_all"),
             ("단독 소유 케이블", "solo"), ("5곳 이상 컨소시엄 케이블", "cons5"), ("빅테크 참여 케이블", "big")]
    W, H = 1100, 120 + 70 * len(items)
    x0, x1 = 400, 1040
    top = 60 if title else 20
    b = []
    for k in range(0, 101, 25):
        x = x0 + (x1 - x0) * k / 100
        b.append(f'<line x1="{x}" y1="{top + 20}" x2="{x}" y2="{top + 30 + 70 * len(items)}" stroke="#edf2f7"/>' + _t(x, top + 14, f"{k}%", 13, "#718096", "middle"))
    for i, (lab, key) in enumerate(items):
        y = top + 60 + 70 * i
        a, z = m["own"]["1"][key], m["own"]["2"][key]
        xa, xz = x0 + (x1 - x0) * a["pw"], x0 + (x1 - x0) * z["pw"]
        b.append(_t(24, y + 5, lab, 17, "#1a202c"))
        b.append(f'<line x1="{xa:.1f}" y1="{y}" x2="{xz:.1f}" y2="{y}" stroke="#cbd5e0" stroke-width="5"/>')
        b.append(f'<circle cx="{xa:.1f}" cy="{y}" r="10" fill="{C1}"/><circle cx="{xz:.1f}" cy="{y}" r="10" fill="{C2}"/>')
        left, right = (xa, xz) if xa <= xz else (xz, xa)
        la, lz = (a, z) if xa <= xz else (z, a)
        b.append(_t(left - 16, y + 5, f"{la['pw']:.0%} ({la['n']}/{la['N']}건)", 14, "#4a5568", "end"))
        b.append(_t(right + 16, y + 5, f"{lz['pw']:.0%} ({lz['n']}/{lz['N']}건)", 14, "#4a5568"))
    ly = H - 24
    b.append(f'<circle cx="34" cy="{ly - 5}" r="8" fill="{C1}"/>' + _t(48, ly, "시기 1 (2008~2018 개통)", 15))
    b.append(f'<circle cx="270" cy="{ly - 5}" r="8" fill="{C2}"/>' + _t(284, ly, "시기 2 (2019~2026 개통)", 15))
    b.append(_t(1040, ly, "값 = 설계 용량 비중, 괄호 = 건수", 14, "#718096", "end"))
    return _svg(W, H, b, title)


def fig_typ(m: dict, title=None) -> str:
    """2단계: 병목/리던던시/인디펜던스 구성, 건수와 용량, 시기 1·2."""
    W, H = 1100, 330
    top = 60 if title else 20
    x0, x1 = 230, 1060
    b = []
    rows = [("시기 1 건수", "1", "n"), ("시기 1 용량", "1", "w"), ("시기 2 건수", "2", "n"), ("시기 2 용량", "2", "w")]
    for i, (lab, p, k) in enumerate(rows):
        y = top + 20 + 52 * i + (14 if i >= 2 else 0)
        b.append(_t(24, y + 25, lab, 17, "#1a202c"))
        tot = sum(m["typ"][p][t][k] for t in TYC)
        x = x0
        for t, col in TYC.items():
            v = m["typ"][p][t][k]
            w = (x1 - x0) * v / tot if tot else 0
            b.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="38" fill="{col}"/>')
            if w > 44:
                lab2 = f"{v / tot:.0%}" + (f" ({v}건)" if k == "n" else "")
                b.append(_t(x + w / 2, y + 25, lab2, 15, "#fff" if t != "리던던시" else "#1a202c", "middle", 700))
            x += w
    ly = H - 22
    for j, (t, col) in enumerate(TYC.items()):
        desc = {"병목": "병목: 중국·홍콩 착지 또는 남중국해 통과", "리던던시": "리던던시: 병목 없이 이미 이어진 국가쌍 보강",
                "인디펜던스": "인디펜던스: 병목 없는 직결이 없던 국가쌍을 새로 엶"}[t]
        xx = 24 + j * 355
        b.append(f'<rect x="{xx}" y="{ly - 14}" width="16" height="16" fill="{col}"/>' + _t(xx + 24, ly, desc, 14))
    return _svg(W, H, b, title)


def fig_expo(m: dict, title=None) -> str:
    """4단계: 운용 중 국제 케이블 중 중국 관할 노출 비중(국가별)."""
    E = m["expo"]
    order = sorted([v for v in NODES if v != "중국"], key=lambda v: -E[v]["p"])
    W, H = 1100, 90 + 46 * len(order)
    top = 60 if title else 20
    x0, x1 = 170, 900
    b = []
    for i, v in enumerate(order):
        y = top + 10 + 46 * i
        e = E[v]
        w = (x1 - x0) * e["p"]
        col = "#e15759" if v == "한국" else "#cbd5e0"
        b.append(_t(150, y + 22, v, 17, "#1a202c", "end", 700 if v == "한국" else 400))
        b.append(f'<rect x="{x0}" y="{y + 4}" width="{w:.1f}" height="26" fill="{col}"/>')
        b.append(_t(x0 + w + 10, y + 23, f"{e['p']:.0%}  ({e['e']}/{e['n']}건)", 15, "#2d3748"))
        b.append(_t(1060, y + 23, f"{e['new']}건", 15, "#4a5568", "end"))
    b.append(_t(1060, top, "2019~2026 개통", 13, "#718096", "end"))
    ly = H - 20
    b.append(_t(24, ly, "막대 = 운용 중 국제 케이블 중 중국·홍콩 착지 또는 남중국해 통과 비중(TeleGeography 현행, 2026.12)", 14, "#718096"))
    return _svg(W, H, b, title)


def fig_stock(m: dict, title=None) -> str:
    """3단계: 2008년 이후 개통·운용 중 미국 착지 케이블 중 중국·홍콩에도 닿는 비중, 건수 vs 용량."""
    s = m["stock_us"]
    W, H = 1100, 200
    top = 50 if title else 10
    x0, x1 = 230, 1060
    b = []
    for i, (lab, p, txt) in enumerate((("건수", s["pn"], f"{s['n']}/{s['N']}건"), ("설계 용량", s["pw"], f"{s['w']:.0f}/{s['W']:.0f} Tbps"))):
        y = top + 20 + 60 * i
        b.append(_t(24, y + 26, lab, 17, "#1a202c"))
        b.append(f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="38" fill="#edf2f7"/>')
        b.append(f'<rect x="{x0}" y="{y}" width="{(x1 - x0) * p:.1f}" height="38" fill="#e15759"/>')
        b.append(_t(x0 + (x1 - x0) * p + 12, y + 26, f"{p:.0%}  ({txt})", 16, "#1a202c", "start", 700))
    b.append(_t(24, H - 16, "TPE(2008), AAG(2009), NCP(2018)이 중국·홍콩에도 닿는 미국 착지 케이블이다.", 14, "#718096"))
    return _svg(W, H, b, title)


STAGES = [
    ("1", "기획·투자·심사", "신규망", "미·홍콩 직결 신청 불허", ["2017~2019 신청 4건", "허가 0건"], "차단", 4),
    ("2", "제조·포설·경로", "신규망", "중국 관할 해역 우회", ["미국 착지 신규 케이블", "병목 경유 용량 {typ_us1} → {typ_us2}"], "우회", 3),
    ("3", "운영·장비·용량", "기존망", "철거 없이 장비 추가·신규 계약 금지", ["미중 직결 3건 유지", "용량 비중 {stock}"], "동결", 2),
    ("4", "유지보수·수리", "기존망", "해저 구간 수리는 30일 신고만", ["수리 전담선 20~25척", "수리 착수 50일+(2024)"], "예외(신고)", 1),
]


def fig_frame(m: dict) -> str:
    """전 주기 4단계 틀: 단계, 대상, 조치, 핵심 수치, 디커플링 강도."""
    fill = {"typ_us1": f'{m["typ_us"]["1"]["병목"]["pw"]:.0%}', "typ_us2": f'{m["typ_us"]["2"]["병목"]["pw"]:.0%}',
            "stock": f'{m["stock_us"]["pw"]:.0%}'}
    W, H = 1500, 470
    bw, gap, x0, y0 = 318, 46, 40, 70
    b = []
    for gi, (lab, xs, col) in enumerate((("신규망 (새로 까는 케이블)", 0, "#ebf4ff"), ("기존망 (이미 운용 중인 케이블)", 2, "#fff5f5"))):
        gx = x0 + xs * (bw + gap) - 16
        b.append(f'<rect x="{gx}" y="22" width="{2 * bw + gap + 32}" height="{H - 40}" rx="12" fill="{col}"/>')
        b.append(_t(gx + 18, 50, lab, 17, "#4a5568", "start", 700))
    shade = {4: "#c53030", 3: "#dd6b20", 2: "#d69e2e", 1: "#a0aec0"}
    for i, (no, name, tgt, act, nums, word, lv) in enumerate(STAGES):
        x = x0 + i * (bw + gap)
        b.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="350" rx="10" fill="#fff" stroke="#cbd5e0"/>')
        b.append(_t(x + 20, y0 + 42, f"{no}단계", 16, "#718096"))
        b.append(_t(x + 20, y0 + 74, name, 24, "#1a202c", "start", 700))
        b.append(_t(x + 20, y0 + 122, act, 17, "#2d3748"))
        for j, s in enumerate(nums):
            b.append(_t(x + 20, y0 + 176 + 30 * j, s.format(**fill), 20, "#1a202c", "start", 700 if j == 1 else 400))
        b.append(_t(x + 20, y0 + 272, "미국의 대응", 15, "#718096"))
        bw_ = 30 + 20 * len(word)
        b.append(f'<rect x="{x + 20}" y="{y0 + 284}" width="{bw_}" height="36" rx="18" fill="{shade[lv]}"/>')
        b.append(_t(x + 20 + bw_ / 2, y0 + 309, word, 19, "#fff", "middle", 700))
        if i < 3:
            ax = x + bw + 6
            b.append(f'<path d="M{ax},{y0 + 175} L{ax + gap - 14},{y0 + 175}" stroke="#a0aec0" stroke-width="3" marker-end="url(#ar)"/>')
    defs = '<defs><marker id="ar" markerWidth="10" markerHeight="10" refX="6" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#a0aec0"/></marker></defs>'
    return _svg(W, H, [defs] + b)


