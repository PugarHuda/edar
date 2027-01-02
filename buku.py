"""Turns a notebook for Colab into a shell script, so that a test can run it:  python buku.py model.ipynb | bash -e"""
import json, sys
for c in json.load(open(sys.argv[1], encoding='utf8'))['cells']:
    if c['cell_type'] != 'code': continue
    head, body = ''.join(c['source']).split('\n', 1)
    print(body if head == '%%bash' else f"cat > {head.split()[1]} <<'END_OF_CELL'\n{body}\nEND_OF_CELL")
    print('cd "$OLDPWD" 2>/dev/null || true' if 'cd edar' in body else '')
