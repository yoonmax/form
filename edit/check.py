"""Decode the released films, check the timing and create a projection sheet."""
import json
from pathlib import Path
import subprocess as sp
from statistics import median

root = Path(__file__).resolve().parents[1]
(root/'tmp').mkdir(exist_ok=True)
audio_hash = None
for variant,width in [('4K60',3840),('1080p60',1920)]:
    video = root/'delivery'/f'FORM-{variant}.mp4'
    streams = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams']
    v,a = streams
    assert (v['width'],v['height']) == (width,width*9//16)
    assert (v['codec_name'],v['pix_fmt'],v['color_space']) == ('h264','yuv420p','bt709')
    assert v['r_frame_rate']==v['avg_frame_rate']=='60/1' and int(v['nb_frames'])==2100
    pts = sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','packet=pts','-of','csv=p=0',video],text=True)
    time_num, time_den = map(int,v['time_base'].split('/'))
    ticks = sorted(int(p) for p in pts.splitlines())
    assert len(ticks)==2100
    assert all(t*time_num*60 == i*time_den for i,t in enumerate(ticks)), 'Uneven frame spacing'
    assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,48000)
    assert abs(float(a['duration'])-35)<.024 and abs(float(v['duration'])-35)<.001
    print(variant,v['width'],v['height'],v['nb_frames'],'frames, 60fps, 35s, AAC stereo',round(int(v['bit_rate'])/1e6,1),'Mbps')
    raw=sp.check_output(['ffmpeg','-xerror','-loglevel','error','-threads','4','-i',video,
        '-vf','scale=128:72:flags=area','-pix_fmt','gray','-f','rawvideo','-'])
    n=128*72
    assert len(raw)==2100*n
    frames=[raw[i:i+n] for i in range(0,len(raw),n)]
    changes=[sum(abs(x-y) for x,y in zip(prev,curr))/n for prev,curr in zip(frames,frames[1:])]
    print('First frame peak',max(frames[0]),'median change',round(median(changes),3))
    assert max(frames[0])<4
    print('Largest changes excluding macro cuts')
    ordered=sorted(((round(x,3),i) for i,x in enumerate(changes,1) if i not in (240,360,450,540)),reverse=True)
    print(ordered[:10])
    assert min(sum(f)/n for f in frames[239:])>3
    # The opening fade and final hold may be static. Check both phases of
    # every frame pair throughout the moving shots, including both dissolves.
    for phase in (0,1):
        moving = changes[240+phase:2038:2]
        print('Phase',phase,'median change',round(median(moving),3))
        assert min(moving)>0, 'Repeated frame during motion'
    sp.run(['ffmpeg','-xerror','-loglevel','error','-i',video,'-vn','-f','null','-'],check=True)
    digest = sp.check_output(['ffmpeg','-loglevel','error','-i',video,
        '-map','0:a','-c:a','copy','-f','hash','-hash','sha256','-'],text=True).strip()
    print('AAC',digest)
    if audio_hash is not None:
        assert audio_hash == digest, 'Audio mismatch between editions'
    audio_hash = digest

sp.run(['ffmpeg','-loglevel','error','-y','-i',video,'-vf','fps=2,scale=256:144,tile=7x10','-frames:v','1',
        '-q:v','2',root/'tmp'/'review.jpg'],check=True)
