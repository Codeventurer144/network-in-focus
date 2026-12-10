"""Create a 40-second landscape MP4 from the five unfiltered report snapshots."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'exports'
frames=sorted(out.glob('[0-9][0-9]-*.png'))
if len(frames)!=5: raise SystemExit('Run scripts/export_report.py first.')
manifest=out/'video-frames.txt'
manifest.write_text(''.join(f"file '{p.name}'\nduration 8\n" for p in frames)+f"file '{frames[-1].name}'\n")
subprocess.run(['ffmpeg','-y','-f','concat','-safe','0','-i',str(manifest),'-vf','scale=1920:1080:flags=lanczos,setsar=1','-r','30','-t','40','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'My-Professional-Network.mp4')],check=True)
print(out/'My-Professional-Network.mp4')
