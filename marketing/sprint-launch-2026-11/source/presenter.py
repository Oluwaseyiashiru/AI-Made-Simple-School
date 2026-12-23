"""Sprint lesson videos in the presenter's voice (scenes and layout come from lessonvid.py).
  python3 presenter.py lines out.json              write the lines to record, {name: spoken text}
  python3 presenter.py render VOICE_DIR W N [id..] render every Nth lesson from W, using VOICE_DIR/<name>.wav
Record the lines with the presenter-voice skill's speak.py. The voice sample itself must stay out of this repo."""
import functools, json, os, re, subprocess, sys, types, wave
import numpy as np
import lessonvid as lv
# most frames repeat the one before, so draw each distinct frame once
lv.cairosvg = types.SimpleNamespace(svg2png=functools.lru_cache(maxsize=4)(lv.cairosvg.svg2png))
SLOW = 0.9   # a little slower than her natural pace
GAP = 0.45   # seconds between joined sentences
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = '_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()

def num(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else '')
    assert n < 1000 and n % 100 == 0, n
    return ONES[n // 100] + ' hundred'

def spoken(s):
    """Screen text -> text she reads correctly."""
    s = re.sub(r'\s*\(([^)]*)\)', r', \1', s).replace('[', '').replace(']', '').replace('&', 'and').replace('#', '').replace("'When I won't use AI'", "when I won't use AI")
    for a, b in {'SOPs': 'S O Ps', 'SOP': 'S O P', 'BVN': 'B V N', 'CV': 'C V', 'IDs': 'identity cards', 'NotebookLM': 'Notebook L M', 'HR': 'H R', 'IT': 'I T', 'CRM': 'C R M', 'GPT': 'G P T', 'PDF': 'P D F', 'END': 'end'}.items():
        s = re.sub(rf'\b{a}\b', b, s)
    s = re.sub(r'(\d+)-(\w)', r'\1 \2', s)
    s = re.sub(r'\d+', lambda m: num(int(m.group())), s)
    return s

def low(s):  # lower-case the first letter after "One:" unless it is a name
    return s if s[:2].isupper() or s.split()[0] in ('AI', 'ChatGPT') else s[0].lower() + s[1:]

def script(lesson):
    lid, n, full, sh, _ = lesson; d = sh['do']
    t = [f"Day {n}. {full['t'].replace(':', ',')}.", f"Today's win: {low(sh['win'])}", sh['why'],
         f"Do it now. One: {low(d[0])}", f"Two: {low(d[1])}", f"Three: {low(d[2])}",
         f"Watch out. {sh['watch']}", f"Your turn. {sh['task']}"]
    return {f'{lid}-{i}': spoken(s) for i, s in enumerate(t)}
SHARED = {'ex': "Here's an example.", 'go': "Copy today's prompt below this video, then mark the day complete."}

def join(voice, keys, out):
    parts, marks, t = [], [], 0.0
    for k in keys:
        tmp = out[:-4] + f'_{k}.tmp.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{voice}/{k}.wav', '-af', f'atempo={SLOW},volume=0.7', '-ar', '44100', '-ac', '1', tmp], check=True)
        with wave.open(tmp) as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2')
        os.remove(tmp)
        if parts: parts.append(np.zeros(int(GAP * 44100), '<i2')); t += GAP
        marks.append(t); parts.append(x); t += len(x) / 44100
    with wave.open(out, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(np.concatenate(parts).tobytes())
    return marks

def steps_scene(draw, do, marks):
    """The steps scene places its cards by letter count; move them onto the moments she says One, Two, Three."""
    vo = f"Do it now. One: {do[0]} Two: {do[1]} Three: {do[2]}"
    def f(lt, L):
        card = [(L - 0.8) * vo.index(w) / len(vo) + 0.2 for w in ('One:', 'Two:', 'Three:')]
        real = [1.2, 0.3 + marks[1], 0.3 + marks[2]]
        return draw(np.interp(lt, [0] + real + [L + real[2]], [0] + card + [L + card[2]]), L)
    return f

def render(lesson, voice):
    lid = lesson[0]; work = f'lv/{lid}'; os.makedirs(work, exist_ok=True); k = lambda i: f'{lid}-{i}'
    scenes = [[k(0)], [k(1), k(2)], ['ex'], [k(3), k(4), k(5)], [k(6)], [k(7), 'go']]
    marks = [join(voice, s, f'{work}/{i:02d}.wav') for i, s in enumerate(scenes)]  # lv.render reuses these files
    beats = lv.make(*lesson)
    beats[3]['draw'] = steps_scene(beats[3]['draw'], lesson[3]['do'], marks[3])
    return lv.render(lid, beats)

if __name__ == '__main__':
    assert spoken('Check 5 values, 100-page (ops)') == 'Check five values, one hundred page, ops'
    L = lv.lessons()
    if sys.argv[1] == 'lines':
        out = dict(SHARED)
        for x in L: out.update(script(x))
        json.dump(out, open(sys.argv[2], 'w'), indent=1); print(len(out), 'lines')
    else:
        voice, w, n, ids = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:]
        for x in [x for x in L if not ids or x[0] in ids][w::n]: print(x[0], round(render(x, voice), 1), flush=True)
