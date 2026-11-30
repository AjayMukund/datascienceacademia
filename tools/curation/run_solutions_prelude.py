"""Run every exercise solution of a course in one process, after a prelude, and report errors and deprecation warnings.

    <venv python> tools/curation/run_solutions_prelude.py dataviz-content.js tools/curation/preludes/dataviz_prelude.py [lesson-key ...]
(Use tools/curation/run_solutions.py for courses that need no prelude — it runs each solution in its own subprocess.)
"""
import contextlib
import io
import os
import re
import sys
import tempfile
import types
import warnings

t = open(r'e:/Projects/Data_Science_Academia/content/lessons/' + sys.argv[1], encoding='utf-8').read()
prelude = os.path.abspath(sys.argv[2])
os.chdir(tempfile.mkdtemp(prefix='solrun_'))
exec(compile(open(prelude, encoding='utf-8').read(), 'prelude', 'exec'), {'__name__': 'prelude'})
import matplotlib.pyplot as plt
plt.show = lambda *a, **k: None
import builtins
builtins.input = lambda p='': '42'
only = sys.argv[3:]
for m in re.finditer(r"L\['([\w-]+)'\]", t):
    key = m.group(1)
    if only and key not in only:
        continue
    end = t.find("\nL['", m.end())
    seg = t[m.end(): end if end > 0 else len(t)]
    for s in re.finditer(r"type: 'exercise'.*?solution: `((?:\\`|[^`])*)`", seg, re.S):
        src = re.sub(r"\\(.)", r"\1", s.group(1))
        mod = types.ModuleType('__main__'); sys.modules['__main__'] = mod
        buf = io.StringIO()
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always')
            try:
                with contextlib.redirect_stdout(buf):
                    exec(compile(src, key, 'exec'), mod.__dict__)
                err = ''
            except Exception as e:  # noqa
                err = f'{type(e).__name__}: {str(e)[:200]}'
        ws = sorted({f'{x.category.__name__}: {str(x.message)[:120]}' for x in w if 'is deprecated' in str(x.message) or x.category in (FutureWarning, DeprecationWarning, UserWarning)})
        print(f'{key}: {"ERROR " + err if err else "ok"}  figs={len(plt.get_fignums())}')
        for x in ws[:4]:
            print('    W', x)
        plt.close('all')
