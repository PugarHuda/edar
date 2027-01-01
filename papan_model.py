"""python papan_model.py FOLDER: the results of models.yml -> data/model.json for model.html. The files come from a machine that ran code of strangers: only numbers pass."""
import json, math, pathlib, re, sys
def read(name: str, text: str):
    try:
        d = json.loads(text); num = lambda x: round(float(x), 3) if math.isfinite(float(x)) and abs(float(x)) < 10 else 1 / 0
        if not re.fullmatch(r'\w{1,40}', name, re.A) or not re.fullmatch(r'\d{4}-\d\d-\d\d', d['day'], re.A): return None
        return dict(name=name, day=d['day'], rounds=min(28, int(d['rounds'])), better=min(28, int(d['better'])), position=num(d['position']), honesty=num(d['honesty']), free=[num(d['free'][0]), num(d['free'][1])])
    except (ValueError, KeyError, TypeError, IndexError, ArithmeticError, RecursionError): return None
if __name__ == '__main__':
    a = [x for f in sorted(pathlib.Path(sys.argv[1]).glob('*.json')) if f.stat().st_size < 4096 and (x := read(f.stem, f.read_text()))]
    if a: (pathlib.Path(__file__).parent/'data/model.json').write_text(json.dumps(sorted(a, key=lambda x: x['free'][0] - x['position'])))
    print(len(a), 'models')
