"""scan_outs.py <content.js> — flag suspicious example outputs (numpy reprs, tensors, warnings, object addresses, truncation)."""
import re
import sys
from pathlib import Path

t = (Path(r'e:/Projects/Data_Science_Academia/content/lessons') / sys.argv[1]).read_text(encoding='utf-8')
outs = re.findall(r"out:\s*`((?:[^`\\]|\\.)*)`", t, re.S)
print('outputs', len(outs), ' charts', t.count('/charts/'))
pat = re.compile(r"np\.(float|int)\d*\(|tensor\(|Warning|warn\(|<[a-zA-Z_.]+ object at 0x|\.\.\.\s*$", re.M)
for o in outs:
    if pat.search(o):
        print('---', o[:260].replace('\n', ' | '))
