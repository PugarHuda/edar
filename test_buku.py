"""Runs every cell of the notebook for judges, in this copy instead of a fresh clone. python test_buku.py"""
import json, os, shutil, subprocess, tempfile
C = [''.join(c['source']) for c in json.load(open('periksa.ipynb'))['cells'] if c['cell_type'] == 'code']; assert len(C) == 6
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['git', 'clone', '-q', os.getcwd(), d + '/edar'], check=True)
    for c in C[1:]:
        assert c.startswith('%%bash\ncd edar && '); r = subprocess.run([shutil.which('bash'), '-c', 'set -e\n' + c[7:]], cwd=d, capture_output=True, text=True); print(c.splitlines()[1], '\n' + r.stdout[-300:]); assert r.returncode == 0 and r.stdout.strip(), r.stderr[-2000:]
print('ok')
