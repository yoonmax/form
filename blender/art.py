# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
from PIL import Image
from subprocess import Popen,PIPE
with Popen(['tmp/metal','3840','32','181','1999','757','403'],stdout=PIPE) as render:
    for name in ['poster','hero','exploded','macro']:
        im=Image.frombytes('RGBA',(3840,2160),render.stdout.read(3840*2160*4)).convert('RGB')
        im.save('delivery/'+name+'.png',compress_level=3)
        im.resize((2560,1440),Image.Resampling.LANCZOS).save('web/public/'+name+'.webp',quality=94)
        im.resize((960,540),Image.Resampling.LANCZOS).save('tmp/'+name+'.png')
    assert render.wait()==0
