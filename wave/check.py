"""Decode and check the complete plate with only ffmpeg and the standard library."""
import json
from pathlib import Path
import statistics
import subprocess
import sys

root = Path(__file__).resolve().parent
video = Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'wave.mp4'
metadata = json.loads(subprocess.check_output([
    'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', video
]))
stream, = metadata['streams']
assert stream['codec_name'] == 'h264'
assert stream['color_space'] == 'bt709'
assert stream['color_transfer'] == 'bt709'
assert stream['color_primaries'] == 'bt709'
assert stream['pix_fmt'] == 'yuv420p'
assert (stream['width'], stream['height']) == (3840, 2160)
assert stream['avg_frame_rate'] == '60/1'
assert stream['nb_frames'] == '420'
assert abs(float(stream['duration']) - 7) < 0.0001

frames = subprocess.check_output([
    'ffmpeg', '-xerror', '-v', 'error', '-i', video,
    '-vf', 'scale=128:72:flags=area', '-pix_fmt', 'gray',
    '-f', 'rawvideo', '-'
])
n = 128 * 72
assert len(frames) == 420 * n
luma = []
motion = []
for i in range(420):
    frame = frames[i*n:(i+1)*n]
    luma.append(statistics.mean(frame))
    if i:
        motion.append(statistics.mean(abs(x-y) for x, y in zip(frame, last)))
    last = frame
assert min(luma) > 5, 'Check for dark frames'
assert min(motion) > 0, 'Check for duplicate frames'
assert max(motion) < 30, 'Check for discontinuities'
print(f'{len(luma)} frames at 60 fps. Mean 8-bit luma {min(luma):.2f}–{max(luma):.2f}.')
print(f'Mean absolute changes {min(motion):.2f}–{max(motion):.2f} per frame.')
