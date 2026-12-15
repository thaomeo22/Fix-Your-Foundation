"""Trộn sound FX (sfx.txt) vào video đã dựng. usage: python3 mix_sfx.py <video vào> <video ra>
Tiếng nói lấy từ work/34-over-filing/base.mov (cùng chuỗi lọc như bản final), FX từ work/_sfx."""
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
W = os.path.join(ROOT, "work/34-over-filing"); S = os.path.join(ROOT, "work/_sfx")
rows = [l.split('|') for l in open(os.path.join(HERE, 'sfx.txt')) if l.strip() and not l.startswith('#')]
ins = ['-i', sys.argv[1], '-i', f'{W}/base.mov']
fc = ['[1:a]highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=80,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[v]']
labs = ['[v]']
for i, r in enumerate(rows):
    t = float(r[0]); f = r[1].strip(); db = float(r[2]); ext = r[4].strip() if len(r) > 4 else ''
    ins += ['-i', f'{S}/{f}.mp3']
    ch = f'[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo'
    if ext.startswith('cut='):
        c = float(ext[4:]); ch += f',atrim=0:{c},afade=t=out:st={max(0, c-0.25)}:d=0.25'
    ch += f',volume={db}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'
    fc.append(ch); labs.append(f'[s{i}]')
fc.append(''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.89[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', '55.267', sys.argv[2]], check=True)
print('ok ->', sys.argv[2])
