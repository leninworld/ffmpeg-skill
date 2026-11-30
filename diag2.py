import json, subprocess, sys, array, os
sys.path.insert(0, "scripts")
from _common.runner import riff_wave_args
def sh(*a): subprocess.run([str(x) for x in a], check=True)
def pcm(path, riff=True):
    raw = subprocess.run(["ffmpeg","-hide_banner","-loglevel","error",*(riff_wave_args(str(path)) if riff else []),"-i",str(path),"-map","0:a:0","-af","pan=mono|c0=c0","-f","s16le","-acodec","pcm_s16le","-"],stdout=subprocess.PIPE,check=True).stdout
    p = array.array("h"); p.frombytes(raw[:len(raw)//2*2]); return p
def onset(p, level): return next((i for i,s in enumerate(p) if abs(s)>level), None)
print(sys.version.split()[0], subprocess.run(["ffmpeg","-version"],capture_output=True,text=True).stdout.splitlines()[0])
os.makedirs("o", exist_ok=True)
for main_rate, bed_rate, start, flag in ((48000,44100,0.12345,"--music"),(44100,48000,0.23456,"--effects")):
    main, bed, out = f"o/m{main_rate}.wav", f"o/b{bed_rate}.wav", f"o/out{flag[2:]}.wav"
    sh("ffmpeg","-y","-v","error","-f","lavfi","-i",f"anullsrc=r={main_rate}:cl=mono:d=1",main)
    sh("ffmpeg","-y","-v","error","-f","lavfi","-i",f"aevalsrc=if(eq(n\\,0)\\,0.8\\,0):s={bed_rate}:d=0.1","-c:a","pcm_s16le",bed)
    r = subprocess.run([sys.executable,"scripts/audio.py",main,flag,bed,flag+"-start",str(start),flag+"-volume","0","-o",out,"--json","--overwrite"],capture_output=True,text=True)
    print("rc", r.returncode, r.stderr[-400:])
    doc = json.loads(r.stdout); print("CMD", doc["commands"][-1])
    print("expect", round(start*main_rate), "onset riff", onset(pcm(out),1000), "onset plain", onset(pcm(out,False),1000), "len", len(pcm(out)))
    a = subprocess.run(["ffprobe","-v","error","-show_entries","stream=start_time,duration,sample_rate","-of","json",main],capture_output=True,text=True).stdout
    print("probe main", a.replace("\n"," "))
