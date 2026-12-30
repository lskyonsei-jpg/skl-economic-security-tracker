"""GTA 변경 리포트(logs/change_report_*.md, 한국어)의 화면용 영문 표기.

리포트 원본은 collect/collect_gta.py 가 한국어로 쓴다. 문구가 정해져 있으므로 화면을 만들 때 문구 단위로 바꾼다.
collect_gta.py 의 리포트 문구를 고치면 여기도 같이 고친다. 바꾸지 못한 한국어는 그대로 보인다.
"""
from __future__ import annotations

import re

MODE = {"빠른 업데이트": "Incremental update", "잠수함 패치 점검": "Full reconciliation", "최초 구축": "Initial build"}
DEFINITION = "A label assigned by BERT from the purpose stated in the description. Definition: “"

# 적힌 순서대로 바꾼다. 긴 문구가 앞에 온다.
PHRASES = [
    ("발표일 기준, 양끝 포함", "by announcement date, both ends included"),
    ("설명문·출처처럼 긴 열은 원문 대신 글자 수만 적는다 — 크게 줄었으면 GTA가 내용을 갈아끼운 것이고, 비슷하면 문장 하나 고친 것이다.",
     "For long columns such as descriptions and sources, only the number of characters is shown. A large decrease indicates that GTA replaced the content. A similar length indicates a minor edit."),
    ("GTA가 설명문을 고쳐 분류 결과가 달라진 건이다.", "Interventions whose label changed after GTA revised the description."),
    ("설명문 길이 변화가 원인 단서다", "The change in description length indicates the likely cause"),
    (" — 크게 줄었으면 GTA가 내용을 갈아끼운 것이고, 길이가 비슷한데 라벨이 바뀌었으면 경계선에 있던 건이라 따로 봐야 한다.",
     ". A large decrease indicates that GTA replaced the content. A changed label at a similar length indicates a borderline case that requires separate review."),
    ("BERT가 설명문에 적힌 목적을 보고 붙인 라벨 기준이다. 정의: “", DEFINITION),
    ("반덤핑·세이프가드·국가안보·보건·통화안정처럼 다른 목적인 경우 ", "Measures with another purpose, such as anti-dumping, safeguards, national security, public health or monetary stability, are labelled "),
    (", 목적을 아예 적지 않으면 ", ", and measures with no stated purpose are labelled "),
    ("GTA에서 사라진 건. 이번 스냅숏부터 표본에서 빠진다.", "Interventions no longer in GTA. They are excluded from the sample from this snapshot onward."),
    ("GTA의 3단계 평가 체계(Red/Amber/Green)다. Red·Amber = 외국 상업이익에 해로움, Green = 비차별적 자유화",
     "GTA’s three-level evaluation (Red/Amber/Green). Red and Amber: harmful to foreign commercial interests. Green: non-discriminatory liberalisation"),
    ("미분류(설명문 없어 분류 안 함)", "Unclassified (no description available)"),
    ("확인 안 함 (빠른 업데이트 모드. 잠수함 패치 점검에서 확인)", "Not checked (incremental update; checked in full reconciliation)"),
    ("신규 (직전 자료에 없던 건)", "New (not in the previous data)"),
    ("조치를 발표한 날 (등재일이 아니다)", "Date the measure was announced (not the date of entry in GTA)"),
    ("조치를 시행하는 국가", "Jurisdiction implementing the measure"), ("GTA 원문으로 가는 링크", "Link to the GTA entry"),
    ("BERT 라벨이 바뀐 건", "Interventions with a Changed BERT Label"), ("ㄴ BERT 라벨 바뀜", "of which BERT label changed"), ("ㄴ 라벨은 그대로", "of which label unchanged"),
    ("신규 — 발표 후 경과일별", "New Interventions by Time since Announcement"),
    ("산업정책 조치 (BERT 분류)", "Industrial Policy Measures (BERT Classification)"),
    ("산업정책 분류 (BERT)", "Industrial Policy Classification (BERT)"), ("수정된 항목별 건수", "Modifications by Column"),
    ("발표연도 분포", "Distribution by Year of Announcement"), ("표 보는 법", "Table Columns"), ("자료 구성", "Data Composition"),
    ("변경 내역", "Change Report"), ("자료 기준일", "Data as of"), ("직전 기준일", "Previous data as of"), ("실행 모드", "Update mode"),
    ("자료 범위", "Coverage"), ("전체 표본", "Total sample"), ("작성: ", "Generated: "),
    ("열 개수 (분석용 / 전체)", "Number of columns (analysis / total)"), ("전체 조치", "All interventions"),
    ("가장 이른 발표일", "Earliest announcement date"), ("가장 늦은 발표일", "Latest announcement date"), ("시행 관할 수", "Number of implementing jurisdictions"),
    ("조치 유형 수", "Number of intervention types"), ("설명문 없는 건", "Interventions without a description"), ("설명문 길이", "Description length"),
    ("산업정책 아님", "Not industrial policy"), ("목적 불명확", "Intent unclear"), ("미분류", "Unclassified"), ("이전 분류", "Previous label"),
    ("산업정책 분류", "Industrial policy label"), ("시행 관할", "Implementing jurisdiction"), ("GTA 평가", "GTA evaluation"),
    ("분류 바뀜", "Label changed"), ("바뀐 항목", "Changed column"), ("발표일", "Announced"),
]
WORDS = {"산업정책": "Industrial policy", "수출통제": "Export Controls", "신규": "New", "수정": "Modified", "삭제": "Deleted", "제목": "Title", "유형": "Type",
         "이전": "Before", "이후": "After", "구분": "Category", "건수": "Count", "경과": "Time elapsed", "열": "Column", "뜻": "Meaning", "항목": "Item", "값": "Value",
         "분류": "Label", "비중": "Share", "연도": "Year", "예": "Yes", "없음": "None", "요약": "Summary"}
