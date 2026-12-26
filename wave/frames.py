"""Render disjoint ranges directly into a single, ordered RGB24 file."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
output = Path(sys.argv[1])
width, height, count = 3840, 2160, 420
frame_size = width * height * 3

def render(start):
    # Independent file offsets let each renderer run at its own speed.
    end = min(start + 14, count)
    with output.open('r+b') as target:
        target.seek(start * frame_size)
        subprocess.run(
            ['./render', str(width), str(start), str(end), '1', '14'],
            cwd=root, stdout=target, check=True,
        )
        if target.tell() != end * frame_size:
            raise RuntimeError(f'Incomplete pressure frames {start} through {end - 1}')

with output.open('xb') as target:
    target.truncate(count * frame_size)
with ThreadPoolExecutor(max_workers=5) as pool:
    list(pool.map(render, range(0, count, 14)))
