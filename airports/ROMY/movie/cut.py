"""Assemble the 30 fps master from a full or resumed render. Run at the project root."""
import sys,subprocess as sp,time,json,datetime
from pathlib import Path
root=Path("work/film")
out=root/"clips"
out.mkdir(exist_ok=True)
paths=json.loads((root/'takes/paths.json').read_text())
order=[0,24]+list(range(1,24))
length={}
beat=prev=0
for i in order:
    beat+=6 if i in (6,9,17,19) else 8
    end=round(30*60/96.75*beat)+1 if i!=23 else 3600
    length[i]=end-prev
    prev=end
assert sum(length.values())==3600
def cmd(i,first=0):
    n,f,x,y,z=paths.get(str(i),[0,0,0,0,0])[:5]
    return [str(root/"reproject"),str(root),str(i),str(n),str(f),str(x),str(y),str(z),"1.015",str(first),str(length[i])]
def process(i):
    target=out/f"{i:02}.mp4"
    if target.exists():return
    n=paths.get(str(i),[0])[0]
    if n:
        t=time.time()
        while not all((root/'takes'/f"{i:02}_{j:03}.jpg").exists() for j in range(n+1)):
            if time.time()-t>400:raise RuntimeError(f"no input for shot {i}")
            time.sleep(3)
        time.sleep(.3)
    print(time.strftime("%T"),i,length[i],flush=True)
    tmp=target.with_suffix(".part.mp4")
    with sp.Popen(cmd(i),stdout=sp.PIPE) as rend:
        sp.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size","1920x1080","-framerate","30","-i","pipe:0","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-color_primaries","bt709","-colorspace","bt709","-color_trc","bt709","-threads","5","-c:v","libx264","-preset","fast","-crf","16","-profile:v","high","-video_track_timescale","30000",str(tmp)],stdin=rend.stdout,check=True)
        assert rend.wait()==0
    tmp.rename(target)
def finish():
    files=root/'files.txt'
    files.write_text("".join(f"file 'clips/{i:02}.mp4'\n" for i in order))
    sp.run(["ffmpeg","-v","error","-n","-f","concat","-safe","0","-i",str(files),"-i","movie/Coral-Air.wav","-map","0:v","-map","1:a","-c:v","copy","-af","afade=t=in:d=0.08,apad=whole_dur=120","-c:a","aac","-b:a","256k","-ar","48000","-t","120","-metadata","title=宮古空港 | Miyako Airport — A 3D Walkthrough","-metadata","comment=ROMY • Blender • Codex / GPT-6.3 Astra • Music: Coral Air (ACE Music)","-movflags","+faststart","movie/ROMY-Walkthrough.mp4"],check=True)
if __name__=="__main__":
    for i in order:process(i)
    finish()
