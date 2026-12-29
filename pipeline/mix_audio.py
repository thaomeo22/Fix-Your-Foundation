"""Trộn giọng + sound FX + nhạc nền theo projects/<slug>/sfx.txt.
usage: python3 pipeline/mix_audio.py <projects/slug> <video vào (lấy hình)> <base.mov (lấy giọng)> <video ra> <độ dài>
Dòng sfx.txt:  giây | file (trong work/_sfx, hoặc music:<file trong work/_music>) | dB | ghi chú | tuỳ chọn
Tuỳ chọn (cách nhau dấu cách): cut=<giây giữ lại>  start=<giây bắt đầu trong file>  fadein=<giây>  fadeout=<giây cuối video>
Giây trong sfx.txt = lúc hình xuất hiện. Tiếng có đoạn dâng trước khi lên đỉnh (whoosh, fuwa…) được tự đẩy sớm
theo bảng LEAD (đo bằng năng lượng âm, chủ kênh 16/12: "sfx hay đặt hơi chậm"); ghi đè bằng lead=<giây>.
Dòng file = mute: tắt giọng từ <giây> trong dur=<giây> (vd che từ nhạy cảm, kèm dòng beep cùng lúc)."""
import subprocess, sys, os
P, VIN, BASE, OUT, DUR = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
rows = [l.split('|') for l in open(os.path.join(P, 'sfx.txt')) if l.strip() and not l.startswith('#')]
opts = lambda r: dict(o.split('=') for o in (r[4].split() if len(r) > 4 else []))
mutes = [(float(r[0]), float(r[0]) + float(opts(r)['dur'])) for r in rows if r[1].strip() == 'mute']
rows = [r for r in rows if r[1].strip() != 'mute']
# giây từ đầu file tới đỉnh/điểm nghe rõ — đẩy sớm chừng đó để khớp hình
LEAD = {'fuwa': 0.18, 'quicksweep': 0.19, 'pojo': 0.10, 'pop': 0.06, 'deep': 0.36, 'followding': 0.08,
        'glitter': 0.04, 'creaking': 0.09}
ins = ['-i', VIN, '-i', BASE]
fc = ['[1:a]highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=80,'
      'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000'
      + ''.join(f",volume=0:enable='between(t,{a},{b})'" for a, b in mutes) + '[v]']
labs = ['[v]']
for i, r in enumerate(rows):
    f = r[1].strip(); db = float(r[2]); opt = opts(r)
    t = max(0.0, float(r[0]) - float(opt.get('lead', LEAD.get(f, 0))))
    path = f'{ROOT}/work/_music/{f[6:]}.mp3' if f.startswith('music:') else f'{ROOT}/work/_sfx/{f}.mp3'
    ins += ['-i', path]
    ch = f'[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo'
    st = float(opt.get('start', 0))
    if 'cut' in opt:
        c = float(opt['cut']); ch += f',atrim={st}:{st+c},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, c-0.25)}:d=0.25'
    elif st:
        ch += f',atrim=start={st},asetpts=PTS-STARTPTS'
    if 'fadein' in opt:
        ch += f',afade=t=in:st=0:d={opt["fadein"]}'
    if 'fadeout' in opt:
        fo = float(opt['fadeout']); ch += f',afade=t=out:st={max(0, DUR - t - fo)}:d={fo}'
    ch += f',volume={db}dB,adelay={int(t*1000)}|{int(t*1000)}[s{i}]'
    fc.append(ch); labs.append(f'[s{i}]')
fc.append(''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.84:level=0[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), OUT], check=True)
print('ok ->', OUT)
