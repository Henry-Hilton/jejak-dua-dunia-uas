"""Encode actual runtime captures and isolated Unreal submix audio, with Indonesian captions."""
from pathlib import Path
import argparse,json,subprocess,wave,shutil
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--captures',type=Path,default=Path('D:/CodexBuilds/JejakDuaDunia/DemoUser/Saved/Demo'));args=parser.parse_args()
folder=args.captures;out=ROOT/'output/UAS';work=ROOT/'tmp/uas/video';work.mkdir(parents=True,exist_ok=True);(out/'screenshots').mkdir(exist_ok=True)
segments=[json.loads(x) for x in (folder/'segments.jsonl').read_text().splitlines() if x.strip()]
assert len(segments)==3
ff=imageio_ffmpeg.get_ffmpeg_exe()
def run(cmd):
 r=subprocess.run([ff,'-hide_banner','-loglevel','warning','-y',*cmd],capture_output=True,text=True,cwd=work)
 if r.returncode:raise RuntimeError(r.stderr[-6000:])
parts=[]
for index,segment in enumerate(segments):
 count=segment['end']-segment['start']+1
 assert count>30
 for n in range(segment['start'],segment['end']+1):assert (folder/f'Frame{n:05d}.png').exists(),n
 screenshot=folder/f"Frame{segment['start']+min(90,count//3):05d}.png"
 shutil.copyfile(screenshot,out/'screenshots'/f"{segment['map']}.png")
 wav=folder/segment['audio'];assert wav.exists()
 with wave.open(str(wav)) as audio:
  assert audio.getnframes()>audio.getframerate()*20
 dest=work/f'part{index}.mp4';parts.append(dest)
 # Preserve real game sound; pad only if the output recorder finalized a little early.
 run(['-framerate',str(count/64),'-start_number',str(segment['start']),'-i',str(folder/'Frame%05d.png'),'-i',str(wav),'-t','64','-vf','fps=30,format=yuv420p','-af','loudnorm=I=-18:TP=-1.5:LRA=9,apad','-c:v','libx264','-preset','fast','-crf','21','-c:a','aac','-ar','48000','-b:a','160k',str(dest)])
concat=work/'concat.txt';concat.write_text('\n'.join("file '"+str(p.resolve()).replace('\\','/')+"'" for p in parts))
raw=work/'tour.mp4';run(['-f','concat','-safe','0','-i',str(concat),'-c','copy',str(raw)])
captions=[
 (0,12,'Jejak Dua Dunia VR | Simulasi pengembangan desktop tanpa headset. Tiga level museum fiksi.'),
 (12,28,'Galeri Asal: dua diorama, informasi objek, dan satu panel yang diperbarui saat exhibit dipilih.'),
 (28,43,'Pilihan exhibit menjalankan Event Selected pada Blueprint. Reset mengembalikan replika bebas ke dudukan.'),
 (43,64,'Toggle memeriksa bActive melalui Branch, lalu mengubah cahaya dan partikel. Portal dan menu berpindah level.'),
 (64,80,'Hutan Embun: static mesh, 120 batang dan 120 tajuk menggunakan hierarchical instancing.'),
 (80,100,'Sound Cue memakai looping Wave Player. Ambience spasial melemah saat listener menjauh; musik non-spatial.'),
 (100,128,'Tiga emitter: Fireflies, WaterMist, GoldDust. Input langsung di build: F pilih, G pegang, R reset, T teleport.'),
 (128,145,'Reruntuhan Senja: kolom, tangga, monumen dan 170 segmen kaktus; seluruh lingkungan bersifat fiksi.'),
 (145,170,'Navigasi runtime dibangun saat StartPlay. Test memeriksa informasi, toggle dua kali, reset dan proyeksi NavMesh.'),
 (170,192,'Build Windows berjalan tanpa Unreal Editor. Tracking, ergonomi dan performa headset belum diuji. OpenXR tersedia untuk PCVR.')]
def stamp(s):return f'{s//3600:02d}:{s//60%60:02d}:{s%60:02d},000'
srt=out/'Demo_UAS_Subtitle_ID.srt';srt.write_text('\n\n'.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{txt}' for i,(a,b,txt) in enumerate(captions)),encoding='utf-8')
# Burn in the explanation so the demonstration remains self-contained in basic players.
shutil.copyfile(srt,work/'caption.srt')
final=out/'Demo_UAS_Jejak_Dua_Dunia.mp4'
run(['-i',str(raw),'-vf',"subtitles=caption.srt:force_style='FontName=Arial,FontSize=18,Outline=1,BorderStyle=3,MarginV=22'",'-c:v','libx264','-preset','fast','-crf','21','-c:a','copy','-movflags','+faststart',str(final)])
meta={'duration_seconds':192,'mode':'actual packaged runtime, automated development simulation; no headset','segments':segments,'audio':'Unreal master submix recorded per level, loudness normalized for clarity; no desktop/microphone audio','video':str(final.name)}
(out/'demo_evidence.json').write_text(json.dumps(meta,indent=2));print(final)
