"""첫 화면 정지 사진: shots/start.png, start_m.png 를 줄여 assets/voyage/ 에 WebP 로 저장한다.

python start_photo.py [--out 폴더]   먼저 node start_photo.mjs 를 실행한다
"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else HERE.parents[1] / "assets" / "voyage"
for name, size, quality in (("start", (1920, 1080), 74), ("start_m", (780, 1690), 72)):
    path = OUT / f"{name}.webp"
    Image.open(HERE / "shots" / f"{name}.png").convert("RGB").resize(size, Image.LANCZOS).save(path, quality=quality, method=6)
    print(path.name, path.stat().st_size)
