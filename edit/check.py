"""Decode the released films, check the timing and create a projection sheet."""
import json
from pathlib import Path
import subprocess as sp
from statistics import median

root = Path(__file__).resolve().parents[1]
(root/'tmp').mkdir(exist_ok=True)
for variant,width in [('4K',3840),('1080p',1920)]:
    video = root/'delivery'/f'FORM-{variant}.mp4'
    streams = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams']
    v,a = streams
    assert (v['width'],v['height']) == (width,width*9//16)
    assert (v['codec_name'],v['pix_fmt'],v['color_space']) == ('h264','yuv420p','bt709')
    assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==1050
    assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,48000)
    assert abs(float(a['duration'])-35)<.024 and abs(float(v['duration'])-35)<.001
    print(variant,'30fps, 35s, AAC stereo',round(int(v['bit_rate'])/1e6,1),'Mbps')
    raw=sp.check_output(['ffmpeg','-xerror','-loglevel','error','-threads','4','-i',video,
        '-vf','scale=128:72:flags=area','-pix_fmt','gray','-f','rawvideo','-'])
    n=128*72
    assert len(raw)==1050*n
    frames=[raw[i:i+n] for i in range(0,len(raw),n)]
    changes=[sum(abs(x-y) for x,y in zip(prev,curr))/n for prev,curr in zip(frames,frames[1:])]
    print('First frame peak',max(frames[0]),'median change',round(median(changes),3))
    assert max(frames[0])<4
    print('Largest changes excluding macro cuts')
    ordered=sorted(((round(x,3),i) for i,x in enumerate(changes,1) if i not in (120,180,225,270)),reverse=True)
    print(ordered[:10])
    assert min(sum(f)/n for f in frames[119:])>3
    assert all(x>0 for x in changes[120:1019])
    sp.run(['ffmpeg','-xerror','-loglevel','error','-i',video,'-vn','-f','null','-'],check=True)

sp.run(['ffmpeg','-loglevel','error','-y','-i',video,'-vf','fps=2,scale=256:144,tile=7x10','-frames:v','1',
        '-q:v','2',root/'tmp'/'review.jpg'],check=True)
