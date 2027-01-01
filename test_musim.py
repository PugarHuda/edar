"""Seasons on papan.html: who is champion, and when nobody is.  python test_musim.py   (needs node)"""
import json, pathlib, re, subprocess
S = (pathlib.Path(__file__).parent/'papan.html').read_text(encoding='utf8'); S = S[S.index('// chance that Student'):S.index('const $=')]
def season(rounds, n=0):
    return json.loads(subprocess.run(['node', '-e', S + f";const at=(r,h)=>new Date((1692803367+3*(r+39)+h*3600)*1000).toISOString().slice(0,16).replace('T',' ');console.log(JSON.stringify(season({json.dumps(rounds)},{n},at)))"], capture_output=True, text=True, check=True).stdout)
good = lambda i: [.5 + .1 * (i % 3), .2 * (-1)**i]; R = [dict(round=35280000 + 14400 * i, scores={'animiner0001': good(i), 'budiminer002': [.6, .01 * (-1)**i]}, yardstick=[0, 0]) for i in range(28)]
assert season([]) == [1, '2026-12-30 to 2027-01-13', '0 of 28', 'too early', 'too early']
a = season(R[:10]); assert a[2] == '10 of 28' and a[3].endswith('leads')                     # nobody is champion of an unfinished season
a = season(R); assert 'champion' in a[3] and a[4] == 'no champion'                            # honesty: both around zero, so luck
half = [{**r, 'scores': {'animiner0001': [.2, .2]} if i % 2 else {'animiner0001': [.2, .2], 'cici00000003': [.3, .3]}} for i, r in enumerate(R)]; a = season(half); assert a[3].startswith('animin')   # better, but away in every second round
assert season(R, 1)[1] == '2027-01-13 to 2027-01-27'; print('ok')
