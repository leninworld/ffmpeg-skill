import subprocess, array, sys
def sh(*a): subprocess.run(a, check=True)
def onset(path, level):
    raw = subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-f","wav","-i",path,"-map","0:a:0","-af","pan=mono|c0=c0","-f","s16le","-acodec","pcm_s16le","-"],stdout=subprocess.PIPE,check=True).stdout
    pcm = array.array("h"); pcm.frombytes(raw[:len(raw)//2*2])
    return next((i for i,s in enumerate(pcm) if abs(s)>level), None), len(pcm)
print(subprocess.run(["ffmpeg","-version"],capture_output=True,text=True).stdout.splitlines()[0])
for main_rate, bed_rate, start in ((48000,44100,0.12345),(44100,48000,0.23456)):
    sh("ffmpeg","-y","-v","error","-f","lavfi","-i",f"anullsrc=r={main_rate}:cl=mono:d=1","main.wav")
    sh("ffmpeg","-y","-v","error","-f","lavfi","-i",f"aevalsrc=if(eq(n\\,0)\\,0.8\\,0):s={bed_rate}:d=0.1","-c:a","pcm_s16le","bed.wav")
    n = round(start*main_rate)
    variants = {
      "adelay(current)": f"aresample={main_rate},adelay={n}S:all=1",
      "asetpts+async": f"aresample={main_rate},asetpts=PTS+{n}/({main_rate}*TB),aresample=async=1:first_pts=0",
      "asetpts_N+adelay": f"aresample={main_rate},asetpts=N/SR/TB,adelay={n}S:all=1",
    }
    for name, chain in variants.items():
        g = (f"[0:a:0]anull[main];[1:a:0]asetpts=PTS-STARTPTS,volume=0dB,{chain},atrim=0:1.000000[music];"
             f"[main][music]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[mix];"
             f"[mix]aformat=sample_rates={main_rate},apad=whole_len={main_rate},atrim=end_sample={main_rate},atrim=end=1.000010[out]")
        r = subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-y","-f","wav","-i","main.wav","-f","wav","-i","bed.wav",
                            "-filter_complex",g,"-map","[out]","-c:a","pcm_s16le","-shortest","out.wav"],capture_output=True,text=True)
        got = onset("out.wav",1000) if r.returncode==0 else ("ERR", r.stderr[-300:])
        print(f"{main_rate}<-{bed_rate} start={start} expect={n} {name}: onset,len={got}")
    info = subprocess.run(["ffmpeg","-hide_banner","-nostdin","-f","wav","-i","bed.wav","-filter_complex",
        f"[0:a]asetpts=PTS-STARTPTS,aresample={main_rate},adelay={n}S:all=1,ashowinfo","-f","null","-"],capture_output=True,text=True).stderr
    print("  adelay frames:", [l.split("] ",1)[1][:70] for l in info.splitlines() if "ashowinfo" in l and " pts:" in l][:5])
