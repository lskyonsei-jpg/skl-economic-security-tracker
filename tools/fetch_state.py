"""보관함(Release state)의 자료를 내려받아 빌드가 읽는 위치에 놓는다. 표준 라이브러리만 쓰고 로그인이 필요 없다.

python tools/fetch_state.py          사이트 빌드에 필요한 6개(약 74MB)
python tools/fetch_state.py --all    BERT 분류 캐시까지 7개(약 107MB). collect/collect_gta.py 를 돌릴 때
"""
from __future__ import annotations

import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://github.com/lskyonsei-jpg/skl-economic-security-tracker/releases/download/state/"
# 파일 이름 -> 놓는 폴더. tar.gz 는 그 폴더에 푼다. pipeline.yml 의 내려받기 단계와 같아야 한다
PLACE = {"master.parquet": "cache", "state.json": "cache", "logs.tar.gz": "logs", "reference.tar.gz": "data/reference",
         "ai_coop_events.json": "data", "ai_coop_state.json": "data"}
if "--all" in sys.argv:
    PLACE["prediction_cache.json"] = "cache"

state = ROOT / "_state"
state.mkdir(exist_ok=True)
for name, folder in PLACE.items():
    target = ROOT / folder
    target.mkdir(parents=True, exist_ok=True)
    packed = name.endswith(".tar.gz")
    path = (state if packed else target) / name
    part = path.with_name(name + ".part")          # 중간에 끊긴 파일이 자료로 쓰이지 않게 다 받은 뒤 이름을 바꾼다
    urllib.request.urlretrieve(BASE + name, part)
    part.replace(path)
    if packed:
        with tarfile.open(path) as tar:
            tar.extractall(target, filter="data")
    print(f"{name} -> {folder}/")
