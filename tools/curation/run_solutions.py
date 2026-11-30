"""Run every exercise solution in a lesson file (each in its own subprocess, 300 s limit).
A solution that fails with NameError is retried after the lesson's own code blocks (it continues the lesson).
usage: run_solutions.py <file.js> [key-prefix]"""
import os, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, r'e:/Projects/Data_Science_Academia/tools')
from lesson_runner import blocks  # noqa: E402
R = Path(r'e:/Projects/Data_Science_Academia/content/lessons')
t = (R / sys.argv[1]).read_text(encoding='utf-8')
only = sys.argv[2] if len(sys.argv) > 2 else ''
KEY = re.compile(r"\nL\['([^']+)'\]\s*=\s*\{")
keys = [(m.group(1), m.end()) for m in KEY.finditer(t)]
unjs = lambda s: re.sub(r"\\(.)", r"\1", s)
lesson_code = {}
for key, n, src, *_ in blocks(t):
    lesson_code.setdefault(key, []).append(src)


def run(code):
    d = tempfile.mkdtemp()
    f = Path(d) / 's.py'
    f.write_text("import matplotlib; matplotlib.use('Agg')\n" + code, encoding='utf-8')
    try:
        p = subprocess.run([sys.executable, str(f)], capture_output=True, text=True, encoding='utf-8', errors='replace',
                           timeout=300, cwd=d, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        return (p.stderr.strip().splitlines() or [''])[-1] if p.returncode else 'ok'
    except subprocess.TimeoutExpired:
        return 'TIMEOUT 300s'


for i, (k, s) in enumerate(keys):
    if only and not k.startswith(tuple(only.split(","))):
        continue
    e = keys[i + 1][1] if i + 1 < len(keys) else len(t)
    for j, m in enumerate(re.finditer(r"solution:\s*`((?:[^`\\]|\\.)*)`", t[s:e], re.S)):
        src = unjs(m.group(1))
        if 'import' not in src and '=' not in src:
            continue
        res = run(src)
        if res.startswith(('NameError', 'sqlite3.OperationalError', 'FileNotFoundError')) and lesson_code.get(k):
            res = run("\n\n".join(lesson_code[k]) + "\n\n" + src)
            res = ('ok (after lesson code)' if res == 'ok' else res + '  [with lesson code]')
        print(f"{k} sol{j}: {res[:170]}", flush=True)
