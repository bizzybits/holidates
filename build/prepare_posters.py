"""Prepare a standalone deployment with same-origin poster thumbnails."""
import json
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

output = Path("deploy/with-posters")
images = output / "posters"
images.mkdir(exist_ok=True, parents=True)
ids = set(json.loads(Path("build/posters.json").read_text(encoding="utf-8")).values())
base = "https://images.metahub.space/poster/small/"

def fetch(identifier):
    if not re.fullmatch(r"tt[0-9]+", identifier):
        raise ValueError(identifier)
    for ext in ("jpg", "webp", "png"):
        path = images / f"{identifier}.{ext}"
        if path.is_file():
            return identifier, path.relative_to(output).as_posix()
    for attempt in range(3):
        time.sleep(0.35 + attempt)
        try:
            with urlopen(f"{base}{identifier}/img", timeout=12) as response:
                data = response.read(1_000_000)
            if data.startswith(b"\xff\xd8"):
                ext = "jpg"
            elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
                ext = "webp"
            elif data.startswith(b"\x89PNG"):
                ext = "png"
            else:
                raise ValueError(f"Unexpected poster format for {identifier}")
            path = images / f"{identifier}.{ext}"
            path.write_bytes(data)
            return identifier, path.relative_to(output).as_posix()
        except OSError:
            if attempt == 2:
                raise

with ThreadPoolExecutor(max_workers=4) as pool:
    paths = dict(pool.map(fetch, sorted(ids)))
shutil.copytree("site", output, dirs_exist_ok=True)
index = output / "index.html"
html = index.read_text(encoding="utf-8")
for identifier, path in paths.items():
    html = html.replace(f"{base}{identifier}/img", path)
html = html.replace("const localPosters = {};", "const localPosters = " + json.dumps(paths) + ";")
index.write_text(html, encoding="utf-8")
print(f"Prepared {len(paths)} thumbnails in {output}")
