from pathlib import Path
import numpy as np
import subprocess as sp, json, sys
base=Path(__file__).resolve().parent.parent
vf=base/'outputs'/'Luna_1080p.mp4'
streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(vf)]))
assert len(streams['streams'])==1
s=streams['streams'][0]
assert (s['width'],s['height'])==(1920,1080)
assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p'
assert s['avg_frame_rate']=='60/1' and int(s['nb_frames'])==180
assert float(s['duration'])==3.0 and float(streams['format']['duration'])==3.0
ts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','frame=best_effort_timestamp_time','-of','json',str(vf)]))
t=np.array([float(f['best_effort_timestamp_time']) for f in ts['frames']])
assert len(t)==180 and np.max(np.abs(t-np.arange(180)/60))<1e-6
p=sp.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(vf),'-vf','format=gray','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
means=[];sky=[];diff=[];last=None
for k in range(180):
    a=np.frombuffer(p.stdout.read(1920*1080),dtype=np.uint8).reshape(1080,1920)
    b=a[60:1020,480:1440].astype(np.float32)
    means.append(b.mean())
    sky.append(max(a[:,:420].max(),a[:,1500:].max(),a[:40].max(),a[-40:].max()))
    if last is not None:diff.append(np.abs(b-last).mean())
    last=b
assert p.stdout.read()==b'' and p.wait()==0
print('Fotogramas y duración',len(t),s['duration'],s['avg_frame_rate'])
print('Diferencias consecutivas mín/med/máx',np.round(np.percentile(diff,[0,50,100]),4))
print('Luminancia media mín/máx',min(means),max(means),'Fondo máximo',max(sky))
assert min(diff)>0.1 and max(diff)<2*np.median(diff)
assert max(sky)<7 and min(means)>50
print('Verificado. Sin repeticiones, saltos ni cortes y con los cuatro márgenes oscuros.')