N = r"([\d,]+)"
RULES = [(re.compile(p), r) for p, r in [
    (r"아래 모든 표는 같은 (?:여섯|일곱) 열로 시작한다\. 표마다 필요한 열은 그 뒤에 붙는다\.", "All tables below begin with the same columns. Additional columns follow where needed."),
    (r"이번 변경분\((\d+)\) 중 (산업정책|수출통제) 조치 (<strong>)?" + N + r"건(</strong>)?\.",
     lambda m: f"{'Industrial policy' if m[2] == '산업정책' else 'Export control'} measures in this update ({m[1]}): {m[3] or ''}{m[4]}{m[5] or ''}."),
    (r"이번 변경분(?:\((\d+)\))?에 (산업정책|수출통제) 조치는 없다\.",
     lambda m: f"No {'industrial policy' if m[2] == '산업정책' else 'export control'} measures in this update{f' ({m[1]})' if m[1] else ''}."),
    (r"수출통제 조치 \(MAST Chapter P " + N + r"종\)", r"Export Control Measures (MAST Chapter P, \1 types)"),
    (r"전체 " + N + r"건\. 전체 표본의 ([\d.]+)%다\.", r"\1 interventions, \2% of the total sample."),
    (r"신규 전체 목록 \(" + N + r"건, 오래된 것부터\)", r"All New Interventions (\1, oldest first)"),
    (r"전체 수정사항 목록 \(" + N + r"건, 항목 " + N + r"개\)", r"All Modifications (\1 interventions, \2 changed columns)"),
    (r"(산업정책|수출통제) — (신규|수정|삭제) \(" + N + r"건\)",
     lambda m: f"{'Industrial Policy' if m[1] == '산업정책' else 'Export Controls'}: {WORDS[m[2]]} ({m[3]})"),
    (r"외 " + N + r"건 생략", r"\1 further interventions omitted"), (r"외 " + N + r"개 항목 생략", r"\1 further changed columns omitted"),
    (r"30일 이내", "Within 30 days"), (r"30일~1년", "30 days to 1 year"), (r"1년 이상", "1 year or more"),
    (N + r"자(?=</td>|<br|$)", r"\1 characters"), (N + r"건", r"\1"), (N + r"곳", r"\1"), (N + r"종(?=</td>)", r"\1"),
]]
CELL = re.compile(r"(>|^)(\s*\(?)(" + "|".join(sorted(WORDS, key=len, reverse=True)) + r")(\)?\s*(?: \([\d,]+\))?\s*)(?=<|$)")


def text(t: str) -> str:
    return MODE.get(t.strip(), t)


def html(t: str) -> str:
    for p, r in RULES[:-4]:
        t = p.sub(r, t)
    for ko, en in PHRASES:
        t = t.replace(ko, en)
    for ko, en in MODE.items():
        t = t.replace(ko, en)
    for p, r in RULES[-4:]:
        t = p.sub(r, t)
    t = CELL.sub(lambda m: m[1] + m[2] + WORDS[m[3]] + m[4], t)
    # 정의 줄의 라벨 나열과 목적 문장
    t = t.replace("산업정책 / Not", "Industrial policy / Not").replace("<code>Intent unclear</code>이다.", "<code>Intent unclear</code>.")
    return t
